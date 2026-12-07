"""
E7 v2: Same soundness check, but AABBs are properly inflated by capsule radius.

v1 finding: Cascade unsound 4/123 because AABBs used bare link origins,
under-bounded actual capsule geometry.

Fix: inflate every AABB by capsule radius (8cm) BEFORE overlap tests.
This is the sound version, matching what mr-shortcut C++ would do.
"""

import os
import glob
import numpy as np
import pandas as pd
from aabb import (AABB, load_trajectory, compute_link_positions_traj)
from event_kds import kinetic_walk
from soundness_check import ground_truth_pair_collides, CAPSULE_RADIUS

ENVS = {
    "panda_two": (2, "t=15.0_RRTConnect_panda_two"),
    "panda_three": (3, "t=15.0_RRTConnect_panda_three"),
    "panda_four": (4, "t=15.0_RRTConnect_panda_four"),
}
BASE_DIR = "/sessions/ecstatic-trusting-meitner/mnt/mr-shortcut/mr-shortcut/outputs/tpgs"

R = CAPSULE_RADIUS  # 8 cm


def inflated_static_aabb(link_positions_traj, r):
    """Static AABB inflated by r on all 6 sides."""
    flat = link_positions_traj.reshape(-1, 3)
    b = AABB()
    b.xmin = flat[:, 0].min() - r
    b.xmax = flat[:, 0].max() + r
    b.ymin = flat[:, 1].min() - r
    b.ymax = flat[:, 1].max() + r
    b.zmin = flat[:, 2].min() - r
    b.zmax = flat[:, 2].max() + r
    return b


def inflated_per_waypoint_aabb(link_positions_traj, r):
    """Per-waypoint AABB with each waypoint box inflated by r."""
    T = len(link_positions_traj)
    out = []
    for t in range(T):
        pts = link_positions_traj[t]
        b = AABB()
        b.xmin = pts[:, 0].min() - r
        b.xmax = pts[:, 0].max() + r
        b.ymin = pts[:, 1].min() - r
        b.ymax = pts[:, 1].max() + r
        b.zmin = pts[:, 2].min() - r
        b.zmax = pts[:, 2].max() + r
        out.append(b)
    return out


def cascade_prunes(s_A, s_B, wp_A, wp_B, times):
    if not s_A.overlaps(s_B, margin=0.0):
        return True
    r = kinetic_walk(wp_A, times, wp_B, times, margin=0.0)
    return r["n_events"] == 0


if __name__ == "__main__":
    print(f"E7 v2 — Cascade SOUND version (AABB inflated by capsule radius {R*100:.0f}cm)")
    print("=" * 78)

    rows = []
    for env_name, (num_arms, dir_name) in ENVS.items():
        csvs = sorted(glob.glob(os.path.join(BASE_DIR, dir_name, "*.smoothed.csv")))[:15]
        for csv in csvs:
            task_name = os.path.basename(csv).replace(".smoothed.csv", "")
            try:
                traj, T = load_trajectory(csv, num_arms)
            except Exception:
                continue
            if T < 5:
                continue
            lp = {a: compute_link_positions_traj(traj[a], env_name, a) for a in range(num_arms)}
            s_boxes = {a: inflated_static_aabb(lp[a], R) for a in range(num_arms)}
            wp_boxes = {a: inflated_per_waypoint_aabb(lp[a], R) for a in range(num_arms)}

            for a in range(num_arms):
                for b in range(a+1, num_arms):
                    prune = cascade_prunes(s_boxes[a], s_boxes[b],
                                          wp_boxes[a], wp_boxes[b],
                                          traj["time"])
                    gt = ground_truth_pair_collides(lp[a], lp[b])
                    unsound = prune and gt
                    rows.append({
                        "env": env_name, "task": task_name, "pair": f"{a}-{b}",
                        "cascade_prunes": prune, "gt_collides": gt, "unsound": unsound,
                    })

    df = pd.DataFrame(rows)
    df.to_csv("/sessions/ecstatic-trusting-meitner/mnt/APEX-MR/experiments/kds_prototype/results/soundness_check_v2.csv", index=False)

    total = len(df)
    n_prune = df["cascade_prunes"].sum()
    n_gt = df["gt_collides"].sum()
    n_unsound = df["unsound"].sum()
    n_correct_prune = ((df["cascade_prunes"]) & (~df["gt_collides"])).sum()
    n_conservative = ((~df["cascade_prunes"]) & (~df["gt_collides"])).sum()

    print(f"\nTotal pairs: {total}")
    print(f"Cascade prunes:                    {n_prune} ({100*n_prune/total:.1f}%)")
    print(f"Ground truth collision (capsule):  {n_gt} ({100*n_gt/total:.1f}%)")
    print(f"\n[SOUNDNESS RESULT]:")
    print(f"  UNSOUND cases:  {n_unsound}  ← should be 0")

    print(f"\n[CONFUSION MATRIX]:")
    print(f"  Cascade prune  &  GT no collide (CORRECT prune):     {n_correct_prune}")
    print(f"  Cascade prune  &  GT collides   (UNSOUND!):          {n_unsound}")
    print(f"  Cascade fire   &  GT no collide (conservative):      {n_conservative}")
    print(f"  Cascade fire   &  GT collides   (CORRECT fire):      {n_gt - n_unsound}")

    if n_unsound == 0:
        print(f"\n✅ Cascade is SOUND on all {total} tested pairs (with proper radius inflation)")
    else:
        print(f"\n⚠ Still {n_unsound} unsound — need larger margin or per-link Tier 3")

    # Compare with v1
    print("\n[BEFORE vs AFTER radius inflation]:")
    print(f"  v1 (unSOUND): prune={103}/123 (83.7%), unsound=4")
    print(f"  v2 (SOUND):   prune={n_prune}/{total} ({100*n_prune/total:.1f}%), unsound={n_unsound}")
    print(f"  Prune rate cost of soundness: {(103-n_prune)/103*100:.1f}%")
