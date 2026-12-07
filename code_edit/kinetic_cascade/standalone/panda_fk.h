// Panda 7-DOF Forward Kinematics (mirrors Python experiments/kds_prototype/src/panda_fk.py)
#pragma once
#include "aabb.h"

namespace tpg::cascade {

// Panda modified-DH parameters (a, d, alpha) for joints 1..7 + flange
// Matches Python PANDA_DH exactly
struct DHParam { double a, d, alpha; };
constexpr DHParam PANDA_DH[8] = {
    {0,        0.333,   0},           // J1
    {0,        0,      -M_PI_2},       // J2
    {0,        0.316,   M_PI_2},       // J3
    {0.0825,   0,       M_PI_2},       // J4
    {-0.0825,  0.384,  -M_PI_2},       // J5
    {0,        0,       M_PI_2},       // J6
    {0.088,    0,       M_PI_2},       // J7
    {0,        0.107,   0},            // flange (fixed)
};

// Compute (9, 3) link positions: link0 (base) + link1..7 + flange
// Input q is 7-vector of joint angles
// base_xyz + base_rpy = robot base placement in world
void panda_link_positions(const double q[7],
                          const Vec3& base_xyz, const Vec3& base_rpy,
                          Vec3 positions_out[9]);

// Convenience: given N-arm environment name + arm index, return base placement
struct BasePlacement { Vec3 xyz; Vec3 rpy; };
BasePlacement get_base_placement(const char* env_name, int arm_idx);

}  // namespace tpg::cascade
