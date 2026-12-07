// Standalone Cascade unit test.
// Reads mr-shortcut CSVs, runs full Cascade + GT, prints per-Tier + soundness stats.
// GOAL: match Python soundness_check_v3.py output (66.5% sound prune on Panda 158 pair).
//
// Usage:
//   ./test_cascade                                  # runs default 3-env Panda survey
//   ./test_cascade <trajectory.csv> <num_arms>      # run on one CSV
//
#include "aabb.h"
#include "panda_fk.h"
#include "cascade.h"
#include "csv_loader.h"
#include <cstdio>
#include <cstring>
#include <string>
#include <vector>
#include <array>

using namespace tpg::cascade;

// -----------------------------------------------------------------
// Convert a trajectory into (T, 9, 3) link positions for one arm
static std::vector<std::array<Vec3, 9>> compute_arm_link_positions(
    const Trajectory& traj, int arm_idx, const char* env_name)
{
    std::vector<std::array<Vec3, 9>> out(traj.T);
    auto base = get_base_placement(env_name, arm_idx);
    for (int t = 0; t < traj.T; ++t) {
        double q[7];
        for (int j = 0; j < 7; ++j)
            q[j] = traj.q_per_arm[arm_idx][t * 7 + j];
        panda_link_positions(q, base.xyz, base.rpy, out[t].data());
    }
    return out;
}


struct SurveyStats {
    int total_pairs = 0;
    int tier1 = 0, tier2 = 0, tier3 = 0, narrow = 0;
    int gt_collisions = 0;
    int unsound = 0;

    double prune_pct() const {
        return total_pairs ? 100.0 * (tier1+tier2+tier3) / total_pairs : 0.0;
    }
};

struct EnvSpec {
    const char* name;
    int num_arms;
    const char* dir;
};


int main(int argc, char* argv[]) {
    const std::string base_dir = "/sessions/ecstatic-trusting-meitner/mnt/mr-shortcut/mr-shortcut/outputs/tpgs/";

    EnvSpec envs[] = {
        {"panda_two",   2, "t=15.0_RRTConnect_panda_two"},
        {"panda_three", 3, "t=15.0_RRTConnect_panda_three"},
        {"panda_four",  4, "t=15.0_RRTConnect_panda_four"},
    };
    const int n_envs = sizeof(envs) / sizeof(envs[0]);

    KineticCascadeConfig cfg;
    cfg.margin = 0.0;
    cfg.capsule_radius = 0.08;
    cfg.n_links = 9;

    printf("C++ Standalone Cascade test — Panda 3 envs, margin=%.1fcm, radius=%.0fcm\n",
           cfg.margin * 100, cfg.capsule_radius * 100);
    printf("=====================================================================\n");

    SurveyStats total;
    for (int e = 0; e < n_envs; ++e) {
        const auto& env = envs[e];
        std::string full_dir = base_dir + env.dir;
        auto csvs = list_csvs(full_dir, 20);
        printf("\n[%s] %d tasks found (using first 20)\n", env.name, (int)csvs.size());

        SurveyStats env_stats;
        for (const auto& csv : csvs) {
            Trajectory traj;
            if (!load_trajectory_csv(csv, env.num_arms, traj) || traj.T < 5) continue;

            std::vector<std::vector<std::array<Vec3, 9>>> arms(env.num_arms);
            std::vector<ActivityGeometry> geos(env.num_arms);
            for (int a = 0; a < env.num_arms; ++a) {
                arms[a] = compute_arm_link_positions(traj, a, env.name);
                geos[a] = compute_activity_geometry(arms[a], traj.times, cfg);
            }

            for (int a = 0; a < env.num_arms; ++a) {
                for (int b = a + 1; b < env.num_arms; ++b) {
                    CascadeResult res = cascade_filter(geos[a], geos[b], cfg);
                    bool gt = ground_truth_capsule_collides(arms[a], arms[b], cfg.capsule_radius);
                    env_stats.total_pairs++;
                    switch (res) {
                        case CascadeResult::PRUNE_T1: env_stats.tier1++; break;
                        case CascadeResult::PRUNE_T2: env_stats.tier2++; break;
                        case CascadeResult::PRUNE_T3: env_stats.tier3++; break;
                        case CascadeResult::FIRE_NARROW: env_stats.narrow++; break;
                    }
                    if (gt) env_stats.gt_collisions++;
                    bool pruned = (res != CascadeResult::FIRE_NARROW);
                    if (pruned && gt) env_stats.unsound++;
                }
            }
        }

        printf("  Total pairs: %d\n", env_stats.total_pairs);
        printf("  Tier 1: %3d (%.1f%%)\n", env_stats.tier1, 100.0*env_stats.tier1/env_stats.total_pairs);
        printf("  Tier 2: %3d (%.1f%%)\n", env_stats.tier2, 100.0*env_stats.tier2/env_stats.total_pairs);
        printf("  Tier 3: %3d (%.1f%%)\n", env_stats.tier3, 100.0*env_stats.tier3/env_stats.total_pairs);
        printf("  Narrow: %3d (%.1f%%)\n", env_stats.narrow, 100.0*env_stats.narrow/env_stats.total_pairs);
        printf("  GT collisions: %d\n", env_stats.gt_collisions);
        printf("  Unsound: %d\n", env_stats.unsound);
        printf("  Prune rate: %.1f%%\n", env_stats.prune_pct());

        total.total_pairs   += env_stats.total_pairs;
        total.tier1         += env_stats.tier1;
        total.tier2         += env_stats.tier2;
        total.tier3         += env_stats.tier3;
        total.narrow        += env_stats.narrow;
        total.gt_collisions += env_stats.gt_collisions;
        total.unsound       += env_stats.unsound;
    }

    printf("\n=====================================================================\n");
    printf("AGGREGATE (Panda 158 pair, C++ vs Python target):\n");
    printf("  Total pairs:      %d  (Python: 158)\n", total.total_pairs);
    printf("  Tier 1 (Static):  %3d (%.1f%%)  (Python: 72 / 45.6%%)\n",
           total.tier1, 100.0*total.tier1/total.total_pairs);
    printf("  Tier 2 (Kinetic): %3d (%.1f%%)  (Python: 15 / 9.5%%)\n",
           total.tier2, 100.0*total.tier2/total.total_pairs);
    printf("  Tier 3 (Per-lnk): %3d (%.1f%%)  (Python: 18 / 11.4%%)\n",
           total.tier3, 100.0*total.tier3/total.total_pairs);
    printf("  Narrow-phase:     %3d (%.1f%%)  (Python: 53 / 33.5%%)\n",
           total.narrow, 100.0*total.narrow/total.total_pairs);
    printf("  Total prune:      %.1f%%       (Python: 66.5%%)\n", total.prune_pct());
    printf("  GT collisions:    %d          (Python: 22)\n", total.gt_collisions);
    printf("  UNSOUND:          %d          (Python: 0)  %s\n",
           total.unsound, total.unsound == 0 ? "✅ SOUND" : "⚠ UNSOUND!");
    printf("=====================================================================\n");

    if (total.unsound > 0) {
        printf("\n⚠ TEST FAILED: C++ has unsound cases. Need to fix.\n");
        return 1;
    }
    if (std::abs(total.prune_pct() - 66.5) > 3.0) {
        printf("\n⚠ TEST DEVIATION: C++ prune rate differs > 3%% from Python. Investigate.\n");
        return 2;
    }
    printf("\n✅ TEST PASSED: C++ Cascade matches Python (within 3%% prune-rate).\n");
    return 0;
}
