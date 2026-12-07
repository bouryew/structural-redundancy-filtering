"""
Final survey: sound Cascade (8cm inflation, margin=0.05 Week 1 default)
on FULL 158-pair set. This is the number to put in paper.

Also compute margin=0 for max-prune upper bound.
"""

import os, glob
import numpy as np
import pandas as pd
from aabb import AABB, load_trajectory, compute_link_positions_traj
from event_kds import kinetic_walk, per_link_kinetic_walk
from soundness_check import ground_truth_pair_collides
from soundness_check_v2 import inflated_static_aabb, inflated_per_waypoint_aabb
from soundness_check_v3 import per_link_aabb_traj

ENVS = {
    "panda_two": (2, "t=15.0_RRTConnect_panda_two"),
    "panda_three": (3, "t=15.0_RRTConnect_panda_three"),
    "panda_four": (4, "t=15.0_RRTConnect_panda_four"),
}
BASE_DIR = "/sessions/ecstatic-trusting-meitner/mnt/mr-shortcut/mr-shortcut/outputs/tpgs"
R = 0.08


def cascade_prunes(s_A, s_B, wp_A, wp_B, pl_A, pl_B, times, margin):
    if not s_A.overlaps(s_B, margin=margin):
        return True, "tier1"
    r = kinetic_walk(wp_A, times, wp_B, times, margin=margin)
    if r["n_events"] == 0:
        return True, "tier2"
    r3 = per_link_kinetic_walk(pl_A, times, pl_B, times, margin=margin, n_links=9)
    if r3["n_any_overlap_events"] == 0:
        return True, "tier3"
    return False, "narrow"


if __name__ == "__main__":
    all_pairs = []
    for env_name, (num_arms, dir_name) in ENVS.items():
        # max_tasks=20 to match original 158-pair survey
        csvs = sorted(glob.glob(os.path.join(BASE_DIR, dir_name, "*.smoothed.csv")))[:20]
        for csv in csvs:
            task = os.path.basename(csv).replace(".smoothed.csv", "")
            try:
                traj, T = load_trajectory(csv, num_arms)
            except Exception:
                continue
            if T < 5:
                continue
            lp = {a: compute_link_positions_traj(traj[a], env_name, a) for a in range(num_arms)}
            s = {a: inflated_static_aabb(lp[a], R) for a in range(num_arms)}
            wp = {a: inflated_per_waypoint_aabb(lp[a], R) for a in range(num_arms)}
            pl = {a: per_link_aabb_traj(lp[a], R) for a in range(num_arms)}
            for a in range(num_arms):
                for b in range(a+1, num_arms):
                    gt = ground_truth_pair_collides(lp[a], lp[b], r=R)
                    all_pairs.append({
                        "env": env_name, "task": task, "pair": f"{a}-{b}",
                        "s_A": s[a], "s_B": s[b],
                        "wp_A": wp[a], "wp_B": wp[b],
                        "pl_A": pl[a], "pl_B": pl[b],
                        "times": traj["time"], "gt": gt,
                    })

    total = len(all_pairs)
    print(f"Precomputed {total} pairs\n")

    for margin_cm in [0.0, 5.0]:
        margin = margin_cm / 100
        t1 = t2 = t3 = narrow = unsound = 0
        n_gt = 0
        for p in all_pairs:
            prune, tier = cascade_prunes(
                p["s_A"], p["s_B"], p["wp_A"], p["wp_B"],
                p["pl_A"], p["pl_B"], p["times"], margin=margin)
            if p["gt"]:
                n_gt += 1
            if tier == "tier1": t1 += 1
            elif tier == "tier2": t2 += 1
            elif tier == "tier3": t3 += 1
            else: narrow += 1
            if prune and p["gt"]:
                unsound += 1
        prune_total = t1 + t2 + t3
        print(f"=== Margin = {margin_cm}cm ===")
        print(f"  Tier 1:  {t1:3d} ({100*t1/total:.1f}%)")
        print(f"  Tier 2: +{t2:3d} ({100*t2/total:.1f}%)")
        print(f"  Tier 3: +{t3:3d} ({100*t3/total:.1f}%)")
        print(f"  Narrow:  {narrow:3d} ({100*narrow/total:.1f}%)")
        print(f"  Total prune: {prune_total}/{total} ({100*prune_total/total:.1f}%)")
        print(f"  Unsound: {unsound}, GT collide: {n_gt}")
        print()

    # Also count per-env breakdown at margin=0.05
    print("=== Per-env breakdown @ margin=0.05m (Week 1 default) ===")
    per_env = {}
    for p in all_pairs:
        env = p["env"]
        prune, tier = cascade_prunes(
            p["s_A"], p["s_B"], p["wp_A"], p["wp_B"],
            p["pl_A"], p["pl_B"], p["times"], margin=0.05)
        per_env.setdefault(env, {"total": 0, "prune": 0, "unsound": 0})
        per_env[env]["total"] += 1
        if prune:
            per_env[env]["prune"] += 1
        if prune and p["gt"]:
            per_env[env]["unsound"] += 1
    for env, s in per_env.items():
        pct = 100*s["prune"]/s["total"]
        print(f"  {env:13} : {s['prune']:3d}/{s['total']:3d} pairs ({pct:.1f}%) unsound={s['unsound']}")
