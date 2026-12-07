#!/usr/bin/env python3
"""
Precompute link positions for 9-scene fair benchmark.

Reads mr-shortcut CBS CSV format:
   time_from_start, panda0_joint1, panda0_joint2, ..., panda1_joint1, ..., etc.
   (or GP4 6-DOF format for dual_gp4)

Writes binary file:
   [N: int32] [T: int32] [times: T*float64] [lps: N*T*9*3*float64]

Self-contained (uses only numpy). No ROS/MoveIt/APEX-MR deps.
"""
import os, sys, struct
import numpy as np

# ============ Panda FK (modified DH, 7-DOF) ============
PANDA_DH = [
    (0,        0.333,    0),
    (0,        0,       -np.pi/2),
    (0,        0.316,    np.pi/2),
    (0.0825,   0,        np.pi/2),
    (-0.0825,  0.384,   -np.pi/2),
    (0,        0,        np.pi/2),
    (0.088,    0,        np.pi/2),
    (0,        0.107,    0),  # flange
]

def _dh_transform(a, d, alpha, theta):
    ca, sa = np.cos(alpha), np.sin(alpha)
    ct, st = np.cos(theta), np.sin(theta)
    return np.array([
        [ct,     -st,     0,    a],
        [st*ca,  ct*ca,  -sa,  -d*sa],
        [st*sa,  ct*sa,   ca,   d*ca],
        [0,      0,       0,    1.0],
    ])

def _rpy_xyz_to_matrix(rpy, xyz):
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

def panda_link_positions(q, base_xyz=(0,0,0), base_rpy=(0,0,0)):
    T = _rpy_xyz_to_matrix(base_rpy, base_xyz)
    positions = [T[:3, 3].copy()]
    for i in range(7):
        a, d, alpha = PANDA_DH[i]
        T = T @ _dh_transform(a, d, alpha, q[i])
        positions.append(T[:3, 3].copy())
    a, d, alpha = PANDA_DH[7]
    T = T @ _dh_transform(a, d, alpha, 0)
    positions.append(T[:3, 3].copy())
    return np.array(positions)  # (9, 3)

# ============ GP4 FK (6-DOF) ============
def _rot_axis_angle(axis, angle):
    a = np.asarray(axis, dtype=float); a = a / np.linalg.norm(a)
    c, s = np.cos(angle), np.sin(angle); C = 1 - c
    x, y, z = a
    R = np.array([
        [c+x*x*C,   x*y*C-z*s, x*z*C+y*s, 0],
        [y*x*C+z*s, c+y*y*C,   y*z*C-x*s, 0],
        [z*x*C-y*s, z*y*C+x*s, c+z*z*C,   0],
        [0, 0, 0, 1],
    ])
    return R

def _translate(x, y, z):
    T = np.eye(4); T[0,3]=x; T[1,3]=y; T[2,3]=z; return T

GP4_CHAIN = [
    ((0, 0, 0.13031), None),
    ((0, 0, 0.330), (0, 0, 1)),
    ((0, 0, 0), (0, 1, 0)),
    ((0, 0, 0.260), (0, -1, 0)),
    ((0.290, 0, 0.015), (-1, 0, 0)),
    ((0, 0, 0), (0, -1, 0)),
    ((0, 0, 0), (-1, 0, 0)),
    ((0.072, 0, 0), None),
]

def gp4_link_positions(q, base_xyz=(0,0,0), base_rpy=(0,0,0)):
    T = _rpy_xyz_to_matrix(base_rpy, base_xyz)
    positions = [T[:3, 3].copy()]
    ji = 0
    for xyz, axis in GP4_CHAIN:
        T = T @ _translate(*xyz)
        if axis is not None:
            T = T @ _rot_axis_angle(axis, q[ji]); ji += 1
        positions.append(T[:3, 3].copy())
    return np.array(positions)  # (9, 3)

# ============ Robot base placements ============
PANDA_BASES = {
    "panda_two":       [{"xyz":( 0.4, 0.0, 0.1), "rpy":(0,0,-np.pi)},
                        {"xyz":(-0.4, 0.0, 0.1), "rpy":(0,0,0)}],
    "panda_three":     [{"xyz":(-0.4, 0.0, 0.1), "rpy":(0,0, np.pi/2)},
                        {"xyz":( 0.0, 0.0, 0.1), "rpy":(0,0, np.pi/2)},
                        {"xyz":( 0.4, 0.0, 0.1), "rpy":(0,0, np.pi/2)}],
    "panda_four":      [{"xyz":( 0.4,-0.4, 0.1), "rpy":(0,0, 2.28)},
                        {"xyz":(-0.4,-0.4, 0.1), "rpy":(0,0, 0.66)},
                        {"xyz":(-0.4, 0.4, 0.1), "rpy":(0,0,-0.66)},
                        {"xyz":( 0.4, 0.4, 0.1), "rpy":(0,0,-2.28)}],
    "panda_four_bins": [{"xyz":( 0.4,-0.4, 0.1), "rpy":(0,0, 2.28)},
                        {"xyz":(-0.4,-0.4, 0.1), "rpy":(0,0, 0.66)},
                        {"xyz":(-0.4, 0.4, 0.1), "rpy":(0,0,-0.66)},
                        {"xyz":( 0.4, 0.4, 0.1), "rpy":(0,0,-2.28)}],
}
GP4_BASES = {
    "dual_gp4": [{"xyz":(0.0, 0.0, 0.9246),   "rpy":(0,0,0)},
                 {"xyz":(0.881,-0.013, 0.9246), "rpy":(0,0, 3.13585)}],
}

# ============ CBS CSV loader ============
def load_cbs_csv(path, N, dof):
    """
    Read mr-shortcut CBS csv (time_from_start, panda0_joint1..., panda1_joint1..., ...)
    Returns times (T,), q (N, T, dof)
    """
    import csv
    with open(path) as f:
        reader = csv.reader(f)
        rows = list(reader)
    data = [r for r in rows if r and r[0] and not r[0].startswith('time')]
    T = len(data)
    times = np.array([float(r[0]) for r in data])
    q = np.zeros((N, T, dof))
    for t, r in enumerate(data):
        for a in range(N):
            for j in range(dof):
                q[a, t, j] = float(r[1 + a*dof + j])
    return times, q

# ============ Main: run for 9 scenes ============
CBS_ROOT = "/root/catkin_ws/src/mr-shortcut/mr-shortcut/outputs/cbs"
OUT_DIR = "/tmp/kds_bench/scene_data"

# 9 scenes (matching fair_benchmark_vamp_mr script)
SCENES = [
    (1, "panda_two",       "coop_down_coop_up",         2, 7),
    (2, "dual_gp4",        "left_forward_left_push",    2, 6),
    (3, "panda_three",     "ready_pose_wall1_pose",     3, 7),
    (4, "panda_three",     "wall1_pose_shelf_0",        3, 7),
    (5, "panda_four_bins", "up_four_bins_1",            4, 7),
    (6, "panda_four_bins", "four_bins_1_four_bins_2",   4, 7),
    (7, "panda_four_bins", "four_bins_2_three_bins_1",  4, 7),
    (8, "panda_four",      "ready_down",                4, 7),
    (9, "panda_four",      "down_front",                4, 7),
]

os.makedirs(OUT_DIR, exist_ok=True)
for sid, env, task, N, dof in SCENES:
    csv_path = os.path.join(CBS_ROOT, env, f"{task}.csv")
    if not os.path.exists(csv_path):
        print(f"SKIP scene {sid}: missing {csv_path}")
        continue
    try:
        times, q = load_cbs_csv(csv_path, N, dof)
    except Exception as e:
        print(f"FAIL scene {sid}: {e}")
        continue

    T = len(times)
    lps = np.zeros((N, T, 9, 3))
    for a in range(N):
        if env == "dual_gp4":
            base = GP4_BASES[env][a]
            for t in range(T):
                lps[a, t] = gp4_link_positions(q[a, t], base["xyz"], base["rpy"])
        else:
            base = PANDA_BASES[env][a]
            for t in range(T):
                lps[a, t] = panda_link_positions(q[a, t], base["xyz"], base["rpy"])

    out = os.path.join(OUT_DIR, f"scene_{sid}.bin")
    with open(out, "wb") as f:
        f.write(struct.pack("ii", N, T))
        f.write(times.astype(np.float64).tobytes())
        f.write(lps.astype(np.float64).tobytes())
    print(f"Scene {sid} {env}/{task}: N={N} T={T} → {out} ({os.path.getsize(out)} bytes)")

print(f"\nDone: {OUT_DIR}")
