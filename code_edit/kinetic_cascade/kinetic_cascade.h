// ===================================================================
// kinetic_cascade.h
// ===================================================================
// Hierarchical KDS Cascade for multi-arm TPG type-2 edge construction.
//
// 3-Tier design (see PROTO_RESULTS_0702.md for empirical validation):
//   Tier 1: Static AABB       (existing in adg.cpp; 46% pairs prunable)
//   Tier 2: Kinetic Whole     (new; +9% pairs, event-time analytical solve)
//   Tier 3: Per-link Kinetic  (new; +11% pairs, 9x9 link-pair certificates)
//   Fall-through: narrow-phase FCL (34% pairs)
//
// Integration:
//   Replaces the `if (aabb_enabled) { ... TaskAABB overlap check ... }` block
//   in adg.cpp around line 720-732. Extends TaskAABB → hierarchical Cascade.
//
// Ownership: this scaffold, not-yet-built. Awaiting Week 2-5 C++ port validation.
// Python PoC reference: experiments/kds_prototype/src/{aabb.py, event_kds.py,
//                       soundness_check_v3.py, ablation_scaling.py}
// ===================================================================

#pragma once

#include <array>
#include <atomic>
#include <limits>
#include <memory>
#include <vector>
#include "adg.h"  // for NodePtr, PlanInstance

namespace tpg {
namespace cascade {

// -------------------------------------------------------------------
// Config (loaded from ROS param, defaults match Python PoC E7 v3)
// -------------------------------------------------------------------
struct KineticCascadeConfig {
    bool  enabled                  = true;   // master switch
    bool  tier1_static_enabled     = true;   // Tier 1 (existing TaskAABB)
    bool  tier2_kinetic_enabled    = true;   // Tier 2 (NEW)
    bool  tier3_per_link_enabled   = true;   // Tier 3 (NEW)
    double margin                  = 0.0;    // Cascade margin (E10: 0..10cm all sound)
    double capsule_radius          = 0.08;   // Panda link radius (E7 v3: 8cm sound)
    int    n_links_per_arm         = 9;      // Panda 7DOF: 8 capsules + flange
    // Diagnostics
    bool   log_per_tier_stats      = true;
};

// -------------------------------------------------------------------
// AABB helpers (Tier 1 also uses this; Tier 2/3 extend to time-series)
// -------------------------------------------------------------------
struct AABB {
    double xmin =  std::numeric_limits<double>::infinity();
    double xmax = -std::numeric_limits<double>::infinity();
    double ymin =  std::numeric_limits<double>::infinity();
    double ymax = -std::numeric_limits<double>::infinity();
    double zmin =  std::numeric_limits<double>::infinity();
    double zmax = -std::numeric_limits<double>::infinity();

    void expand(double x, double y, double z);
    void inflate(double r);  // for capsule radius inflation
    bool overlaps(const AABB& o, double margin = 0.0) const;
};

// Per-waypoint AABB series for Tier 2 (whole-robot inflated bounds)
using KineticAABB = std::vector<AABB>;

// Per-waypoint × per-link AABB matrix for Tier 3
// per_link_kinetic[waypoint_idx][link_idx] = AABB(link center inflated by radius)
using PerLinkKineticAABB = std::vector<std::vector<AABB>>;

// -------------------------------------------------------------------
// Per-pair precomputed geometry (built once, reused for all pairs)
// -------------------------------------------------------------------
struct ActivityGeometry {
    AABB                static_aabb;      // Tier 1
    KineticAABB         kinetic_whole;    // Tier 2: T inflated AABBs
    PerLinkKineticAABB  kinetic_per_link; // Tier 3: T × 9 AABBs
    std::vector<double> times;            // seconds per waypoint (mr-shortcut uses fixed dt)
};

// -------------------------------------------------------------------
// Cascade result enum + stats
// -------------------------------------------------------------------
enum class CascadeResult {
    PRUNE_TIER1,   // Static AABB pruned this pair
    PRUNE_TIER2,   // Kinetic whole-robot pruned
    PRUNE_TIER3,   // Per-link pruned
    FIRE_NARROW,   // Fall through to narrow-phase CD
};

struct CascadeStats {
    std::atomic<int> tier1_prunes{0};
    std::atomic<int> tier2_prunes{0};
    std::atomic<int> tier3_prunes{0};
    std::atomic<int> narrow_fires{0};

    void reset() {
        tier1_prunes = 0; tier2_prunes = 0; tier3_prunes = 0; narrow_fires = 0;
    }
    void log_summary() const;
};

// -------------------------------------------------------------------
// Geometry precomputation (Python: aabb.py compute_link_positions_traj)
// -------------------------------------------------------------------
// Given an activity (start_node → end_node) traversal, compute all 3 Tiers of
// geometric bounds. Called ONCE per activity, cached in ADG.
ActivityGeometry compute_activity_geometry(
    NodePtr start_node,
    NodePtr end_node,
    std::shared_ptr<PlanInstance> instance,
    const KineticCascadeConfig& cfg);


// -------------------------------------------------------------------
// Cascade filter — the ONE call adg.cpp needs
// -------------------------------------------------------------------
// Returns CascadeResult indicating which tier decided.
// If PRUNE_*, caller SKIPS narrow-phase entirely.
// If FIRE_NARROW, caller runs findCollisionDepsTask as before.
CascadeResult cascade_filter(
    const ActivityGeometry& geo_i,
    const ActivityGeometry& geo_j,
    const KineticCascadeConfig& cfg,
    CascadeStats* stats = nullptr);


// -------------------------------------------------------------------
// Analytical event time solver (Python: analytical_event.py)
// -------------------------------------------------------------------
// For a single segment (2 waypoints per arm), analytical solve:
//   AABB_A(s) ∩ AABB_B(s) ≠ ∅ for some s ∈ [0, 1]?
// If yes, return (true, s_lo, s_hi). If never overlaps, return (false, _, _).
struct SegmentOverlap {
    bool has_overlap;
    double s_lo, s_hi;  // interval in [0, 1] (local segment coords)
};
SegmentOverlap segment_overlap_analytical(
    const AABB& A_start, const AABB& A_end,
    const AABB& B_start, const AABB& B_end);


// -------------------------------------------------------------------
// Kinetic walk: sweep through segments looking for FIRST overlap event
// (Python: event_kds.py kinetic_walk)
// -------------------------------------------------------------------
struct KineticWalkResult {
    int  n_events    = 0;      // segments containing overlap
    int  n_ops       = 0;      // segment-overlap tests performed
    double first_event_time = -1.0;  // earliest global t or -1 if none
};
KineticWalkResult kinetic_walk_whole(
    const KineticAABB& boxes_A, const std::vector<double>& times_A,
    const KineticAABB& boxes_B, const std::vector<double>& times_B,
    double margin);

KineticWalkResult kinetic_walk_per_link(
    const PerLinkKineticAABB& per_link_A, const std::vector<double>& times_A,
    const PerLinkKineticAABB& per_link_B, const std::vector<double>& times_B,
    double margin,
    int n_links);


}  // namespace cascade
}  // namespace tpg

// ===================================================================
// USAGE from adg.cpp (replaces existing Tier 1 block):
// ===================================================================
// Before construction loop:
//   auto cfg = tpg::cascade::load_config_from_ros();
//   tpg::cascade::CascadeStats stats;
//   // Precompute geometry per activity (reuse across all pair comparisons)
//   std::vector<std::vector<tpg::cascade::ActivityGeometry>> geo_cache(N_robots);
//   for each activity: geo_cache[r][a] = compute_activity_geometry(...);
//
// Inside pair loop (replaces line 724-732):
//   if (cfg.enabled) {
//       auto res = tpg::cascade::cascade_filter(
//                    geo_cache[i][act_i_idx], geo_cache[j][act_j_idx],
//                    cfg, &stats);
//       if (res != tpg::cascade::CascadeResult::FIRE_NARROW) {
//           box_filtered_pairs_.fetch_add(1);
//           continue;  // skip narrow-phase
//       }
//   }
//   findCollisionDepsTask(...);  // existing narrow-phase
//
// After loop:
//   stats.log_summary();
// ===================================================================
