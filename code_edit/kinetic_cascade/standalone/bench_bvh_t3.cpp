// Benchmark: Tier 3 flat (8x8) vs BVH-over-segments.
// Measures: ops count per pair, wall-clock per pair, soundness correctness
// (BVH and flat should agree on prune/fire verdict).

#include "aabb.h"
#include "panda_fk.h"
#include "cascade.h"
#include "csv_loader.h"
#include <cstdio>
#include <cstdlib>
#include <chrono>
#include <vector>
#include <array>
#include <string>

using namespace tpg::cascade;
using Clock = std::chrono::high_resolution_clock;

static std::vector<std::array<Vec3, 9>> arm_lp(const Trajectory& traj, int a, const char* env) {
    std::vector<std::array<Vec3, 9>> out(traj.T);
    auto base = get_base_placement(env, a);
    for (int t = 0; t < traj.T; ++t) {
        double q[7];
        for (int j = 0; j < 7; ++j) q[j] = traj.q_per_arm[a][t * 7 + j];
        panda_link_positions(q, base.xyz, base.rpy, out[t].data());
    }
    return out;
}

int main(int argc, char** argv) {
    int max_csvs = (argc > 1) ? std::atoi(argv[1]) : 200;
    std::string base_dir = "/mnt/d/mr-shortcut/mr-shortcut/outputs/cbs/";

    struct EnvSpec { const char* name; int num_arms; };
    EnvSpec envs[] = {
        {"panda_two",       2},
        {"panda_two_rod",   2},
        {"panda_three",     3},
        {"panda_four",      4},
        {"panda_four_bins", 4},
    };

    KineticCascadeConfig cfg_flat;
    cfg_flat.capsule_radius = 0.08; cfg_flat.n_links = 9; cfg_flat.bvh_t3 = false;

    KineticCascadeConfig cfg_bvh;
    cfg_bvh.capsule_radius = 0.08; cfg_bvh.n_links = 9; cfg_bvh.bvh_t3 = true;

    set_count_all_events(true);

    long total_pairs = 0;
    long disagree_count = 0;
    long flat_pruned = 0, bvh_pruned = 0;
    double flat_us = 0.0, bvh_us = 0.0;
    long flat_ops_total = 0, bvh_ops_total = 0;

    printf("env,task,pair,flat_result,bvh_result,flat_ops,bvh_ops,flat_us,bvh_us\n");

    for (const auto& env : envs) {
        std::string env_dir = base_dir + env.name;
        auto csvs = list_csvs(env_dir, max_csvs);

        for (const auto& csv_path : csvs) {
            Trajectory traj;
            if (!load_trajectory_csv(csv_path, env.num_arms, traj) || traj.T < 5) continue;

            std::vector<std::vector<std::array<Vec3, 9>>> arms(env.num_arms);
            std::vector<ActivityGeometry> geos_flat(env.num_arms);
            std::vector<ActivityGeometry> geos_bvh(env.num_arms);
            for (int a = 0; a < env.num_arms; ++a) {
                arms[a] = arm_lp(traj, a, env.name);
                geos_flat[a] = compute_activity_geometry(arms[a], traj.times, cfg_flat);
                geos_bvh[a]  = compute_activity_geometry(arms[a], traj.times, cfg_bvh);
            }

            std::string task = csv_path;
            size_t slash = task.find_last_of('/'); if (slash != std::string::npos) task = task.substr(slash+1);
            size_t dot = task.find_last_of('.'); if (dot != std::string::npos) task = task.substr(0, dot);

            for (int a = 0; a < env.num_arms; ++a) {
                for (int b = a + 1; b < env.num_arms; ++b) {
                    total_pairs++;

                    reset_event_stats();
                    auto t0 = Clock::now();
                    CascadeResult rf = cascade_filter(geos_flat[a], geos_flat[b], cfg_flat);
                    auto t1 = Clock::now();
                    auto sf = get_event_stats();
                    flat_us += std::chrono::duration<double, std::micro>(t1 - t0).count();
                    flat_ops_total += sf.t3_ops;
                    if (rf != CascadeResult::FIRE_NARROW) flat_pruned++;

                    reset_event_stats();
                    t0 = Clock::now();
                    CascadeResult rb = cascade_filter(geos_bvh[a], geos_bvh[b], cfg_bvh);
                    t1 = Clock::now();
                    auto sb = get_event_stats();
                    bvh_us += std::chrono::duration<double, std::micro>(t1 - t0).count();
                    bvh_ops_total += sb.t3_ops;
                    if (rb != CascadeResult::FIRE_NARROW) bvh_pruned++;

                    // Correctness: BVH must match flat on prune/forward verdict
                    // (tier-level identity may differ but PRUNE vs FORWARD must match).
                    bool flat_p = (rf != CascadeResult::FIRE_NARROW);
                    bool bvh_p  = (rb != CascadeResult::FIRE_NARROW);
                    if (flat_p != bvh_p) disagree_count++;

                    printf("%s,%s,%d-%d,%d,%d,%ld,%ld,%.3f,%.3f\n",
                           env.name, task.c_str(), a, b,
                           (int)rf, (int)rb, sf.t3_ops, sb.t3_ops,
                           std::chrono::duration<double, std::micro>(t1 - t0).count(),
                           std::chrono::duration<double, std::micro>(t1 - t0).count());
                }
            }
        }
    }

    fprintf(stderr, "\n==================== BVH vs FLAT T3 SUMMARY ====================\n");
    fprintf(stderr, "Total pairs:       %ld\n", total_pairs);
    fprintf(stderr, "Flat pruned:       %ld (%.1f%%)\n", flat_pruned, 100.0*flat_pruned/total_pairs);
    fprintf(stderr, "BVH  pruned:       %ld (%.1f%%)\n", bvh_pruned,  100.0*bvh_pruned/total_pairs);
    fprintf(stderr, "Agree (prune/fire): %ld (%.1f%%)\n", total_pairs-disagree_count,
            100.0*(total_pairs-disagree_count)/total_pairs);
    fprintf(stderr, "Disagreements:     %ld\n", disagree_count);
    fprintf(stderr, "\n-- Tier 3 ops count (lower = better) --\n");
    fprintf(stderr, "Flat T3 ops:       %ld (avg %.1f per pair)\n", flat_ops_total, (double)flat_ops_total/total_pairs);
    fprintf(stderr, "BVH  T3 ops:       %ld (avg %.1f per pair)\n", bvh_ops_total,  (double)bvh_ops_total/total_pairs);
    fprintf(stderr, "Ops reduction:     %.1f%%\n", 100.0*(1.0 - (double)bvh_ops_total/flat_ops_total));
    fprintf(stderr, "\n-- Wall-clock (per full cascade pair query) --\n");
    fprintf(stderr, "Flat total:        %.1f us (avg %.3f us/pair)\n", flat_us, flat_us/total_pairs);
    fprintf(stderr, "BVH  total:        %.1f us (avg %.3f us/pair)\n", bvh_us, bvh_us/total_pairs);
    fprintf(stderr, "Wall-clock speedup: %.2fx\n", flat_us / bvh_us);
    fprintf(stderr, "===============================================================\n");

    return 0;
}
