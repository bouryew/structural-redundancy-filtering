"""
Panda Forward Kinematics (simplified, modified DH parameters)
Returns 8 link origin positions (link0..link7 + flange) for given joint angles.

Used for AABB computation:
    - AABB_whole_robot = bounding box of all 8 link positions
    - AABB_per_link    = box around each link separately (TODO: use mesh extent)

Author: KDS prototype for 7/10 meeting
"""

import numpy as np

# Panda modified-DH parameters (Franka official, link0->flange)
# Each row: (a, d, alpha)  with theta = joint angle
# Joints are revolute (q_i added to theta=0 base)
PANDA_DH = [
    (0,        0.333,    0),         # joint1: link0 -> link1
    (0,        0,       -np.pi/2),    # joint2: link1 -> link2
    (0,        0.316,    np.pi/2),    # joint3: link2 -> link3
    (0.0825,   0,        np.pi/2),    # joint4: link3 -> link4
    (-0.0825,  0.384,   -np.pi/2),    # joint5: link4 -> link5
    (0,        0,        np.pi/2),    # joint6: link5 -> link6
    (0.088,    0,        np.pi/2),    # joint7: link6 -> link7
    (0,        0.107,    0),         # flange offset (fixed)
]


def _dh_transform(a, d, alpha, theta):
    """Modified DH: T = Rot_x(alpha) * Trans_x(a) * Rot_z(theta) * Trans_z(d)
    Standard convention used by Franka."""
    ca, sa = np.cos(alpha), np.sin(alpha)
    ct, st = np.cos(theta), np.sin(theta)
    return np.array([
        [ct,     -st,     0,    a],
        [st*ca,  ct*ca,  -sa,  -d*sa],
        [st*sa,  ct*sa,   ca,   d*ca],
        [0,      0,       0,    1.0],
    ])


def panda_link_positions(q, base_xyz=(0, 0, 0), base_rpy=(0, 0, 0)):
    """
    Forward kinematics for Panda 7DOF.
    Input:
        q: 7-vector of joint angles
        base_xyz, base_rpy: base placement in world
    Output:
        (8, 3) array: positions of [link0, link1, ..., link7] + flange tip in world
    """
    assert len(q) == 7
    # Build base transform
    T_base = _rpy_xyz_to_matrix(base_rpy, base_xyz)

    positions = [T_base[:3, 3].copy()]  # link0 origin = base
    T = T_base.copy()
    for i in range(7):
        a, d, alpha = PANDA_DH[i]
        T = T @ _dh_transform(a, d, alpha, q[i])
        positions.append(T[:3, 3].copy())
    # flange (no joint, just offset)
    a, d, alpha = PANDA_DH[7]
    T = T @ _dh_transform(a, d, alpha, 0)
    positions.append(T[:3, 3].copy())
    return np.array(positions)  # (9, 3)


def _rpy_xyz_to_matrix(rpy, xyz):
    """Build 4x4 from rpy and xyz."""
    r, p, y = rpy
    cr, sr = np.cos(r), np.sin(r)
    cp, sp = np.cos(p), np.sin(p)
    cy, sy = np.cos(y), np.sin(y)
    R = np.array([
        [cy*cp,  cy*sp*sr - sy*cr,  cy*sp*cr + sy*sr],
        [sy*cp,  sy*sp*sr + cy*cr,  sy*sp*cr - cy*sr],
        [-sp,    cp*sr,             cp*cr],
    ])
    T = np.eye(4)
    T[:3, :3] = R
    T[:3, 3] = xyz
    return T


# Robot base placements (from URDF) — defined per-environment
ROBOT_BASES = {
    "panda_two": [
        {"xyz": (0.4, 0.0, 0.1), "rpy": (0, 0, -np.pi)},   # panda0
        {"xyz": (-0.4, 0.0, 0.1), "rpy": (0, 0, 0)},        # panda1
    ],
    "panda_three": [
        {"xyz": (-0.4, 0.0, 0.1), "rpy": (0, 0, np.pi/2)},  # panda0
        {"xyz": (0.0, 0.0, 0.1),  "rpy": (0, 0, np.pi/2)},  # panda1
        {"xyz": (0.4, 0.0, 0.1),  "rpy": (0, 0, np.pi/2)},  # panda2
    ],
    "panda_four": [
        {"xyz": (0.4, -0.4, 0.1), "rpy": (0, 0, 2.28)},
        {"xyz": (-0.4, -0.4, 0.1), "rpy": (0, 0, 0.66)},
        {"xyz": (-0.4, 0.4, 0.1), "rpy": (0, 0, -0.66)},
        {"xyz": (0.4, 0.4, 0.1), "rpy": (0, 0, -2.28)},
    ],
    # aliases (same base placement, different scene)
    "panda_four_bins": [  # 4 arms in ring (bin picking scene)
        {"xyz": (0.4, -0.4, 0.1), "rpy": (0, 0, 2.28)},
        {"xyz": (-0.4, -0.4, 0.1), "rpy": (0, 0, 0.66)},
        {"xyz": (-0.4, 0.4, 0.1), "rpy": (0, 0, -0.66)},
        {"xyz": (0.4, 0.4, 0.1), "rpy": (0, 0, -2.28)},
    ],
    "panda_two_rod": [  # 2 arms facing each other + tool
        {"xyz": (0.4, 0.0, 0.1), "rpy": (0, 0, -np.pi)},
        {"xyz": (-0.4, 0.0, 0.1), "rpy": (0, 0, 0)},
    ],
}


if __name__ == "__main__":
    # Smoke test: zero config, panda_three arm 0
    q = np.zeros(7)
    base = ROBOT_BASES["panda_three"][0]
    pts = panda_link_positions(q, base["xyz"], base["rpy"])
    print(f"Panda link positions at q=0 (panda_three arm 0, base=({base['xyz']})):")
    for i, p in enumerate(pts):
        print(f"  link{i}: x={p[0]:+.3f}  y={p[1]:+.3f}  z={p[2]:+.3f}")
    print(f"\nReach span: x_range={pts[:,0].max()-pts[:,0].min():.3f}, "
          f"y_range={pts[:,1].max()-pts[:,1].min():.3f}, "
          f"z_range={pts[:,2].max()-pts[:,2].min():.3f}")
