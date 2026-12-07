// ===================================================================
// kinetic_cascade.cpp — implementation skeleton
// ===================================================================
// Python PoC counterparts (for translation reference):
//   Tier 1 Static AABB       → aabb.py static_aabb + AABB.overlaps
//   Tier 2 Kinetic walk       → event_kds.py kinetic_walk
//                              analytical_event.py segment_overlap_time
//   Tier 3 Per-link kinetic   → event_kds.py per_link_kinetic_walk
//
// STATUS: SCAFFOLD ONLY, not compiled yet.
//         Week 2-5 will build + run + validate against Python PoC.
// ===================================================================

#include "kinetic_cascade.h"
#include "logger.h"
#include <algorithm>
#include <cmath>

namespace tpg {
namespace cascade {

// ------------ AABB helpers -----------------------------------------
void AABB::expand(double x, double y, double z) {
    if (x < xmin) xmin = x;  if (x > xmax) xmax = x;
    if (y < ymin) ymin = y;  if (y > ymax) ymax = y;
    if (z < zmin) zmin = z;  if (z > zmax) zmax = z;
}

void AABB::inflate(double r) {
    xmin -= r; xmax += r;
    ymin -= r; ymax += r;
    zmin -= r; zmax += r;
}

bool AABB::overlaps(const AABB& o, double margin) const {
    if (xmax + margin < o.xmin || xmin - margin > o.xmax) return false;
    if (ymax + margin < o.ymin || ymin - margin > o.ymax) return false;
    if (zmax + margin < o.zmin || zmin - margin > o.zmax) return false;
    return true;
}


// ------------ Geometry precomputation ------------------------------
// Python: aabb.py compute_link_positions_traj + inflated_static_aabb +
//                 inflated_per_waypoint_aabb + per_link_aabb_traj
ActivityGeometry compute_activity_geometry(
    NodePtr start_node,
    NodePtr end_node,
    std::shared_ptr<PlanInstance> instance,
    const KineticCascadeConfig& cfg)
{
    ActivityGeometry geo;
    const double r = cfg.capsule_radius;

    // Walk the activity's waypoint chain via Type1Next
    NodePtr n = start_node;
    int t_idx = 0;
    while (n != nullptr) {
        auto link_positions = instance->getLinkPositions(n->pose);
        // ---- Tier 1: expand static_aabb with all links this waypoint ----
        for (const auto& p : link_positions) {
            geo.static_aabb.expand(p[0], p[1], p[2]);
        }

        // ---- Tier 2: per-waypoint whole-robot AABB (inflated by radius) ----
        AABB whole;
        for (const auto& p : link_positions) whole.expand(p[0], p[1], p[2]);
        whole.inflate(r);
        geo.kinetic_whole.push_back(whole);

        // ---- Tier 3: per-link AABB row (each link center inflated by r) ----
        if (cfg.tier3_per_link_enabled) {
            std::vector<AABB> row;
            row.reserve(link_positions.size());
            for (const auto& p : link_positions) {
                AABB b;
                b.xmin = p[0] - r; b.xmax = p[0] + r;
                b.ymin = p[1] - r; b.ymax = p[1] + r;
                b.zmin = p[2] - r; b.zmax = p[2] + r;
                row.push_back(b);
            }
            geo.kinetic_per_link.push_back(std::move(row));
        }

        // ---- Time axis (use waypoint index * dt; mr-shortcut uses 0.1s) ----
        geo.times.push_back(0.1 * t_idx);  // TODO: read actual dt from config
        t_idx++;

        if (n == end_node) break;
        n = n->Type1Next;
    }

    // Post-inflate Tier 1 static (Tier 1 also needs capsule inflation for soundness)
    // (E7 audit: point-based Tier 1 was 4/123 unsound → we now inflate)
    geo.static_aabb.inflate(r);

    return geo;
}


// ------------ Analytical event solver (Python: analytical_event.py) --
// For linear function delta(s) = d_start + (d_end - d_start) * s for s in [0,1],
// return sub-interval where delta >= 0, or empty if none.
static bool solve_geq_zero(double d_start, double d_end,
                           double& s_lo, double& s_hi)
{
    if (d_start >= 0.0 && d_end >= 0.0) {
        s_lo = 0.0; s_hi = 1.0; return true;
    }
    if (d_start < 0.0 && d_end < 0.0) return false;
    double s_cross = d_start / (d_start - d_end);
    if (d_start >= 0.0) { s_lo = 0.0; s_hi = s_cross; }
    else                { s_lo = s_cross; s_hi = 1.0; }
    return true;
}

static bool interval_intersect(double a_lo, double a_hi,
                               double b_lo, double b_hi,
                               double& out_lo, double& out_hi)
{
    out_lo = std::max(a_lo, b_lo);
    out_hi = std::min(a_hi, b_hi);
    return out_lo <= out_hi;
}

SegmentOverlap segment_overlap_analytical(
    const AABB& A_i, const AABB& A_j,
    const AABB& B_i, const AABB& B_j)
{
    SegmentOverlap out{false, 0.0, 0.0};
    // For each axis (x, y, z), two conditions:
    //   A_hi(s) - B_lo(s) >= 0  and  B_hi(s) - A_lo(s) >= 0
    // Intersect intervals across axes.
    double lo = 0.0, hi = 1.0;

    // x-axis
    {
        double s1_lo, s1_hi, s2_lo, s2_hi;
        if (!solve_geq_zero(A_i.xmax - B_i.xmin, A_j.xmax - B_j.xmin, s1_lo, s1_hi)) return out;
        if (!solve_geq_zero(B_i.xmax - A_i.xmin, B_j.xmax - A_j.xmin, s2_lo, s2_hi)) return out;
        double xlo, xhi;
        if (!interval_intersect(s1_lo, s1_hi, s2_lo, s2_hi, xlo, xhi)) return out;
        if (!interval_intersect(lo, hi, xlo, xhi, lo, hi)) return out;
    }
    // y-axis
    {
        double s1_lo, s1_hi, s2_lo, s2_hi;
        if (!solve_geq_zero(A_i.ymax - B_i.ymin, A_j.ymax - B_j.ymin, s1_lo, s1_hi)) return out;
        if (!solve_geq_zero(B_i.ymax - A_i.ymin, B_j.ymax - A_j.ymin, s2_lo, s2_hi)) return out;
        double ylo, yhi;
        if (!interval_intersect(s1_lo, s1_hi, s2_lo, s2_hi, ylo, yhi)) return out;
        if (!interval_intersect(lo, hi, ylo, yhi, lo, hi)) return out;
    }
    // z-axis
    {
        double s1_lo, s1_hi, s2_lo, s2_hi;
        if (!solve_geq_zero(A_i.zmax - B_i.zmin, A_j.zmax - B_j.zmin, s1_lo, s1_hi)) return out;
        if (!solve_geq_zero(B_i.zmax - A_i.zmin, B_j.zmax - A_j.zmin, s2_lo, s2_hi)) return out;
        double zlo, zhi;
        if (!interval_intersect(s1_lo, s1_hi, s2_lo, s2_hi, zlo, zhi)) return out;
        if (!interval_intersect(lo, hi, zlo, zhi, lo, hi)) return out;
    }

    out.has_overlap = true;
    out.s_lo = lo;
    out.s_hi = hi;
    return out;
}


// ------------ Kinetic walk (Python: event_kds.py kinetic_walk) -----
KineticWalkResult kinetic_walk_whole(
    const KineticAABB& boxes_A, const std::vector<double>& times_A,
    const KineticAABB& boxes_B, const std::vector<double>& times_B,
    double margin)
{
    KineticWalkResult r;
    const size_t n = std::min(boxes_A.size(), boxes_B.size());
    if (n < 2) return r;

    for (size_t i = 0; i + 1 < n; ++i) {
        r.n_ops++;
        // Note: analytical version ignores margin (bounds already inflated).
        // For strict margin handling, would inflate on-the-fly.
        auto seg = segment_overlap_analytical(
            boxes_A[i], boxes_A[i+1], boxes_B[i], boxes_B[i+1]);
        if (seg.has_overlap) {
            r.n_events++;
            if (r.first_event_time < 0.0) {
                double dt = times_A[i+1] - times_A[i];
                r.first_event_time = times_A[i] + seg.s_lo * dt;
            }
        }
    }
    return r;
}

KineticWalkResult kinetic_walk_per_link(
    const PerLinkKineticAABB& per_link_A, const std::vector<double>& times_A,
    const PerLinkKineticAABB& per_link_B, const std::vector<double>& times_B,
    double margin,
    int n_links)
{
    KineticWalkResult r;
    const size_t n = std::min(per_link_A.size(), per_link_B.size());
    if (n < 2) return r;

    for (size_t i = 0; i + 1 < n; ++i) {
        bool any_overlap = false;
        for (int la = 0; la < n_links && !any_overlap; ++la) {
            for (int lb = 0; lb < n_links && !any_overlap; ++lb) {
                r.n_ops++;
                auto seg = segment_overlap_analytical(
                    per_link_A[i][la],   per_link_A[i+1][la],
                    per_link_B[i][lb],   per_link_B[i+1][lb]);
                if (seg.has_overlap) any_overlap = true;
            }
        }
        if (any_overlap) {
            r.n_events++;
            if (r.first_event_time < 0.0) {
                r.first_event_time = times_A[i];  // approximate
            }
        }
    }
    return r;
}


// ------------ Main Cascade filter ----------------------------------
CascadeResult cascade_filter(
    const ActivityGeometry& geo_i,
    const ActivityGeometry& geo_j,
    const KineticCascadeConfig& cfg,
    CascadeStats* stats)
{
    // ---- Tier 1: Static AABB ----
    if (cfg.tier1_static_enabled) {
        if (!geo_i.static_aabb.overlaps(geo_j.static_aabb, cfg.margin)) {
            if (stats) stats->tier1_prunes.fetch_add(1);
            return CascadeResult::PRUNE_TIER1;
        }
    }

    // ---- Tier 2: Kinetic Whole-Robot ----
    if (cfg.tier2_kinetic_enabled) {
        auto r = kinetic_walk_whole(
            geo_i.kinetic_whole, geo_i.times,
            geo_j.kinetic_whole, geo_j.times,
            cfg.margin);
        if (r.n_events == 0) {
            if (stats) stats->tier2_prunes.fetch_add(1);
            return CascadeResult::PRUNE_TIER2;
        }
    }

    // ---- Tier 3: Per-link Kinetic ----
    if (cfg.tier3_per_link_enabled) {
        auto r = kinetic_walk_per_link(
            geo_i.kinetic_per_link, geo_i.times,
            geo_j.kinetic_per_link, geo_j.times,
            cfg.margin, cfg.n_links_per_arm);
        if (r.n_events == 0) {
            if (stats) stats->tier3_prunes.fetch_add(1);
            return CascadeResult::PRUNE_TIER3;
        }
    }

    // Fall through: fire narrow-phase FCL
    if (stats) stats->narrow_fires.fetch_add(1);
    return CascadeResult::FIRE_NARROW;
}


// ------------ Stats logging ----------------------------------------
void CascadeStats::log_summary() const {
    const int t1 = tier1_prunes.load();
    const int t2 = tier2_prunes.load();
    const int t3 = tier3_prunes.load();
    const int nw = narrow_fires.load();
    const int total = t1 + t2 + t3 + nw;
    if (total == 0) return;

    log("Kinetic Cascade breakdown:", LogLevel::HLINFO);
    log("  Tier 1 (Static):      " + std::to_string(t1) + "/" + std::to_string(total)
        + " (" + std::to_string(100.0 * t1 / total) + "%)", LogLevel::HLINFO);
    log("  Tier 2 (Kinetic):     " + std::to_string(t2) + "/" + std::to_string(total)
        + " (" + std::to_string(100.0 * t2 / total) + "%)", LogLevel::HLINFO);
    log("  Tier 3 (Per-link):    " + std::to_string(t3) + "/" + std::to_string(total)
        + " (" + std::to_string(100.0 * t3 / total) + "%)", LogLevel::HLINFO);
    log("  Narrow-phase fire:    " + std::to_string(nw) + "/" + std::to_string(total)
        + " (" + std::to_string(100.0 * nw / total) + "%)", LogLevel::HLINFO);
}


}  // namespace cascade
}  // namespace tpg
