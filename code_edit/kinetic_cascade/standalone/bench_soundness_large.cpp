// Soundness check at scale · all available trajectories across 5 Panda envs.
// For each arm pair in each trajectory:
//   1. Run 3-tier cascade filter → classify as PRUNE_T1/T2/T3/FIRE_NARROW
//   2. Run exhaustive ground-truth capsule-capsule CD at every waypoint
//   3. Count unsound = (cascade pruned AND ground truth collides)
//
// Usage: ./bench_soundness_large [max_csvs_per_env=200]

#include "aabb.h"
#include "panda_fk.h"
#include "cascade.h"
#include "csv_loader.h"
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <array>
#include <string>

using namespace tpg::cascade;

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
    double radius = (argc > 2) ? std::atof(argv[2]) : 0.08;
    std::string base_dir = "/mnt/d/mr-shortcut/mr-shortcut/outputs/cbs/";

    struct EnvSpec { const char* name; int num_arms; };
    EnvSpec envs[] = {
        {"panda_two",       2},
        {"panda_two_rod",   2},
        {"panda_three",     3},
        {"panda_four",      4},
        {"panda_four_bins", 4},
    };

    KineticCascadeConfig cfg;
    cfg.margin = 0.0;
    cfg.capsule_radius = radius;
    cfg.n_links = 9;
    fprintf(stderr, "Running soundness check with capsule_radius = %.3f m\n", radius);

    long total = 0;
    long pruned_t1 = 0, pruned_t2 = 0, pruned_t3 = 0, fire_narrow = 0;
    long gt_collides = 0;
    long unsound = 0;
    long unsound_t1 = 0, unsound_t2 = 0, unsound_t3 = 0;

    printf("env,task,pair,result,gt,unsound\n");

    for (const auto& env : envs) {
        std::string env_dir = base_dir + env.name;
        auto csvs = list_csvs(env_dir, max_csvs);

        for (const auto& csv_path : csvs) {
            Trajectory traj;
            if (!load_trajectory_csv(csv_path, env.num_arms, traj) || traj.T < 5) continue;

            std::vector<std::vector<std::array<Vec3, 9>>> arms(env.num_arms);
            std::vector<ActivityGeometry> geos(env.num_arms);
            for (int a = 0; a < env.num_arms; ++a) {
                arms[a] = arm_lp(traj, a, env.name);
                geos[a] = compute_activity_geometry(arms[a], traj.times, cfg);
            }

            // Extract task name from path
            std::string task = csv_path;
            size_t slash = task.find_last_of('/');
            if (slash != std::string::npos) task = task.substr(slash + 1);
            size_t dot = task.find_last_of('.');
            if (dot != std::string::npos) task = task.substr(0, dot);

            for (int a = 0; a < env.num_arms; ++a) {
                for (int b = a + 1; b < env.num_arms; ++b) {
                    total++;
                    CascadeResult r = cascade_filter(geos[a], geos[b], cfg);
                    bool pruned = (r != CascadeResult::FIRE_NARROW);
                    bool gt = ground_truth_capsule_collides(arms[a], arms[b], cfg.capsule_radius);
                    bool is_unsound = (pruned && gt);

                    const char* tier_str = "";
                    switch (r) {
                        case CascadeResult::PRUNE_T1: pruned_t1++; tier_str = "T1"; break;
                        case CascadeResult::PRUNE_T2: pruned_t2++; tier_str = "T2"; break;
                        case CascadeResult::PRUNE_T3: pruned_t3++; tier_str = "T3"; break;
                        case CascadeResult::FIRE_NARROW: fire_narrow++; tier_str = "NARROW"; break;
                    }
                    if (gt) gt_collides++;
                    if (is_unsound) {
                        unsound++;
                        if (r == CascadeResult::PRUNE_T1) unsound_t1++;
                        if (r == CascadeResult::PRUNE_T2) unsound_t2++;
                        if (r == CascadeResult::PRUNE_T3) unsound_t3++;
                    }

                    printf("%s,%s,%d-%d,%s,%d,%d\n",
                           env.name, task.c_str(), a, b,
                           tier_str, gt ? 1 : 0, is_unsound ? 1 : 0);
                }
            }
        }
    }

    // Summary to stderr so it doesn't mix with CSV
    fprintf(stderr, "\n==================== SOUNDNESS SUMMARY ====================\n");
    fprintf(stderr, "Total pairs sampled:  %ld\n", total);
    fprintf(stderr, "Cascade pruned:       %ld (%.1f%%)\n",
            pruned_t1+pruned_t2+pruned_t3, 100.0*(pruned_t1+pruned_t2+pruned_t3)/total);
    fprintf(stderr, "  T1 prunes:          %ld (%.1f%%)\n", pruned_t1, 100.0*pruned_t1/total);
    fprintf(stderr, "  T2 prunes:          %ld (%.1f%%)\n", pruned_t2, 100.0*pruned_t2/total);
    fprintf(stderr, "  T3 prunes:          %ld (%.1f%%)\n", pruned_t3, 100.0*pruned_t3/total);
    fprintf(stderr, "Passed to narrow:     %ld (%.1f%%)\n", fire_narrow, 100.0*fire_narrow/total);
    fprintf(stderr, "GT collides:          %ld (%.1f%%)\n", gt_collides, 100.0*gt_collides/total);
    fprintf(stderr, "\nUNSOUND:              %ld\n", unsound);
    fprintf(stderr, "  Unsound at T1:      %ld\n", unsound_t1);
    fprintf(stderr, "  Unsound at T2:      %ld\n", unsound_t2);
    fprintf(stderr, "  Unsound at T3:      %ld\n", unsound_t3);
    fprintf(stderr, "===========================================================\n");

    return 0;
}
