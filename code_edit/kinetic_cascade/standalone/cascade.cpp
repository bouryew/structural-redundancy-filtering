#include "cascade.h"
#include <algorithm>
#include <cmath>

namespace tpg::cascade {

// === Multi-arm event count experiment ===
static long g_t2_events = 0, g_t3_events = 0;
static long g_t2_ops = 0, g_t3_ops = 0;
static int g_t2_walks = 0, g_t3_walks = 0;
static bool g_count_all_events = false;
void reset_event_stats() { g_t2_events=g_t3_events=g_t2_ops=g_t3_ops=0; g_t2_walks=g_t3_walks=0; }
void set_count_all_events(bool v) { g_count_all_events = v; }
EventStats get_event_stats() { return {g_t2_events, g_t3_events, g_t2_ops, g_t3_ops, g_t2_walks, g_t3_walks}; }


ActivityGeometry compute_activity_geometry(
    const std::vector<std::array<Vec3, 9>>& lp,
    const std::vector<double>& times,
    const KineticCascadeConfig& cfg)
{
    ActivityGeometry geo;
    geo.times = times;
    const int T = (int)lp.size();

    // Resolve per-link radii (fall back to capsule_radius if entry is zero)
    std::array<double, 9> link_r;
    double max_r = cfg.capsule_radius;
    for (int i = 0; i < 9; ++i) {
        link_r[i] = (cfg.per_link_radii[i] > 0.0) ? cfg.per_link_radii[i] : cfg.capsule_radius;
        if (link_r[i] > max_r) max_r = link_r[i];
    }

    // Tier 1: bound over ALL waypoints × ALL links, then inflate by max_r (over-approx)
    for (const auto& row : lp) {
        for (const auto& p : row) geo.static_aabb.expand(p[0], p[1], p[2]);
    }
    geo.static_aabb.inflate(max_r);

    // Tier 2: per-waypoint whole-robot inflated by max_r (over-approx)
    if (cfg.tier2_enabled) {
        geo.whole_per_wp.reserve(T);
        for (const auto& row : lp) {
            AABB b;
            for (const auto& p : row) b.expand(p[0], p[1], p[2]);
            b.inflate(max_r);
            geo.whole_per_wp.push_back(b);
        }
    }

    // Tier 3: per-SEGMENT per-waypoint (8 segments between 9 link points,
    // each bounded by AABB covering the full capsule swept volume between
    // the two endpoints, inflated by max of the two endpoint radii).
    // This correctly bounds segment-midpoint collisions that a point-based
    // AABB would miss.
    if (cfg.tier3_enabled) {
        geo.link_per_wp.reserve(T);
        if (cfg.bvh_t3) geo.bvh_per_wp.reserve(T);
        for (const auto& row : lp) {
            std::vector<AABB> seg_row;
            seg_row.reserve(8);
            for (int s = 0; s < 8; ++s) {
                const auto& p1 = row[s];
                const auto& p2 = row[s + 1];
                const double r_s = std::max(link_r[s], link_r[s + 1]);
                AABB b;
                b.xmin = std::min(p1[0], p2[0]) - r_s;
                b.xmax = std::max(p1[0], p2[0]) + r_s;
                b.ymin = std::min(p1[1], p2[1]) - r_s;
                b.ymax = std::max(p1[1], p2[1]) + r_s;
                b.zmin = std::min(p1[2], p2[2]) - r_s;
                b.zmax = std::max(p1[2], p2[2]) + r_s;
                seg_row.push_back(b);
            }
            geo.link_per_wp.push_back(std::move(seg_row));
        }
        // Build per-INTERVAL BVHs (not per-waypoint) so each BVH covers the
        // time interval [t, t+1] by taking union of segment AABBs at both
        // endpoints. This matches flat Tier 3's analytical segment-sweep
        // semantics and avoids missing midpoint overlaps.
        if (cfg.bvh_t3 && T >= 2) {
            auto union_aabb = [](const AABB& a, const AABB& b) {
                AABB r;
                r.xmin = std::min(a.xmin, b.xmin); r.xmax = std::max(a.xmax, b.xmax);
                r.ymin = std::min(a.ymin, b.ymin); r.ymax = std::max(a.ymax, b.ymax);
                r.zmin = std::min(a.zmin, b.zmin); r.zmax = std::max(a.zmax, b.zmax);
                return r;
            };
            geo.bvh_per_wp.reserve(T - 1);
            for (int t = 0; t + 1 < T; ++t) {
                SegBVH bvh;
                for (int i = 0; i < 8; ++i) {
                    bvh.node[7 + i] = union_aabb(geo.link_per_wp[t][i],
                                                  geo.link_per_wp[t+1][i]);
                }
                for (int p = 6; p >= 0; --p) {
                    bvh.node[p] = union_aabb(bvh.node[2*p+1], bvh.node[2*p+2]);
                }
                geo.bvh_per_wp.push_back(bvh);
            }
        }
    }
    return geo;
}

// Collect candidate leaf (segment-index) pairs that might overlap, by
// recursive descent of two BVHs. Each leaf node has idx in [7..14], so
// seg_idx = node_idx - 7.
// Early-exits any subtree whose ancestor pair is disjoint.
static void bvh_collect_leaf_pairs(const SegBVH& a, const SegBVH& b,
                                   int ia, int ib, double margin,
                                   std::vector<std::pair<int,int>>& out_pairs,
                                   long& out_ops) {
    out_ops++;
    if (!a.node[ia].overlaps(b.node[ib], margin)) return;
    if (ia >= 7 && ib >= 7) {
        out_pairs.emplace_back(ia - 7, ib - 7);
        return;
    }
    if (ia >= 7) {
        bvh_collect_leaf_pairs(a, b, ia, 2*ib+1, margin, out_pairs, out_ops);
        bvh_collect_leaf_pairs(a, b, ia, 2*ib+2, margin, out_pairs, out_ops);
    } else if (ib >= 7) {
        bvh_collect_leaf_pairs(a, b, 2*ia+1, ib, margin, out_pairs, out_ops);
        bvh_collect_leaf_pairs(a, b, 2*ia+2, ib, margin, out_pairs, out_ops);
    } else {
        bvh_collect_leaf_pairs(a, b, 2*ia+1, 2*ib+1, margin, out_pairs, out_ops);
        bvh_collect_leaf_pairs(a, b, 2*ia+1, 2*ib+2, margin, out_pairs, out_ops);
        bvh_collect_leaf_pairs(a, b, 2*ia+2, 2*ib+1, margin, out_pairs, out_ops);
        bvh_collect_leaf_pairs(a, b, 2*ia+2, 2*ib+2, margin, out_pairs, out_ops);
    }
}


// Solve linear function delta(s) = d_start + (d_end - d_start) * s >= 0
// Returns whether ANY s ∈ [0,1] has delta >= 0, and if so the sub-interval.
static bool solve_geq_zero(double d_start, double d_end,
                           double& s_lo, double& s_hi)
{
    if (d_start >= 0.0 && d_end >= 0.0) { s_lo = 0.0; s_hi = 1.0; return true; }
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

SegOverlap segment_overlap_analytical(
    const AABB& A_i, const AABB& A_j,
    const AABB& B_i, const AABB& B_j)
{
    SegOverlap out{false, 0.0, 0.0};
    double lo = 0.0, hi = 1.0;

#define CHECK_AXIS(SUFFIX)                                                        \
    do {                                                                          \
        double s1_lo, s1_hi, s2_lo, s2_hi;                                        \
        if (!solve_geq_zero(A_i.SUFFIX##max - B_i.SUFFIX##min,                    \
                            A_j.SUFFIX##max - B_j.SUFFIX##min,                    \
                            s1_lo, s1_hi)) return out;                            \
        if (!solve_geq_zero(B_i.SUFFIX##max - A_i.SUFFIX##min,                    \
                            B_j.SUFFIX##max - A_j.SUFFIX##min,                    \
                            s2_lo, s2_hi)) return out;                            \
        double lo_ax, hi_ax;                                                      \
        if (!interval_intersect(s1_lo, s1_hi, s2_lo, s2_hi, lo_ax, hi_ax))        \
            return out;                                                           \
        if (!interval_intersect(lo, hi, lo_ax, hi_ax, lo, hi)) return out;        \
    } while (0)

    CHECK_AXIS(x);
    CHECK_AXIS(y);
    CHECK_AXIS(z);
#undef CHECK_AXIS

    out.has_overlap = true;
    out.s_lo = lo;
    out.s_hi = hi;
    return out;
}


CascadeResult cascade_filter(
    const ActivityGeometry& geo_i,
    const ActivityGeometry& geo_j,
    const KineticCascadeConfig& cfg)
{
    // Tier 1
    if (cfg.tier1_enabled) {
        if (!geo_i.static_aabb.overlaps(geo_j.static_aabb, cfg.margin))
            return CascadeResult::PRUNE_T1;
    }
    // Tier 2: analytical segment sweep
    if (cfg.tier2_enabled) {
        int n = std::min(geo_i.whole_per_wp.size(), geo_j.whole_per_wp.size());
        bool any_event = false;
        int local_events = 0, local_ops = 0;
        for (int t = 0; t + 1 < n; ++t) {
            local_ops++;
            auto seg = segment_overlap_analytical(
                geo_i.whole_per_wp[t], geo_i.whole_per_wp[t+1],
                geo_j.whole_per_wp[t], geo_j.whole_per_wp[t+1]);
            if (seg.has_overlap) { any_event = true; local_events++; if (!g_count_all_events) break; }
        }
        g_t2_walks++; g_t2_events += local_events; g_t2_ops += local_ops;
        if (!any_event) return CascadeResult::PRUNE_T2;
    }
    // Tier 3: either flat L×L segment sweep, or BVH-based (if cfg.bvh_t3 set
    // and bvh_per_wp precomputed).
    if (cfg.tier3_enabled) {
        int n = std::min(geo_i.link_per_wp.size(), geo_j.link_per_wp.size());
        int local_events = 0;
        long local_ops = 0;
        const bool use_bvh = cfg.bvh_t3
                             && !geo_i.bvh_per_wp.empty()
                             && !geo_j.bvh_per_wp.empty();
        if (use_bvh) {
            // BVH is used as a PRE-FILTER: traverse per-interval BVH to find
            // candidate leaf-pairs (subset of 8x8 = 64), then fall back to
            // analytical segment_overlap at those candidates. Matches flat
            // semantics exactly while skipping most non-candidate pairs.
            int n_int = std::min(geo_i.bvh_per_wp.size(), geo_j.bvh_per_wp.size());
            std::vector<std::pair<int,int>> cands;
            cands.reserve(32);
            for (int t = 0; t < n_int; ++t) {
                cands.clear();
                bvh_collect_leaf_pairs(geo_i.bvh_per_wp[t], geo_j.bvh_per_wp[t],
                                       0, 0, cfg.margin, cands, local_ops);
                bool t_had_overlap = false;
                for (auto [sa, sb] : cands) {
                    local_ops++;
                    auto seg = segment_overlap_analytical(
                        geo_i.link_per_wp[t][sa],   geo_i.link_per_wp[t+1][sa],
                        geo_j.link_per_wp[t][sb],   geo_j.link_per_wp[t+1][sb]);
                    if (seg.has_overlap) {
                        t_had_overlap = true;
                        if (!g_count_all_events) break;
                    }
                }
                if (t_had_overlap) local_events++;
                if (!g_count_all_events && local_events > 0) break;
            }
        } else {
            const int L = (n > 0 && !geo_i.link_per_wp[0].empty())
                          ? (int)geo_i.link_per_wp[0].size()
                          : cfg.n_links;
            for (int t = 0; t + 1 < n; ++t) {
                bool t_had_overlap = false;
                for (int la = 0; la < L; ++la) {
                    for (int lb = 0; lb < L; ++lb) {
                        local_ops++;
                        auto seg = segment_overlap_analytical(
                            geo_i.link_per_wp[t][la],   geo_i.link_per_wp[t+1][la],
                            geo_j.link_per_wp[t][lb],   geo_j.link_per_wp[t+1][lb]);
                        if (seg.has_overlap) { t_had_overlap = true; if (!g_count_all_events) { la=L; lb=L; } }
                    }
                }
                if (t_had_overlap) local_events++;
                if (!g_count_all_events && local_events > 0) break;
            }
        }
        g_t3_walks++; g_t3_events += local_events; g_t3_ops += local_ops;
        if (local_events == 0) return CascadeResult::PRUNE_T3;
    }
    return CascadeResult::FIRE_NARROW;
}


// Segment-segment distance (Ericson §5.1.9)
double segment_segment_distance(const Vec3& p1, const Vec3& p2,
                                const Vec3& q1, const Vec3& q2)
{
    Vec3 d1 = {p2[0]-p1[0], p2[1]-p1[1], p2[2]-p1[2]};
    Vec3 d2 = {q2[0]-q1[0], q2[1]-q1[1], q2[2]-q1[2]};
    Vec3 r  = {p1[0]-q1[0], p1[1]-q1[1], p1[2]-q1[2]};
    double a = d1[0]*d1[0]+d1[1]*d1[1]+d1[2]*d1[2];
    double e = d2[0]*d2[0]+d2[1]*d2[1]+d2[2]*d2[2];
    double f = d2[0]*r[0]+d2[1]*r[1]+d2[2]*r[2];
    const double EPS = 1e-9;
    double s = 0.0, t = 0.0;
    if (a <= EPS && e <= EPS) {
        double dx=p1[0]-q1[0], dy=p1[1]-q1[1], dz=p1[2]-q1[2];
        return std::sqrt(dx*dx+dy*dy+dz*dz);
    }
    if (a <= EPS) {
        t = std::clamp(f/e, 0.0, 1.0);
    } else {
        double c = d1[0]*r[0]+d1[1]*r[1]+d1[2]*r[2];
        if (e <= EPS) {
            s = std::clamp(-c/a, 0.0, 1.0);
        } else {
            double b = d1[0]*d2[0]+d1[1]*d2[1]+d1[2]*d2[2];
            double denom = a*e - b*b;
            if (std::abs(denom) > EPS) s = std::clamp((b*f-c*e)/denom, 0.0, 1.0);
            t = (b*s+f)/e;
            if (t < 0.0) { t = 0.0; s = std::clamp(-c/a, 0.0, 1.0); }
            else if (t > 1.0) { t = 1.0; s = std::clamp((b-c)/a, 0.0, 1.0); }
        }
    }
    double cx = (p1[0]+s*d1[0])-(q1[0]+t*d2[0]);
    double cy = (p1[1]+s*d1[1])-(q1[1]+t*d2[1]);
    double cz = (p1[2]+s*d1[2])-(q1[2]+t*d2[2]);
    return std::sqrt(cx*cx+cy*cy+cz*cz);
}


bool ground_truth_capsule_collides(
    const std::vector<std::array<Vec3, 9>>& lp_A,
    const std::vector<std::array<Vec3, 9>>& lp_B,
    double radius)
{
    int T = std::min(lp_A.size(), lp_B.size());
    const int n_caps = 8;   // 9 link origins → 8 capsules
    double twice_r = 2.0 * radius;
    for (int t = 0; t < T; ++t) {
        for (int i = 0; i < n_caps; ++i) {
            for (int j = 0; j < n_caps; ++j) {
                double d = segment_segment_distance(
                    lp_A[t][i], lp_A[t][i+1], lp_B[t][j], lp_B[t][j+1]);
                if (d < twice_r) return true;
            }
        }
    }
    return false;
}

}  // namespace tpg::cascade
