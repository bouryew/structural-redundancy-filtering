#include "panda_fk.h"
#include <cmath>
#include <cstring>
#include <string>

namespace tpg::cascade {

// 4x4 homogeneous transform helpers (row-major)
using Mat4 = double[16];  // T[i*4+j] = row i col j
static inline double& T_at(Mat4 T, int i, int j) { return T[i*4+j]; }

static void mat_identity(Mat4 T) {
    for (int i = 0; i < 16; ++i) T[i] = 0.0;
    T[0] = T[5] = T[10] = T[15] = 1.0;
}

static void mat_mul(const Mat4 A, const Mat4 B, Mat4 out) {
    Mat4 tmp;
    for (int i = 0; i < 4; ++i) {
        for (int j = 0; j < 4; ++j) {
            double s = 0.0;
            for (int k = 0; k < 4; ++k) s += A[i*4+k] * B[k*4+j];
            tmp[i*4+j] = s;
        }
    }
    std::memcpy(out, tmp, sizeof(Mat4));
}

// Modified DH transform: Rot_x(alpha) * Trans_x(a) * Rot_z(theta) * Trans_z(d)
static void dh_transform(double a, double d, double alpha, double theta, Mat4 T) {
    double ca = std::cos(alpha), sa = std::sin(alpha);
    double ct = std::cos(theta), st = std::sin(theta);
    T[0]  = ct;      T[1]  = -st;     T[2]  = 0;    T[3]  = a;
    T[4]  = st*ca;   T[5]  = ct*ca;   T[6]  = -sa;  T[7]  = -d*sa;
    T[8]  = st*sa;   T[9]  = ct*sa;   T[10] = ca;   T[11] = d*ca;
    T[12] = 0;       T[13] = 0;       T[14] = 0;    T[15] = 1.0;
}

// Build 4x4 from rpy + xyz (matches Python _rpy_xyz_to_matrix)
static void rpy_xyz_to_matrix(const Vec3& rpy, const Vec3& xyz, Mat4 T) {
    double r = rpy[0], p = rpy[1], y = rpy[2];
    double cr = std::cos(r), sr = std::sin(r);
    double cp = std::cos(p), sp = std::sin(p);
    double cy = std::cos(y), sy = std::sin(y);
    T[0]  = cy*cp;             T[1]  = cy*sp*sr - sy*cr;   T[2]  = cy*sp*cr + sy*sr;   T[3]  = xyz[0];
    T[4]  = sy*cp;             T[5]  = sy*sp*sr + cy*cr;   T[6]  = sy*sp*cr - cy*sr;   T[7]  = xyz[1];
    T[8]  = -sp;               T[9]  = cp*sr;              T[10] = cp*cr;              T[11] = xyz[2];
    T[12] = 0;                 T[13] = 0;                  T[14] = 0;                  T[15] = 1.0;
}

void panda_link_positions(const double q[7],
                          const Vec3& base_xyz, const Vec3& base_rpy,
                          Vec3 positions_out[9])
{
    Mat4 T_base, T_current, T_next;
    rpy_xyz_to_matrix(base_rpy, base_xyz, T_base);
    // link0 origin = base
    positions_out[0] = { T_base[3], T_base[7], T_base[11] };
    std::memcpy(T_current, T_base, sizeof(Mat4));

    // 7 joint transforms
    for (int i = 0; i < 7; ++i) {
        Mat4 dh;
        dh_transform(PANDA_DH[i].a, PANDA_DH[i].d, PANDA_DH[i].alpha, q[i], dh);
        mat_mul(T_current, dh, T_next);
        std::memcpy(T_current, T_next, sizeof(Mat4));
        positions_out[i+1] = { T_current[3], T_current[7], T_current[11] };
    }

    // Flange (index 8)
    Mat4 dh_flange;
    dh_transform(PANDA_DH[7].a, PANDA_DH[7].d, PANDA_DH[7].alpha, 0.0, dh_flange);
    mat_mul(T_current, dh_flange, T_next);
    positions_out[8] = { T_next[3], T_next[7], T_next[11] };
}

// Hard-coded base placements matching Python ROBOT_BASES
BasePlacement get_base_placement(const char* env_name, int arm_idx) {
    std::string name(env_name);
    if (name == "panda_two" || name == "panda_two_rod") {
        if (arm_idx == 0) return {{ 0.4, 0.0, 0.1}, {0, 0, -M_PI}};
        if (arm_idx == 1) return {{-0.4, 0.0, 0.1}, {0, 0, 0}};
    }
    if (name == "panda_three") {
        if (arm_idx == 0) return {{-0.4, 0.0, 0.1}, {0, 0, M_PI_2}};
        if (arm_idx == 1) return {{ 0.0, 0.0, 0.1}, {0, 0, M_PI_2}};
        if (arm_idx == 2) return {{ 0.4, 0.0, 0.1}, {0, 0, M_PI_2}};
    }
    if (name == "panda_four" || name == "panda_four_bins") {
        if (arm_idx == 0) return {{ 0.4, -0.4, 0.1}, {0, 0,  2.28}};
        if (arm_idx == 1) return {{-0.4, -0.4, 0.1}, {0, 0,  0.66}};
        if (arm_idx == 2) return {{-0.4,  0.4, 0.1}, {0, 0, -0.66}};
        if (arm_idx == 3) return {{ 0.4,  0.4, 0.1}, {0, 0, -2.28}};
    }
    return {{0,0,0},{0,0,0}};  // fallback
}

}  // namespace tpg::cascade
