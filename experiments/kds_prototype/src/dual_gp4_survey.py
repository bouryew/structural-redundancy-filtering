"""
E8: dual_gp4 (Yaskawa GP4 6-DOF) cross-robot Cascade validation.

Question: does Cascade still work on non-Panda robots?
  - Different DOF (6 vs 7)
  - Different kinematics chain
  - Different link geometry

Run same E7 v3 sound Cascade (Tier 1 + 2 + 3 with 8cm inflation)
on dual_gp4 environment, compare Case A/B/C distribution against Panda results.
"""

import os, glob
import numpy as np
import pandas as pd
from aabb import AABB, load_trajectory
from event_kds import kinetic_walk, per_link_kinetic_walk
from soundness_check import ground_truth_pair_collides, segment_segment_distance
from gp4_fk import gp4_link_positions, GP4_BASES

BASE_DIR = "/sessions/ecstatic-trusting-meitner/mnt/mr-shortcut/mr-shortcut/outputs/tpgs"
R = 0.08  # capsule radius


def gp4_link_positions_traj(traj_q, arm_idx):
    """Compute (T, 9, 3) link positions for GP4 dual arm."""
    base = GP4_BASES["dual_gp4"][arm_idx]
    T = len(traj_q)
    out = np.zeros((T, 9, 3))
    for t in range(T):
        # traj CSV has q0_0..q0_6 (7 cols); GP4 only uses first 6
        out[t] = gp4_link_positions(traj_q[t][:6], base["xyz"], base["rpy"])
    return out


def gp4_capsule_gt_collides(lp_A, lp_B, r=R):
    """Same as Panda: capsule between link i, i+1 for i in range(6) [6 capsules]."""
    T = min(len(lp_A), len(lp_B))
    n_caps = 6  # 7 link origins → 6 capsules for GP4
    for t in range(T):
        for i in range(n_caps):
            p1 = lp_A[t, i]; p2 = lp_A[t, i+1]
            for j in range(n_caps):
                q1 = lp_B[t, j]; q2 = lp_B[t, j+1]
                d = segment_segment_distance(p1, p2, q1, q2)
                if d < 2 * r:
                    return True
    return False


def inflated_static_aabb(lp, r):
    flat = lp.reshape(-1, 3)
    b = AABB(xmin=flat[:,0].min()-r, xmax=flat[:,0].max()+r,
             ymin=flat[:,1].min()-r, ymax=flat[:,1].max()+r,
             zmin=flat[:,2].min()-r, zmax=flat[:,2].max()+r)
    return b


def inflated_per_waypoint_aabb(lp, r):
    T = len(lp)
    out = []
    for t in range(T):
        pts = lp[t]
        b = AABB(xmin=pts[:,0].min()-r, xmax=pts[:,0].max()+r,
                 ymin=pts[:,1].min()-r, ymax=pts[:,1].max()+r,
                 zmin=pts[:,2].min()-r, zmax=pts[:,2].max()+r)
        out.append(b)
    return out


def per_link_aabb_traj(lp, r):
    T, L, _ = lp.shape
    out = []
    for t in range(T):
        row = []
        for l in range(L):
            p = lp[t, l]
            box = AABB(xmin=p[0]-r, xmax=p[0]+r,
                       ymin=p[1]-r, ymax=p[1]+r,
                       zmin=p[2]-r, zmax=p[2]+r)
            row.append(box)
        out.append(row)
    return out


def full_cascade_prunes(s_A, s_B, wp_A, wp_B, pl_A, pl_B, times, n_links=9):
    if not s_A.overlaps(s_B, margin=0.0):
        return True, "tier1"
    r = kinetic_walk(wp_A, times, wp_B, times, margin=0.0)
    if r["n_events"] == 0:
        return True, "tier2"
    r3 = per_link_kinetic_walk(pl_A, times, pl_B, times, margin=0.0, n_links=n_links)
    if r3["n_any_overlap_events"] == 0:
        return True, "tier3"
    return False, "narrow"


if __name__ == "__main__":
    print(f"E8 — Cross-robot Cascade validation on dual_gp4 (Yaskawa 6-DOF)")
    print(f"Capsule radius: {R*100:.0f}cm")
    print("=" * 78)

    dual_gp4_dir = os.path.join(BASE_DIR, "t=15.0_RRTConnect_dual_gp4")
    csvs = sorted(glob.glob(os.path.join(dual_gp4_dir, "*.smoothed.csv")))
    print(f"Found {len(csvs)} tasks in dual_gp4\n")

    rows = []
    for csv in csvs:
        task = os.path.basename(csv).replace(".smoothed.csv", "")
        try:
            traj, T = load_trajectory(csv, num_arms=2)
        except Exception as e:
            print(f"  Skip {task}: {e}")
            continue
        if T < 5:
            continue

        lp = {a: gp4_link_positions_traj(traj[a], a) for a in range(2)}
        s_boxes = {a: inflated_static_aabb(lp[a], R) for a in range(2)}
        wp_boxes = {a: inflated_per_waypoint_aabb(lp[a], R) for a in range(2)}
        pl_boxes = {a: per_link_aabb_traj(lp[a], R) for a in range(2)}

        prune, tier = full_cascade_prunes(
            s_boxes[0], s_boxes[1],
            wp_boxes[0], wp_boxes[1],
            pl_boxes[0], pl_boxes[1],
            traj["time"], n_links=9)
        gt = gp4_capsule_gt_collides(lp[0], lp[1])
        unsound = prune and gt
        rows.append({
            "env": "dual_gp4", "task": task, "pair": "0-1",
            "T": T, "prune": prune, "prune_at_tier": tier,
            "gt": gt, "unsound": unsound,
        })

    df = pd.DataFrame(rows)
    df.to_csv("/sessions/ecstatic-trusting-meitner/mnt/APEX-MR/experiments/kds_prototype/results/dual_gp4_survey.csv", index=False)

    total = len(df)
    n_prune = df["prune"].sum()
    n_unsound = df["unsound"].sum()
    n_gt = df["gt"].sum()

    print(f"\nTotal pairs (dual_gp4): {total}")
    print(f"Ground truth collisions: {n_gt}")
    print(f"\nPrune breakdown:")
    for tier in ["tier1", "tier2", "tier3", "narrow"]:
        n = (df["prune_at_tier"] == tier).sum()
        pct = 100*n/total if total else 0
        print(f"  {tier:8}: {n:3d} ({pct:.1f}%)")
    print(f"\nTotal Cascade prunes: {n_prune}/{total} ({100*n_prune/total:.1f}%)")
    print(f"UNSOUND: {n_unsound}")

    if n_unsound == 0:
        print(f"\n✅ SOUND on dual_gp4 (Yaskawa 6-DOF)")

    # Compare with Panda numbers
    print(f"\n[COMPARISON with Panda (E7 v3)]:")
    print(f"  Panda dual/three/four (n=123): 64.2% prune, 0 unsound")
    print(f"  dual_gp4 (Yaskawa, n={total}):  {100*n_prune/total:.1f}% prune, {n_unsound} unsound")
    if abs(100*n_prune/total - 64.2) < 15:
        print(f"  → Similar coverage, Cascade generalizes across robot families")
    else:
        print(f"  → Coverage differs, investigate scene characteristics")
