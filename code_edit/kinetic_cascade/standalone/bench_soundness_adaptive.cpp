// Soundness check with ADAPTIVE per-link capsule radius.
// Same 1381-pair sample as bench_soundness_large, but Tier 3 uses per-link r
// based on Panda URDF-derived link envelope radii (hardcoded below).
//
// Also runs ground truth with per-link radii (max of two segment radii per pair)
// for fair comparison.
//
// Usage: ./bench_soundness_adaptive [max_csvs_per_env=200]

#include "aabb.h"
#include "panda_fk.h"
#include "cascade.h"
#include "csv_loader.h"
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <array>
#include <string>
#include <algorithm>

using namespace tpg::cascade;

// Panda link capsule radii — estimated from URDF link visual meshes.
// Index: 0 = base, 1-7 = joint origins, 8 = flange tip.
// Base and gripper are wider; thin forearm links are narrower.
static const std::array<double, 9> PANDA_LINK_R = {
    0.10,  // link 0: base disk (widest)
    0.095, // link 1: shoulder
    0.09,  // link 2: upper arm
    0.08,  // link 3: elbow
    0.075, // link 4: forearm
    0.07,  // link 5: wrist 1
    0.07,  // link 6: wrist 2
    0.10,  // link 7: hand/gripper (wide)
    0.05,  // link 8: flange tip (narrow)
};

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

// Ground truth with per-link radii: for each segment pair (ℓ_a, ℓ_b),
// capsule radius is max of the two segment's endpoint radii.
// (segment ℓ bounds the capsule between link point ℓ and ℓ+1, so use
// max(link_r[ℓ], link_r[ℓ+1]) as its effective capsule radius.)
static bool gt_capsule_collides_adaptive(
    const std::vector<std::array<Vec3, 9>>& lp_A,
    const std::vector<std::array<Vec3, 9>>& lp_B,
    const std::array<double, 9>& radii_A,
    const std::array<double, 9>& radii_B)
{
    int T = std::min((int)lp_A.size(), (int)lp_B.size());
    const int n_caps = 8;
    for (int t = 0; t < T; ++t) {
        for (int i = 0; i < n_caps; ++i) {
            double r_a = std::max(radii_A[i], radii_A[i+1]);
            for (int j = 0; j < n_caps; ++j) {
                double r_b = std::max(radii_B[j], radii_B[j+1]);
                double d = segment_segment_distance(
                    lp_A[t][i], lp_A[t][i+1], lp_B[t][j], lp_B[t][j+1]);
                if (d < r_a + r_b) return true;
            }
        }
    }
    return false;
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

    KineticCascadeConfig cfg;
    cfg.margin = 0.0;
    cfg.capsule_radius = 0.08;  // fallback (will be overridden by per_link_radii)
    cfg.n_links = 9;
    cfg.per_link_radii = PANDA_LINK_R;

    fprintf(stderr, "ADAPTIVE SOUNDNESS: per-link radii = [");
    for (int i = 0; i < 9; ++i) fprintf(stderr, " %.3f", PANDA_LINK_R[i]);
    fprintf(stderr, " ]\n");
    fprintf(stderr, "max r = %.3f, min r = %.3f\n",
            *std::max_element(PANDA_LINK_R.begin(), PANDA_LINK_R.end()),
            *std::min_element(PANDA_LINK_R.begin(), PANDA_LINK_R.end()));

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
                    bool gt = gt_capsule_collides_adaptive(
                        arms[a], arms[b], PANDA_LINK_R, PANDA_LINK_R);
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

    fprintf(stderr, "\n==================== ADAPTIVE SOUNDNESS SUMMARY ====================\n");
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
    fprintf(stderr, "====================================================================\n");

    return 0;
}
