#!/usr/bin/env python3
"""
Precompute link positions from VAMP's dumped solution.csv
(100% fair — same trajectory VAMP TPG init ran on).

Input:  /tmp/fair_bench_v2/{env}/{task}/solution.csv (VAMP output)
Output: /tmp/kds_bench_vamp/scene_data/scene_{sid}.bin

VAMP solution.csv format: time,q0_0..q0_6,q1_0..q1_6,... (7-DOF per arm)
For dual_gp4 the format is time,q0_0..q0_5,q1_0..q1_5 (6-DOF)
"""
import os, sys, struct, csv
import numpy as np

# ============ Panda + GP4 FK (self-contained, from earlier precompute_lp.py) ============
PANDA_DH = [
    (0,        0.333,    0),
    (0,        0,       -np.pi/2),
    (0,        0.316,    np.pi/2),
    (0.0825,   0,        np.pi/2),
    (-0.0825,  0.384,   -np.pi/2),
    (0,        0,        np.pi/2),
    (0.088,    0,        np.pi/2),
    (0,        0.107,    0),
]

def _dh(a, d, alpha, theta):
    ca, sa = np.cos(alpha), np.sin(alpha)
    ct, st = np.cos(theta), np.sin(theta)
    return np.array([[ct,-st,0,a],[st*ca,ct*ca,-sa,-d*sa],[st*sa,ct*sa,ca,d*ca],[0,0,0,1.0]])

def _rpyxyz(rpy, xyz):
    r,p,y=rpy; cr,sr=np.cos(r),np.sin(r); cp,sp=np.cos(p),np.sin(p); cy,sy=np.cos(y),np.sin(y)
    R=np.array([[cy*cp,cy*sp*sr-sy*cr,cy*sp*cr+sy*sr],
                [sy*cp,sy*sp*sr+cy*cr,sy*sp*cr-cy*sr],
                [-sp,cp*sr,cp*cr]])
    T=np.eye(4); T[:3,:3]=R; T[:3,3]=xyz
    return T

def panda_lp(q, base_xyz, base_rpy):
    T = _rpyxyz(base_rpy, base_xyz)
    pos = [T[:3,3].copy()]
    for i in range(7):
        a,d,alpha = PANDA_DH[i]
        T = T @ _dh(a,d,alpha,q[i])
        pos.append(T[:3,3].copy())
    a,d,alpha = PANDA_DH[7]
    T = T @ _dh(a,d,alpha,0)
    pos.append(T[:3,3].copy())
    return np.array(pos)

def _rot_ax(axis, angle):
    a=np.asarray(axis,dtype=float); a=a/np.linalg.norm(a)
    c,s=np.cos(angle),np.sin(angle); C=1-c; x,y,z=a
    R=np.array([[c+x*x*C,x*y*C-z*s,x*z*C+y*s,0],
                [y*x*C+z*s,c+y*y*C,y*z*C-x*s,0],
                [z*x*C-y*s,z*y*C+x*s,c+z*z*C,0],
                [0,0,0,1]])
    return R

def _tr(x,y,z):
    T=np.eye(4); T[0,3]=x; T[1,3]=y; T[2,3]=z; return T

GP4_CHAIN = [
    ((0,0,0.13031), None),
    ((0,0,0.330), (0,0,1)),
    ((0,0,0), (0,1,0)),
    ((0,0,0.260), (0,-1,0)),
    ((0.290,0,0.015), (-1,0,0)),
    ((0,0,0), (0,-1,0)),
    ((0,0,0), (-1,0,0)),
    ((0.072,0,0), None),
]

def gp4_lp(q, base_xyz, base_rpy):
    T = _rpyxyz(base_rpy, base_xyz)
    pos = [T[:3,3].copy()]
    ji = 0
    for xyz, axis in GP4_CHAIN:
        T = T @ _tr(*xyz)
        if axis is not None:
            T = T @ _rot_ax(axis, q[ji]); ji += 1
        pos.append(T[:3,3].copy())
    return np.array(pos)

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

# ============ Load VAMP solution.csv (same format as CBS) ============
def load_vamp_solution(path, N, dof):
    """Read VAMP dump: time, q0_0..q0_{dof-1}, q1_0..q1_{dof-1}, ..."""
    with open(path) as f:
        rows = [r for r in csv.reader(f) if r and r[0] and not r[0].startswith('time')]
    T = len(rows)
    times = np.array([float(r[0]) for r in rows])
    q = np.zeros((N, T, dof))
    for t, r in enumerate(rows):
        for a in range(N):
            for j in range(dof):
                q[a, t, j] = float(r[1 + a*dof + j])
    return times, q

VAMP_OUT_ROOT = "/tmp/fair_bench_v2"
OUT_DIR = "/tmp/kds_bench_vamp/scene_data"

# 9 scenes matching fair_benchmark_v2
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
    csv_path = os.path.join(VAMP_OUT_ROOT, env, task, "solution.csv")
    if not os.path.exists(csv_path):
        print(f"SKIP scene {sid}: {csv_path} not found (VAMP may have failed)")
        continue
    try:
        times, q = load_vamp_solution(csv_path, N, dof)
    except Exception as e:
        print(f"FAIL scene {sid}: {e}")
        continue

    T = len(times)
    lps = np.zeros((N, T, 9, 3))
    for a in range(N):
        if env == "dual_gp4":
            base = GP4_BASES[env][a]
            for t in range(T):
                lps[a, t] = gp4_lp(q[a, t], base["xyz"], base["rpy"])
        else:
            base = PANDA_BASES[env][a]
            for t in range(T):
                lps[a, t] = panda_lp(q[a, t], base["xyz"], base["rpy"])

    out = os.path.join(OUT_DIR, f"scene_{sid}.bin")
    with open(out, "wb") as f:
        f.write(struct.pack("ii", N, T))
        f.write(times.astype(np.float64).tobytes())
        f.write(lps.astype(np.float64).tobytes())
    print(f"Scene {sid} {env}/{task}: N={N} T={T} → {out}")

print(f"\nDone: {OUT_DIR}")
