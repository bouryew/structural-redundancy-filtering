// Standalone Cascade — no ROS deps. Mirrors Python soundness_check_v3.py
#pragma once
#include "aabb.h"
#include "panda_fk.h"
#include <vector>

namespace tpg::cascade {

// Multi-arm event count experiment
void reset_event_stats();
void set_count_all_events(bool v);
struct EventStats { long t2_events, t3_events, t2_ops, t3_ops; int t2_walks, t3_walks; };
EventStats get_event_stats();


struct KineticCascadeConfig {
    bool tier1_enabled = true;
    bool tier2_enabled = true;
    bool tier3_enabled = true;
    bool bvh_t3 = false;           // Use BVH-over-segments at Tier 3 instead of flat 8x8 loop
    double margin = 0.0;
    double capsule_radius = 0.08;  // Panda 8cm (used if per_link_radii[i] == 0)
    int n_links = 9;
    // Per-link capsule radius for Tier 3 (adaptive r). If 0.0, fall back to capsule_radius.
    // Index: 0=base, 1-7=joints 1-7, 8=flange tip
    std::array<double, 9> per_link_radii = {0,0,0,0,0,0,0,0,0};
};

// BVH over 8 segments (tree-shape precomputed once per waypoint).
//
// Layout (array indices, total 15 nodes):
//   idx 0:       root (covers seg 0..7)
//   idx 1,2:     halves (cover seg 0..3 and 4..7)
//   idx 3..6:    quads (pairs of segments)
//   idx 7..14:   leaves (individual segments)
// Parent-child relation: parent idx p -> children 2p+1, 2p+2
struct SegBVH {
    std::array<AABB, 15> node;
};

// Per-activity precomputed geometry
struct ActivityGeometry {
    AABB static_aabb;                              // Tier 1: inflated static bound
    std::vector<AABB> whole_per_wp;                // Tier 2: per-waypoint whole-robot inflated
    std::vector<std::vector<AABB>> link_per_wp;    // Tier 3 flat: T × (L-1) segment AABBs
    std::vector<SegBVH> bvh_per_wp;                // Tier 3 BVH: T hierarchies (optional)
    std::vector<double> times;
};

// Result of Cascade decision
enum class CascadeResult { PRUNE_T1, PRUNE_T2, PRUNE_T3, FIRE_NARROW };

// Precompute geometry for one arm's trajectory
// Input: (T, 9, 3) link positions across all waypoints
// Output: ActivityGeometry with all 3 Tiers pre-inflated
ActivityGeometry compute_activity_geometry(
    const std::vector<std::array<Vec3, 9>>& link_positions_per_wp,
    const std::vector<double>& times,
    const KineticCascadeConfig& cfg);

// Analytical segment overlap (Python: analytical_event.py)
// Returns (has_overlap, s_lo, s_hi) for s in [0, 1] over segment [t_i, t_{i+1}]
struct SegOverlap { bool has_overlap; double s_lo; double s_hi; };
SegOverlap segment_overlap_analytical(
    const AABB& A_i, const AABB& A_j,
    const AABB& B_i, const AABB& B_j);

// Main cascade filter
CascadeResult cascade_filter(
    const ActivityGeometry& geo_i,
    const ActivityGeometry& geo_j,
    const KineticCascadeConfig& cfg);

// Ground truth: capsule-capsule collision detector
// Returns true if any timestep has any capsule pair distance < 2*radius
bool ground_truth_capsule_collides(
    const std::vector<std::array<Vec3, 9>>& lp_A,
    const std::vector<std::array<Vec3, 9>>& lp_B,
    double radius);

// Segment-segment closest distance (used by GT)
double segment_segment_distance(const Vec3& p1, const Vec3& p2,
                                const Vec3& q1, const Vec3& q2);

}  // namespace tpg::cascade
