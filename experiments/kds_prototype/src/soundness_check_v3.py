"""
E7 v3: Full 3-Tier Cascade with per-link Tier 3, all radius-inflated.
Check if Tier 3 recovers prune rate while staying sound.
"""

import os, glob
import numpy as np
import pandas as pd
from aabb import (AABB, load_trajectory, compute_link_positions_traj)
from event_kds import kinetic_walk, per_link_kinetic_walk
from soundness_check import ground_truth_pair_collides, CAPSULE_RADIUS
from soundness_check_v2 import inflated_static_aabb, inflated_per_waypoint_aabb

ENVS = {
    "panda_two": (2, "t=15.0_RRTConnect_panda_two"),
    "panda_three": (3, "t=15.0_RRTConnect_panda_three"),
    "panda_four": (4, "t=15.0_RRTConnect_panda_four"),
}
BASE_DIR = "/sessions/ecstatic-trusting-meitner/mnt/mr-shortcut/mr-shortcut/outputs/tpgs"
R = CAPSULE_RADIUS  # 8 cm


def per_link_aabb_traj(link_positions_traj, r):
    """Per-SEGMENT, per-waypoint AABB with radius r around each capsule segment.

    Changed from point-based (9 point AABBs) to segment-based (8 segment AABBs)
    to correctly bound the full capsule swept volume between consecutive link
    points. This eliminates the segment-midpoint collision miss (soundness bug
    found in 10/19 1381-pair check, documented in paper/adaptive_r_study_2026_11_03.md).
    """
    T, L, _ = link_positions_traj.shape
    out = []
    n_segments = L - 1  # 8 segments between 9 link points
    for t in range(T):
        row = []
        for s in range(n_segments):
            p1 = link_positions_traj[t, s]
            p2 = link_positions_traj[t, s + 1]
            box = AABB(
                xmin=min(p1[0], p2[0]) - r, xmax=max(p1[0], p2[0]) + r,
                ymin=min(p1[1], p2[1]) - r, ymax=max(p1[1], p2[1]) + r,
                zmin=min(p1[2], p2[2]) - r, zmax=max(p1[2], p2[2]) + r,
            )
            row.append(box)
        out.append(row)
    return out


def full_cascade_prunes(s_A, s_B, wp_A, wp_B, pl_A, pl_B, times):
    """3-Tier Cascade with inflated bounds."""
    # Tier 1
    if not s_A.overlaps(s_B, margin=0.0):
        return True, "tier1"
    # Tier 2
    r = kinetic_walk(wp_A, times, wp_B, times, margin=0.0)
    if r["n_events"] == 0:
        return True, "tier2"
    # Tier 3
    r3 = per_link_kinetic_walk(pl_A, times, pl_B, times, margin=0.0, n_links=9)
    if r3["n_any_overlap_events"] == 0:
        return True, "tier3"
    return False, "narrow"


if __name__ == "__main__":
    print(f"E7 v3 — Full 3-Tier Cascade (Tier 1+2+3, all inflated {R*100:.0f}cm)")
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
            pl_boxes = {a: per_link_aabb_traj(lp[a], R) for a in range(num_arms)}

            for a in range(num_arms):
                for b in range(a+1, num_arms):
                    prune, tier = full_cascade_prunes(
                        s_boxes[a], s_boxes[b],
                        wp_boxes[a], wp_boxes[b],
                        pl_boxes[a], pl_boxes[b],
                        traj["time"])
                    gt = ground_truth_pair_collides(lp[a], lp[b])
                    unsound = prune and gt
                    rows.append({
                        "env": env_name, "task": task_name, "pair": f"{a}-{b}",
                        "prune": prune, "prune_at_tier": tier,
                        "gt": gt, "unsound": unsound,
                    })

    df = pd.DataFrame(rows)
    df.to_csv("/sessions/ecstatic-trusting-meitner/mnt/APEX-MR/experiments/kds_prototype/results/soundness_check_v3.csv", index=False)

    total = len(df)
    n_prune = df["prune"].sum()
    n_unsound = df["unsound"].sum()
    n_gt = df["gt"].sum()

    print(f"\nTotal: {total} pairs")
    print(f"Ground truth collisions: {n_gt}")
    print(f"\nPrune breakdown by Tier:")
    for tier in ["tier1", "tier2", "tier3", "narrow"]:
        n = (df["prune_at_tier"] == tier).sum()
        if tier == "narrow":
            print(f"  {tier:8}: {n:3d} ({100*n/total:.1f}%)  ← Cascade cannot prune, fire narrow-phase")
        else:
            print(f"  {tier:8}: {n:3d} ({100*n/total:.1f}%)  ← Cascade prunes at this Tier")
    print(f"\nTotal Cascade prunes: {n_prune}/{total} ({100*n_prune/total:.1f}%)")
    print(f"UNSOUND: {n_unsound}  ← should be 0")

    print(f"\n[COMPARISON with v2 (Tier 1+2 only)]:")
    print(f"  v2 prune (Tier 1+2 only):    66/123 (53.7%)")
    print(f"  v3 prune (Tier 1+2+3):       {n_prune}/{total} ({100*n_prune/total:.1f}%)")
    print(f"  Tier 3 rescue: +{n_prune-66} pairs ({100*(n_prune-66)/(123-66):.1f}% of remaining)")

    if n_unsound == 0:
        print(f"\n✅ Sound at all 3 Tiers")
    else:
        print(f"\n⚠ Still unsound cases: {n_unsound}")
        for _, r in df[df["unsound"]].head(5).iterrows():
            print(f"    {r['env']:13} {r['task']:30} pair {r['pair']} pruned at {r['prune_at_tier']}")
