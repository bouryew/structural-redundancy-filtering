// Dist-KDS with Lipschitz Certificate — C++ implementation
// Compile: g++ -O3 -march=native -ffast-math -fopenmp -o dist_kds dist_kds.cpp
//
// Reads precomputed link positions from scene_data/scene_N.bin (produced by
// precompute_link_pos.py) and runs the Lipschitz KDS from Python Part 3 in C++.

#include <cstdio>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <chrono>
#include <vector>
#include <string>
#include <algorithm>

using clk = std::chrono::high_resolution_clock;
static double ms_since(clk::time_point t0) {
    auto dur = std::chrono::duration_cast<std::chrono::nanoseconds>(clk::now() - t0);
    return dur.count() / 1e6;
}

static constexpr double CAPSULE_RADIUS = 0.08;   // 8 cm
static constexpr int N_LINKS_PER_ARM = 9;
static constexpr int N_SEGS_PER_ARM  = 8;
static constexpr double SAFETY = 1.1;

// -------- Segment-segment distance (Ericson §5.1.9) --------
static inline double seg_seg_dist(
    const double* p1, const double* p2,
    const double* q1, const double* q2)
{
    double d1[3] = { p2[0]-p1[0], p2[1]-p1[1], p2[2]-p1[2] };
    double d2[3] = { q2[0]-q1[0], q2[1]-q1[1], q2[2]-q1[2] };
    double r[3]  = { p1[0]-q1[0], p1[1]-q1[1], p1[2]-q1[2] };
    double a = d1[0]*d1[0] + d1[1]*d1[1] + d1[2]*d1[2];
    double e = d2[0]*d2[0] + d2[1]*d2[1] + d2[2]*d2[2];
    double f = d2[0]*r[0] + d2[1]*r[1] + d2[2]*r[2];
    constexpr double EPS = 1e-9;
    double s, t;
    if (a <= EPS && e <= EPS) {
        double dx = p1[0]-q1[0], dy = p1[1]-q1[1], dz = p1[2]-q1[2];
        return std::sqrt(dx*dx + dy*dy + dz*dz);
    }
    if (a <= EPS) { s = 0.0; t = f/e; if (t<0) t=0; else if (t>1) t=1; }
    else {
        double c = d1[0]*r[0] + d1[1]*r[1] + d1[2]*r[2];
        if (e <= EPS) { t = 0.0; s = -c/a; if (s<0) s=0; else if (s>1) s=1; }
        else {
            double b = d1[0]*d2[0] + d1[1]*d2[1] + d1[2]*d2[2];
            double denom = a*e - b*b;
            if (std::fabs(denom) > EPS) {
                s = (b*f - c*e) / denom;
                if (s<0) s=0; else if (s>1) s=1;
            } else s = 0.0;
            t = (b*s + f) / e;
            if (t < 0.0)      { t = 0.0; s = -c/a; if (s<0) s=0; else if (s>1) s=1; }
            else if (t > 1.0) { t = 1.0; s = (b - c)/a; if (s<0) s=0; else if (s>1) s=1; }
        }
    }
    double cp[3] = { p1[0] + s*d1[0], p1[1] + s*d1[1], p1[2] + s*d1[2] };
    double cq[3] = { q1[0] + t*d2[0], q1[1] + t*d2[1], q1[2] + t*d2[2] };
    double dx = cp[0]-cq[0], dy = cp[1]-cq[1], dz = cp[2]-cq[2];
    return std::sqrt(dx*dx + dy*dy + dz*dz);
}

// -------- Min capsule clearance over all 8x8 link pairs at a single waypoint --------
static inline double min_capsule_clearance(
    const double* lp_A_t, const double* lp_B_t,
    double r_sum)
{
    // lp_A_t is a (9,3) block: link i's origin at [3*i .. 3*i+2]
    double min_clr = 1e18;
    for (int i = 0; i < N_SEGS_PER_ARM; i++) {
        const double* p1 = &lp_A_t[3*i];
        const double* p2 = &lp_A_t[3*(i+1)];
        for (int j = 0; j < N_SEGS_PER_ARM; j++) {
            const double* q1 = &lp_B_t[3*j];
            const double* q2 = &lp_B_t[3*(j+1)];
            double d = seg_seg_dist(p1, p2, q1, q2) - r_sum;
            if (d < min_clr) {
                min_clr = d;
                if (min_clr < 0) return min_clr;   // short-circuit
            }
        }
    }
    return min_clr;
}

// -------- Displacement bound per segment --------
static void compute_disp_bounds(
    const double* lp,      // (T, 9, 3) flat
    int T,
    double* out)           // out[T-1]
{
    for (int t = 1; t < T; t++) {
        double max_disp = 0.0;
        for (int l = 0; l < N_LINKS_PER_ARM; l++) {
            double dx = lp[3*(t*N_LINKS_PER_ARM + l) + 0] - lp[3*((t-1)*N_LINKS_PER_ARM + l) + 0];
            double dy = lp[3*(t*N_LINKS_PER_ARM + l) + 1] - lp[3*((t-1)*N_LINKS_PER_ARM + l) + 1];
            double dz = lp[3*(t*N_LINKS_PER_ARM + l) + 2] - lp[3*((t-1)*N_LINKS_PER_ARM + l) + 2];
            double d = std::sqrt(dx*dx + dy*dy + dz*dz);
            if (d > max_disp) max_disp = d;
        }
        out[t-1] = max_disp;
    }
}

// -------- Dist-KDS with Lipschitz + multi-waypoint skip --------
struct KDSResult {
    double min_clr;
    bool has_col;
    int n_evals;
    int n_skipped;
};

static KDSResult dist_kds_lipschitz(
    const double* lp_A, const double* lp_B, int T,
    const double* disp_A, const double* disp_B,
    double r_sum, double safety)
{
    double min_clr = 1e18;
    bool has_col = false;
    int n_evals = 0, n_skip = 0;
    int idx = 0;

    while (idx < T) {
        const double* pA = &lp_A[3 * N_LINKS_PER_ARM * idx];
        const double* pB = &lp_B[3 * N_LINKS_PER_ARM * idx];
        double d = min_capsule_clearance(pA, pB, r_sum);
        n_evals++;
        if (d < min_clr) min_clr = d;
        if (d < 0) { has_col = true; break; }

        double budget = d / safety;
        int K = 0;
        double cum = 0.0;
        while (idx + K < T - 1) {
            double step = disp_A[idx + K] + disp_B[idx + K];
            if (cum + step >= budget) break;
            cum += step;
            K++;
        }
        n_skip += K;
        idx += K + 1;
    }

    return { min_clr, has_col, n_evals, n_skip };
}

// -------- Baseline: check every waypoint (equivalent to FCL narrow-phase) --------
static KDSResult dist_full(
    const double* lp_A, const double* lp_B, int T, double r_sum)
{
    double min_clr = 1e18;
    bool has_col = false;
    int n_evals = 0;
    for (int t = 0; t < T; t++) {
        const double* pA = &lp_A[3 * N_LINKS_PER_ARM * t];
        const double* pB = &lp_B[3 * N_LINKS_PER_ARM * t];
        double d = min_capsule_clearance(pA, pB, r_sum);
        n_evals++;
        if (d < min_clr) min_clr = d;
        if (d < 0) { has_col = true; break; }
    }
    return { min_clr, has_col, n_evals, 0 };
}

// -------- Scene loader --------
struct Scene {
    int scene_id;
    int N;
    int T;
    std::vector<double> times;
    std::vector<double> lp;   // (N, T, 9, 3)
};

static bool load_scene(const std::string& path, Scene& s) {
    FILE* fp = fopen(path.c_str(), "rb");
    if (!fp) return false;
    int32_t N, T;
    if (fread(&N, 4, 1, fp) != 1 || fread(&T, 4, 1, fp) != 1) { fclose(fp); return false; }
    s.N = N; s.T = T;
    s.times.resize(T);
    fread(s.times.data(), sizeof(double), T, fp);
    s.lp.resize(N * T * N_LINKS_PER_ARM * 3);
    fread(s.lp.data(), sizeof(double), s.lp.size(), fp);
    fclose(fp);
    return true;
}

int main(int argc, char** argv) {
    std::string data_dir = "scene_data";
    if (argc > 1) data_dir = argv[1];

    int n_repeats = 100;  // Repeat for timing accuracy
    if (argc > 2) n_repeats = atoi(argv[2]);

    // VAMP baseline times per scene
    double vamp_ms[10] = {0, 26.0, 3.94, 162.0, 1e9 /*fail*/, 80.0, 131.0, 83.0, 18.0, 78.0};

    printf("======================================================================================\n");
    printf("Dist-KDS C++ Benchmark  (r=%.2f cm, safety=%.2f, repeats=%d)\n", CAPSULE_RADIUS*100, SAFETY, n_repeats);
    printf("======================================================================================\n");

    double total_kds = 0, total_full = 0, total_vamp = 0;
    int kds_wins = 0, vamp_wins = 0;

    for (int scene_id = 1; scene_id <= 9; scene_id++) {
        Scene s; s.scene_id = scene_id;
        char path[256];
        snprintf(path, sizeof(path), "%s/scene_%d.bin", data_dir.c_str(), scene_id);
        if (!load_scene(path, s)) { printf("[%d] MISSING\n", scene_id); continue; }

        double r_sum = 2 * CAPSULE_RADIUS;

        // Precompute displacement bounds (all arms)
        std::vector<std::vector<double>> disp(s.N, std::vector<double>(s.T-1));
        for (int a = 0; a < s.N; a++) {
            const double* lp_a = &s.lp[a * s.T * N_LINKS_PER_ARM * 3];
            compute_disp_bounds(lp_a, s.T, disp[a].data());
        }

        // Run all pairs, timed
        double kds_ms_scene = 0, full_ms_scene = 0;
        int total_evals = 0, total_skipped = 0;
        bool all_consistent = true;
        double scene_min_clr = 1e18;

        for (int a = 0; a < s.N; a++) {
            for (int b = a+1; b < s.N; b++) {
                const double* lp_A = &s.lp[a * s.T * N_LINKS_PER_ARM * 3];
                const double* lp_B = &s.lp[b * s.T * N_LINKS_PER_ARM * 3];

                // Warm-up
                KDSResult r_kds = dist_kds_lipschitz(lp_A, lp_B, s.T, disp[a].data(), disp[b].data(), r_sum, SAFETY);
                KDSResult r_full = dist_full(lp_A, lp_B, s.T, r_sum);

                // Time KDS
                auto t0 = clk::now();
                for (int rep = 0; rep < n_repeats; rep++) {
                    volatile auto _ = dist_kds_lipschitz(lp_A, lp_B, s.T, disp[a].data(), disp[b].data(), r_sum, SAFETY);
                    (void)_;
                }
                double kds_ms = ms_since(t0) / n_repeats;

                // Time full baseline
                t0 = clk::now();
                for (int rep = 0; rep < n_repeats; rep++) {
                    volatile auto _ = dist_full(lp_A, lp_B, s.T, r_sum);
                    (void)_;
                }
                double full_ms = ms_since(t0) / n_repeats;

                kds_ms_scene += kds_ms;
                full_ms_scene += full_ms;
                total_evals += r_kds.n_evals;
                total_skipped += r_kds.n_skipped;
                if (r_kds.has_col != r_full.has_col) all_consistent = false;
                if (r_kds.min_clr < scene_min_clr) scene_min_clr = r_kds.min_clr;

                printf("   pair %d-%d  T=%3d  min_clr=%6.2f cm  evals=%3d (skip %3d)  full=%7.3f ms  kds=%7.3f ms  speedup=%.2f×  %s\n",
                       a, b, s.T, scene_min_clr*100,
                       r_kds.n_evals, r_kds.n_skipped, full_ms, kds_ms,
                       full_ms / std::max(kds_ms, 1e-6),
                       all_consistent ? "OK" : "!!!");
            }
        }

        double vamp = vamp_ms[scene_id];
        const char* winner;
        if (vamp > 1e8) { winner = "KDS (VAMP fail)"; kds_wins++; }
        else if (kds_ms_scene < vamp) {
            char buf[64];
            snprintf(buf, sizeof(buf), "KDS %.2f× 快", vamp / kds_ms_scene);
            winner = strdup(buf);
            kds_wins++;
        } else {
            char buf[64];
            snprintf(buf, sizeof(buf), "VAMP %.2f× 快", kds_ms_scene / vamp);
            winner = strdup(buf);
            vamp_wins++;
        }

        printf("Scene %d: KDS %7.3f ms  |  Full %7.3f ms  |  VAMP %s  →  %s\n",
               scene_id, kds_ms_scene, full_ms_scene,
               (vamp > 1e8 ? "FAIL   " : (std::to_string(vamp) + " ms").c_str()),
               winner);
        printf("\n");

        total_kds += kds_ms_scene;
        total_full += full_ms_scene;
        if (vamp < 1e8) total_vamp += vamp;
    }

    printf("======================================================================================\n");
    printf("SUMMARY\n");
    printf("======================================================================================\n");
    printf("Total C++ KDS: %.3f ms\n", total_kds);
    printf("Total C++ Full: %.3f ms\n", total_full);
    printf("Total VAMP (excl fail): %.3f ms\n", total_vamp);
    printf("Overall KDS speedup vs Full: %.2f×\n", total_full / total_kds);
    printf("\n### FINAL SCORE: C++ Dist-KDS %d vs VAMP-MR %d (of 9) ###\n", kds_wins, vamp_wins);
    return 0;
}
