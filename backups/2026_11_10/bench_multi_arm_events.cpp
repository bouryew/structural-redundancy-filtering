// Multi-arm event count experiment
// 跑 panda_two / panda_three / panda_four × trajectory CSVs, 統計每 env event 數
// 用來驗證 KDS event 數在 N-arm 的 scaling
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
    // Base dir: absolute path to mr-shortcut CBS trajectories
    std::string base_dir = "/sessions/ecstatic-trusting-meitner/mnt/mr-shortcut/mr-shortcut/outputs/cbs/";
    if (argc > 1) base_dir = argv[1];

    struct EnvSpec { const char* name; int num_arms; };
    EnvSpec envs[] = {
        {"panda_two",      2},
        {"panda_two_rod",  2},
        {"panda_three",    3},
        {"panda_four",     4},
        {"panda_four_bins",4},
    };

    KineticCascadeConfig cfg;
    cfg.margin = 0.0;
    cfg.capsule_radius = 0.08;
    cfg.n_links = 9;

    // Enable ALL event counting (no early break) so we get full event stats
    set_count_all_events(true);

    printf("env,arm_count,n_traj,n_pairs,t2_walks,t2_events,t2_ops,t3_walks,t3_events,t3_ops\n");

    for (const auto& env : envs) {
        std::string full_dir = base_dir + env.name;
        auto csvs = list_csvs(full_dir, 30);  // up to 30 trajectories per env

        reset_event_stats();

        int n_pairs_total = 0;
        int n_traj_loaded = 0;

        for (const auto& csv : csvs) {
            Trajectory traj;
            if (!load_trajectory_csv(csv, env.num_arms, traj) || traj.T < 5) continue;
            n_traj_loaded++;

            // Precompute link positions and geometry for each arm
            std::vector<std::vector<std::array<Vec3, 9>>> arms(env.num_arms);
            std::vector<ActivityGeometry> geos(env.num_arms);
            for (int a = 0; a < env.num_arms; ++a) {
                arms[a] = arm_lp(traj, a, env.name);
                geos[a] = compute_activity_geometry(arms[a], traj.times, cfg);
            }

            // For each cross-arm pair (a, b), run cascade_filter
            for (int a = 0; a < env.num_arms; ++a) {
                for (int b = a + 1; b < env.num_arms; ++b) {
                    (void)cascade_filter(geos[a], geos[b], cfg);
                    n_pairs_total++;
                }
            }
        }

        auto s = get_event_stats();
        printf("%s,%d,%d,%d,%d,%ld,%ld,%d,%ld,%ld\n",
               env.name, env.num_arms, n_traj_loaded, n_pairs_total,
               s.t2_walks, s.t2_events, s.t2_ops,
               s.t3_walks, s.t3_events, s.t3_ops);
        fflush(stdout);
    }

    return 0;
}
