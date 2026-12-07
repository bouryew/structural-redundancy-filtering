"""
Yaskawa Motoman GP4 Forward Kinematics (6-DOF) — for E8 cross-robot validation.

Joint chain (from URDF, all rpy=(0,0,0)):
  base_link → (0, 0, 0.13031) [fixed] → base_link_1
  base_link_1 → (0, 0, 0.330), axis (0,0,1)  → link_1  [J1]
  link_1     → (0, 0, 0),      axis (0,1,0)  → link_2  [J2]
  link_2     → (0, 0, 0.260),  axis (0,-1,0) → link_3  [J3]
  link_3     → (0.290, 0, 0.015), axis (-1,0,0) → link_4  [J4]
  link_4     → (0, 0, 0),      axis (0,-1,0) → link_5  [J5]
  link_5     → (0, 0, 0),      axis (-1,0,0) → link_6  [J6]
  link_6     → (0.072, 0, 0) [flange, fixed]

Base placements (from URDF gazebo_dual_gp4.urdf):
  base itself at (0, 0, 0.9246), rpy(0,0,0)
  left arm base_link at (0, 0, 0.13031) offset
  right arm base at (0.881, -0.013, 0.9246), rpy(0,0,3.136)
    → world offset ~= (0.881 - 0*cos(3.136), etc.)
"""

import numpy as np
from panda_fk import _rpy_xyz_to_matrix  # reuse rpy helper


def _rot_axis_angle(axis, angle):
    """Build 4x4 rotation matrix about arbitrary axis by angle."""
    a = np.asarray(axis, dtype=float)
    a = a / np.linalg.norm(a)
    c, s = np.cos(angle), np.sin(angle)
    C = 1 - c
    x, y, z = a
    R = np.array([
        [c + x*x*C,    x*y*C - z*s,  x*z*C + y*s, 0],
        [y*x*C + z*s,  c + y*y*C,    y*z*C - x*s, 0],
        [z*x*C - y*s,  z*y*C + x*s,  c + z*z*C,   0],
        [0, 0, 0, 1],
    ])
    return R


def _translate(x, y, z):
    T = np.eye(4)
    T[0, 3] = x; T[1, 3] = y; T[2, 3] = z
    return T


# Chain definition: (xyz offset, axis) for each joint
GP4_CHAIN = [
    ((0, 0, 0.13031), None),  # base_link fixed offset (base_link-base joint)
    ((0, 0, 0.330), (0, 0, 1)),   # J1
    ((0, 0, 0),     (0, 1, 0)),   # J2
    ((0, 0, 0.260), (0, -1, 0)),  # J3
    ((0.290, 0, 0.015), (-1, 0, 0)),  # J4
    ((0, 0, 0),     (0, -1, 0)),  # J5
    ((0, 0, 0),     (-1, 0, 0)),  # J6
    ((0.072, 0, 0), None),  # flange fixed
]


def gp4_link_positions(q, base_xyz=(0, 0, 0), base_rpy=(0, 0, 0)):
    """
    Forward kinematics for Yaskawa GP4 6-DOF.

    Input:
        q: 6-vector of joint angles
        base_xyz, base_rpy: robot base placement (from URDF)

    Output:
        (8, 3) array: link0 origin + link1..6 origins + flange (8 positions)
        Same shape as Panda for consistent AABB code reuse
    """
    assert len(q) >= 6, f"GP4 needs 6 joints, got {len(q)}"

    T = _rpy_xyz_to_matrix(base_rpy, base_xyz)
    positions = [T[:3, 3].copy()]  # link0 = base

    joint_idx = 0
    for xyz, axis in GP4_CHAIN:
        T = T @ _translate(*xyz)
        if axis is not None:
            T = T @ _rot_axis_angle(axis, q[joint_idx])
            joint_idx += 1
        positions.append(T[:3, 3].copy())

    return np.array(positions)  # (9, 3)  — 1 base + 6 joint origins + 1 flange + 1 base_link


# Base placements for dual_gp4 environment (from URDF)
GP4_BASES = {
    "dual_gp4": [
        {"xyz": (0.0, 0.0, 0.9246), "rpy": (0, 0, 0)},              # left arm
        {"xyz": (0.881, -0.013, 0.9246), "rpy": (0, 0, 3.13585)},   # right arm
    ],
}


if __name__ == "__main__":
    print("GP4 FK smoke test (zero config, left arm):")
    q = np.zeros(6)
    base = GP4_BASES["dual_gp4"][0]
    pts = gp4_link_positions(q, base["xyz"], base["rpy"])
    for i, p in enumerate(pts):
        print(f"  link{i}: x={p[0]:+.3f}  y={p[1]:+.3f}  z={p[2]:+.3f}")
    print(f"\nExpected: reach ~ 0.6-0.7m along z when q=0")
