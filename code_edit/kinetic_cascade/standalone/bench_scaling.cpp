// Scaling benchmark · N panda arms placed on a circle, synthetic trajectories.
// Measures T1 prune rate, T2/T3 events per walk as N grows.
// Usage: ./bench_scaling [n_trials=20] [seed=42]
//
// Output CSV columns:
//   N, n_pairs, t1_pruned, t1_prune_pct, t2_walks, t2_events, t2_ev_per_walk,
//   t3_walks, t3_events, t3_ev_per_walk, t1_only_pct, t1_t2_pct, t1_t2_t3_pct

#include "aabb.h"
#include "panda_fk.h"
#include "cascade.h"
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <random>
#include <vector>
#include <array>
#include <string>

using namespace tpg::cascade;

// Panda joint limits (approximate, from URDF)
static const double Q_MIN[7] = {-2.8973, -1.7628, -2.8973, -3.0718, -2.8973, -0.0175, -2.8973};
static const double Q_MAX[7] = { 2.8973,  1.7628,  2.8973, -0.0698,  2.8973,  3.7525,  2.8973};

// Place N arms uniformly on a circle of radius r, each facing the center.
BasePlacement place_arm_circular(int arm_idx, int N, double radius) {
    double angle = 2.0 * M_PI * arm_idx / N;
    double x = radius * std::cos(angle);
    double y = radius * std::sin(angle);
    double z = 0.1;
    // Face center: yaw = angle + pi (point inward)
    double yaw = angle + M_PI;
    return {{x, y, z}, {0, 0, yaw}};
}

// Generate a random joint config within limits
void random_q(double q[7], std::mt19937& rng) {
    for (int j = 0; j < 7; ++j) {
        std::uniform_real_distribution<double> dist(Q_MIN[j], Q_MAX[j]);
        q[j] = dist(rng);
    }
}

// Generate a synthetic trajectory: linear interpolation from random start to random goal
// Returns T waypoints, each with 7 joint values. time[t] = t * dt
void synth_trajectory(int T, double dt, std::mt19937& rng,
                      std::vector<double>& q_out, std::vector<double>& times_out) {
    double q0[7], q1[7];
    random_q(q0, rng);
    random_q(q1, rng);
    q_out.resize(T * 7);
    times_out.resize(T);
    for (int t = 0; t < T; ++t) {
        double alpha = (T == 1) ? 0.0 : (double)t / (T - 1);
        times_out[t] = t * dt;
        for (int j = 0; j < 7; ++j) {
            q_out[t * 7 + j] = (1.0 - alpha) * q0[j] + alpha * q1[j];
        }
    }
}

// Compute link positions for one arm trajectory
std::vector<std::array<Vec3, 9>> compute_arm_lp(
    const std::vector<double>& q_traj, int T,
    const BasePlacement& base)
{
    std::vector<std::array<Vec3, 9>> out(T);
    for (int t = 0; t < T; ++t) {
        double q[7];
        for (int j = 0; j < 7; ++j) q[j] = q_traj[t * 7 + j];
        panda_link_positions(q, base.xyz, base.rpy, out[t].data());
    }
    return out;
}

int main(int argc, char** argv) {
    int n_trials = (argc > 1) ? std::atoi(argv[1]) : 20;
    unsigned seed = (argc > 2) ? std::atoi(argv[2]) : 42u;

    KineticCascadeConfig cfg;
    cfg.margin = 0.0;
    cfg.capsule_radius = 0.08;
    cfg.n_links = 9;

    set_count_all_events(true);

    const double radius = 0.6;  // arm base circle radius
    const int T = 20;           // waypoints per trajectory
    const double dt = 0.05;

    int N_values[] = {2, 3, 4, 6, 8};

    printf("N,n_trials,n_pairs_total,t1_pruned,t1_prune_pct,"
           "t2_walks,t2_events,t2_ev_per_walk,"
           "t3_walks,t3_events,t3_ev_per_walk\n");

    for (int N : N_values) {
        std::mt19937 rng(seed);

        // Base placements
        std::vector<BasePlacement> bases(N);
        for (int a = 0; a < N; ++a) bases[a] = place_arm_circular(a, N, radius);

        reset_event_stats();

        int n_pairs_total = 0;
        int n_t1_pruned = 0;

        for (int trial = 0; trial < n_trials; ++trial) {
            // Generate N synthetic trajectories
            std::vector<std::vector<std::array<Vec3, 9>>> arm_lps(N);
            std::vector<ActivityGeometry> geos(N);

            for (int a = 0; a < N; ++a) {
                std::vector<double> q_traj, times;
                synth_trajectory(T, dt, rng, q_traj, times);
                arm_lps[a] = compute_arm_lp(q_traj, T, bases[a]);
                geos[a] = compute_activity_geometry(arm_lps[a], times, cfg);
            }

            // All pairs
            for (int a = 0; a < N; ++a) {
                for (int b = a + 1; b < N; ++b) {
                    // Check T1 manually (static AABB overlap)
                    bool t1_overlap = geos[a].static_aabb.overlaps(geos[b].static_aabb);
                    if (!t1_overlap) {
                        n_t1_pruned++;
                    } else {
                        // Run full cascade to count T2/T3 events
                        (void)cascade_filter(geos[a], geos[b], cfg);
                    }
                    n_pairs_total++;
                }
            }
        }

        auto s = get_event_stats();
        double t1_pct = (n_pairs_total > 0) ? (100.0 * n_t1_pruned / n_pairs_total) : 0.0;
        double t2_pw  = (s.t2_walks > 0) ? ((double)s.t2_events / s.t2_walks) : 0.0;
        double t3_pw  = (s.t3_walks > 0) ? ((double)s.t3_events / s.t3_walks) : 0.0;

        printf("%d,%d,%d,%d,%.2f,%d,%ld,%.2f,%d,%ld,%.2f\n",
               N, n_trials, n_pairs_total, n_t1_pruned, t1_pct,
               s.t2_walks, s.t2_events, t2_pw,
               s.t3_walks, s.t3_events, t3_pw);
        fflush(stdout);
    }

    return 0;
}
