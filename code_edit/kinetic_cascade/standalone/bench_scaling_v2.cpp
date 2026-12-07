// Scaling benchmark v2 · more rigorous.
// Extensions over v1:
//   (a) FCL call reduction: count narrow-phase calls without filter vs with filter
//   (b) Wall-clock timing: precompute + query time per pair
//   (c) Multiple seeds (3) for mean±std
//   (d) Longer trajectories (T=100) closer to real planner output
//
// Output CSV columns:
//   N, seed, pairs, T, baseline_cd_calls, filter_cd_calls, cd_reduction_pct,
//   t1_prune_pct, t2_ev_per_walk, t3_ev_per_walk,
//   precompute_ms, query_ms_total, query_ms_per_pair

#include "aabb.h"
#include "panda_fk.h"
#include "cascade.h"
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <random>
#include <vector>
#include <array>
#include <chrono>

using namespace tpg::cascade;
using Clock = std::chrono::high_resolution_clock;

static const double Q_MIN[7] = {-2.8973, -1.7628, -2.8973, -3.0718, -2.8973, -0.0175, -2.8973};
static const double Q_MAX[7] = { 2.8973,  1.7628,  2.8973, -0.0698,  2.8973,  3.7525,  2.8973};

BasePlacement place_arm_circular(int arm_idx, int N, double radius) {
    double angle = 2.0 * M_PI * arm_idx / N;
    return {{radius * std::cos(angle), radius * std::sin(angle), 0.1},
            {0, 0, angle + M_PI}};
}

void random_q(double q[7], std::mt19937& rng) {
    for (int j = 0; j < 7; ++j) {
        std::uniform_real_distribution<double> dist(Q_MIN[j], Q_MAX[j]);
        q[j] = dist(rng);
    }
}

void synth_trajectory(int T, double dt, std::mt19937& rng,
                      std::vector<double>& q_out, std::vector<double>& times_out) {
    double q0[7], q1[7];
    random_q(q0, rng); random_q(q1, rng);
    q_out.resize(T * 7); times_out.resize(T);
    for (int t = 0; t < T; ++t) {
        double a = (T == 1) ? 0.0 : (double)t / (T - 1);
        times_out[t] = t * dt;
        for (int j = 0; j < 7; ++j) q_out[t * 7 + j] = (1.0 - a) * q0[j] + a * q1[j];
    }
}

std::vector<std::array<Vec3, 9>> compute_arm_lp(const std::vector<double>& q_traj, int T, const BasePlacement& b) {
    std::vector<std::array<Vec3, 9>> out(T);
    for (int t = 0; t < T; ++t) {
        double q[7];
        for (int j = 0; j < 7; ++j) q[j] = q_traj[t * 7 + j];
        panda_link_positions(q, b.xyz, b.rpy, out[t].data());
    }
    return out;
}

int main(int argc, char** argv) {
    int n_trials = (argc > 1) ? std::atoi(argv[1]) : 50;
    int T = (argc > 2) ? std::atoi(argv[2]) : 100;
    const double dt = 0.01;

    KineticCascadeConfig cfg;
    cfg.margin = 0.0; cfg.capsule_radius = 0.08; cfg.n_links = 9;
    cfg.bvh_t3 = true;
    set_count_all_events(true);

    const double radius = 0.6;
    int N_values[] = {2, 3, 4, 6, 8, 12, 16};
    unsigned seeds[] = {42, 1337, 2024};

    printf("N,seed,pairs,T,baseline_cd_calls,filter_cd_calls,cd_reduction_pct,"
           "t1_prune_pct,t2_ev_per_walk,t3_ev_per_walk,"
           "precompute_ms,query_ms_total,query_ms_per_pair\n");

    for (int N : N_values) {
        for (unsigned seed : seeds) {
            std::mt19937 rng(seed);
            std::vector<BasePlacement> bases(N);
            for (int a = 0; a < N; ++a) bases[a] = place_arm_circular(a, N, radius);

            reset_event_stats();

            long baseline_cd_total = 0;    // per-waypoint CD calls without filter
            long filter_cd_total = 0;       // per-waypoint CD calls that reach narrow after filter
            int pairs_total = 0;
            int t1_pruned = 0;
            double precompute_us = 0.0;
            double query_us = 0.0;

            for (int trial = 0; trial < n_trials; ++trial) {
                std::vector<std::vector<std::array<Vec3, 9>>> arm_lps(N);
                std::vector<ActivityGeometry> geos(N);

                auto t0 = Clock::now();
                for (int a = 0; a < N; ++a) {
                    std::vector<double> q, times;
                    synth_trajectory(T, dt, rng, q, times);
                    arm_lps[a] = compute_arm_lp(q, T, bases[a]);
                    geos[a] = compute_activity_geometry(arm_lps[a], times, cfg);
                }
                auto t1 = Clock::now();
                precompute_us += std::chrono::duration<double, std::micro>(t1 - t0).count();

                for (int a = 0; a < N; ++a) {
                    for (int b = a + 1; b < N; ++b) {
                        pairs_total++;
                        // Baseline: every waypoint-pair would be CD-checked
                        baseline_cd_total += T;

                        auto q0 = Clock::now();
                        CascadeResult r;
                        if (!geos[a].static_aabb.overlaps(geos[b].static_aabb)) {
                            r = CascadeResult::PRUNE_T1;
                            t1_pruned++;
                        } else {
                            r = cascade_filter(geos[a], geos[b], cfg);
                        }
                        auto q1 = Clock::now();
                        query_us += std::chrono::duration<double, std::micro>(q1 - q0).count();

                        // Count narrow-phase CDs the filter actually fires
                        // (fire_narrow => T CD calls, else 0)
                        if (r == CascadeResult::FIRE_NARROW) filter_cd_total += T;
                    }
                }
            }

            auto s = get_event_stats();
            double cd_red  = 100.0 * (baseline_cd_total - filter_cd_total) / (double)baseline_cd_total;
            double t1_pct  = 100.0 * t1_pruned / (double)pairs_total;
            double t2_pw   = (s.t2_walks > 0) ? ((double)s.t2_events / s.t2_walks) : 0.0;
            double t3_pw   = (s.t3_walks > 0) ? ((double)s.t3_events / s.t3_walks) : 0.0;
            double q_per   = (pairs_total > 0) ? (query_us / 1000.0 / pairs_total) : 0.0;

            printf("%d,%u,%d,%d,%ld,%ld,%.2f,%.2f,%.2f,%.2f,%.3f,%.3f,%.4f\n",
                   N, seed, pairs_total, T, baseline_cd_total, filter_cd_total, cd_red,
                   t1_pct, t2_pw, t3_pw,
                   precompute_us / 1000.0, query_us / 1000.0, q_per);
            fflush(stdout);
        }
    }

    return 0;
}
