"""
E7: Soundness verification.

For every pair the Cascade claims "prunable", verify no actual collision exists
using capsule-capsule ground truth.

Panda links approximated as capsules:
  - Line segment from link_i origin to link_{i+1} origin
  - Radius = Panda published spec (~7-8cm)

Capsule-capsule collision: min segment-segment distance < r_A + r_B
"""

import os
import glob
import numpy as np
import pandas as pd
from aabb import (load_trajectory, compute_link_positions_traj,
                  static_aabb, per_waypoint_aabb, per_link_per_waypoint_aabb)
from event_kds import static_filter, kinetic_walk

ENVS = {
    "panda_two": (2, "t=15.0_RRTConnect_panda_two"),
    "panda_three": (3, "t=15.0_RRTConnect_panda_three"),
    "panda_four": (4, "t=15.0_RRTConnect_panda_four"),
}
BASE_DIR = "/sessions/ecstatic-trusting-meitner/mnt/mr-shortcut/mr-shortcut/outputs/tpgs"

# Panda link capsule radius (published spec, per-link)
CAPSULE_RADIUS = 0.08  # 8 cm — realistic Panda link radius


def segment_segment_distance(p1, p2, q1, q2):
    """
    Compute minimum distance between two 3D line segments p1-p2 and q1-q2.
    Standard formulation from Ericson "Real-Time Collision Detection" §5.1.9.
    """
    d1 = p2 - p1
    d2 = q2 - q1
    r = p1 - q1
    a = np.dot(d1, d1)
    e = np.dot(d2, d2)
    f = np.dot(d2, r)

    EPS = 1e-9
    if a <= EPS and e <= EPS:
        # Both segments degenerate to points
        return np.linalg.norm(p1 - q1)
    if a <= EPS:
        s = 0.0
        t = f / e
        t = np.clip(t, 0.0, 1.0)
    else:
        c = np.dot(d1, r)
        if e <= EPS:
            t = 0.0
            s = np.clip(-c / a, 0.0, 1.0)
        else:
            b = np.dot(d1, d2)
            denom = a * e - b * b
            if abs(denom) > EPS:
                s = np.clip((b * f - c * e) / denom, 0.0, 1.0)
            else:
                s = 0.0
            t = (b * s + f) / e
            if t < 0.0:
                t = 0.0
                s = np.clip(-c / a, 0.0, 1.0)
            elif t > 1.0:
                t = 1.0
                s = np.clip((b - c) / a, 0.0, 1.0)

    closest_p = p1 + s * d1
    closest_q = q1 + t * d2
    return np.linalg.norm(closest_p - closest_q)


def capsule_capsule_collide(link_positions_A, link_positions_B, r=CAPSULE_RADIUS):
    """
    Given 2 sets of (9, 3) link positions, check if any capsule pair collides.
    Capsule for link i = segment from link_positions[i] to link_positions[i+1], radius r.
    """
    n_links = len(link_positions_A) - 1  # 8 capsules
    for i in range(n_links):
        p1 = link_positions_A[i]
        p2 = link_positions_A[i+1]
        for j in range(n_links):
            q1 = link_positions_B[j]
            q2 = link_positions_B[j+1]
            d = segment_segment_distance(p1, p2, q1, q2)
            if d < 2 * r:  # 2*r because both capsules have radius r
                return True
    return False


def ground_truth_pair_collides(lp_A, lp_B, r=CAPSULE_RADIUS):
    """
    For a pair of trajectories (lp_A, lp_B), does ANY timestep have capsule collision?
    lp_A, lp_B: (T, 9, 3) arrays.
    Returns:
      - True if any timestep has collision
      - False if all timesteps are clear
    """
    T = min(len(lp_A), len(lp_B))
    for t in range(T):
        if capsule_capsule_collide(lp_A[t], lp_B[t], r):
            return True
    return False


def cascade_prunes_pair(s_boxes_A, s_boxes_B, wp_boxes_A, wp_boxes_B, times):
    """
    Determine if Cascade (Tier 1 + Tier 2) says "prune this pair".
    Returns True if fully prunable, False if narrow-phase needed.
    """
    # Tier 1: Static
    if not s_boxes_A.overlaps(s_boxes_B, margin=0.0):
        return True
    # Tier 2: Kinetic walk
    r = kinetic_walk(wp_boxes_A, times, wp_boxes_B, times, margin=0.0)
    if r["n_events"] == 0:
        return True
    return False


if __name__ == "__main__":
    print(f"E7 SOUNDNESS CHECK — Cascade prune claims vs capsule-capsule ground truth")
    print(f"Capsule radius: {CAPSULE_RADIUS*100:.0f}cm per link")
    print("=" * 78)

    rows = []
    for env_name, (num_arms, dir_name) in ENVS.items():
        full_dir = os.path.join(BASE_DIR, dir_name)
        csvs = sorted(glob.glob(os.path.join(full_dir, "*.smoothed.csv")))[:15]
        for csv in csvs:
            task_name = os.path.basename(csv).replace(".smoothed.csv", "")
            try:
                traj, T = load_trajectory(csv, num_arms)
            except Exception:
                continue
            if T < 5:
                continue
            lp = {a: compute_link_positions_traj(traj[a], env_name, a) for a in range(num_arms)}
            s_boxes = {a: static_aabb(lp[a]) for a in range(num_arms)}
            wp_boxes = {a: per_waypoint_aabb(lp[a]) for a in range(num_arms)}

            for a in range(num_arms):
                for b in range(a+1, num_arms):
                    cascade_says_prune = cascade_prunes_pair(
                        s_boxes[a], s_boxes[b],
                        wp_boxes[a], wp_boxes[b],
                        traj["time"])
                    gt_collides = ground_truth_pair_collides(lp[a], lp[b])
                    # UNSOUND if: Cascade prunes but ground truth says collision
                    unsound = cascade_says_prune and gt_collides
                    rows.append({
                        "env": env_name,
                        "task": task_name,
                        "pair": f"{a}-{b}",
                        "T": T,
                        "cascade_prunes": cascade_says_prune,
                        "gt_collides": gt_collides,
                        "unsound": unsound,
                    })

    df = pd.DataFrame(rows)
    out = "/sessions/ecstatic-trusting-meitner/mnt/APEX-MR/experiments/kds_prototype/results/soundness_check.csv"
    df.to_csv(out, index=False)

    total = len(df)
    n_prune = df["cascade_prunes"].sum()
    n_gt_collide = df["gt_collides"].sum()
    n_unsound = df["unsound"].sum()
    n_correct_prune = ((df["cascade_prunes"]) & (~df["gt_collides"])).sum()
    n_correct_fire = ((~df["cascade_prunes"]) & (df["gt_collides"])).sum()
    n_conservative = ((~df["cascade_prunes"]) & (~df["gt_collides"])).sum()

    print(f"\nTotal pairs: {total}")
    print(f"Cascade prunes:                    {n_prune} ({100*n_prune/total:.1f}%)")
    print(f"Ground truth collision (capsule):  {n_gt_collide} ({100*n_gt_collide/total:.1f}%)")
    print()
    print(f"[SOUNDNESS RESULT]:")
    print(f"  UNSOUND cases (prune but GT collides):  {n_unsound}  ← should be 0")
    print()
    print(f"[CONFUSION MATRIX]:")
    print(f"  Cascade prune  &  GT no collide (correct prune):     {n_correct_prune}")
    print(f"  Cascade prune  &  GT collides   (UNSOUND!):          {n_unsound}")
    print(f"  Cascade fire   &  GT no collide (conservative):      {n_conservative}")
    print(f"  Cascade fire   &  GT collides   (correct fire):      {n_correct_fire}")

    if n_unsound == 0:
        print(f"\n✅ Cascade is SOUND on all {total} tested pairs")
    else:
        print(f"\n⚠ Cascade has {n_unsound} unsound cases — investigate:")
        for _, r in df[df["unsound"]].head(10).iterrows():
            print(f"    {r['env']:13} {r['task']:30} pair {r['pair']}")

    if n_conservative > 0:
        print(f"\nNote: {n_conservative} pairs Cascade said 'fire narrow-phase' but GT clear")
        print(f"       This is OK (conservative), just means narrow-phase would be extra work")
        print(f"       Ratio conservative/total_fire: {100*n_conservative/(total - n_prune):.1f}%")
