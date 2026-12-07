"""
E10: Margin sensitivity — how does the safety margin choice affect Cascade coverage?

Margin is added to AABB overlap check (aabb.overlaps(other, margin=X)).
   Larger margin = more conservative = more "fire narrow-phase" (safer but less prune)
   Smaller margin = more aggressive prune (faster but risks unsound)

Sweep margin ∈ {0.0, 0.025, 0.05, 0.075, 0.1}m on full sound Cascade.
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


def cascade_prunes_with_margin(s_A, s_B, wp_A, wp_B, pl_A, pl_B, times, margin=0.0):
    """3-Tier cascade with configurable margin on ALL Tiers."""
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
    margins = [0.0, 0.025, 0.05, 0.075, 0.1]
    print(f"E10 — Margin sensitivity (capsule inflated {R*100:.0f}cm + margin variable)")
    print("=" * 78)

    # Precompute geometry once per pair
    all_pair_data = []
    for env_name, (num_arms, dir_name) in ENVS.items():
        csvs = sorted(glob.glob(os.path.join(BASE_DIR, dir_name, "*.smoothed.csv")))[:15]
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
                    all_pair_data.append({
                        "env": env_name, "task": task, "pair": f"{a}-{b}",
                        "s_A": s[a], "s_B": s[b],
                        "wp_A": wp[a], "wp_B": wp[b],
                        "pl_A": pl[a], "pl_B": pl[b],
                        "times": traj["time"],
                        "gt": gt,
                    })

    print(f"Precomputed geometry for {len(all_pair_data)} pairs\n")

    rows = []
    for margin in margins:
        n_prune_t1 = n_prune_t2 = n_prune_t3 = n_narrow = n_unsound = 0
        for pd_ in all_pair_data:
            prune, tier = cascade_prunes_with_margin(
                pd_["s_A"], pd_["s_B"],
                pd_["wp_A"], pd_["wp_B"],
                pd_["pl_A"], pd_["pl_B"],
                pd_["times"], margin=margin)
            unsound = prune and pd_["gt"]
            if tier == "tier1": n_prune_t1 += 1
            elif tier == "tier2": n_prune_t2 += 1
            elif tier == "tier3": n_prune_t3 += 1
            else: n_narrow += 1
            if unsound: n_unsound += 1

        total = len(all_pair_data)
        total_prune = n_prune_t1 + n_prune_t2 + n_prune_t3
        rows.append({
            "margin_cm": margin * 100,
            "tier1": n_prune_t1, "tier2": n_prune_t2, "tier3": n_prune_t3,
            "narrow": n_narrow, "total_prune": total_prune,
            "prune_pct": 100*total_prune/total,
            "unsound": n_unsound,
        })

    df = pd.DataFrame(rows)
    df.to_csv("/sessions/ecstatic-trusting-meitner/mnt/APEX-MR/experiments/kds_prototype/results/margin_sensitivity.csv", index=False)

    print(f"{'margin':>7} {'Tier1':>6} {'Tier2':>6} {'Tier3':>6} {'Narrow':>7} {'Total prune %':>14} {'Unsound':>8}")
    for _, r in df.iterrows():
        print(f"{r['margin_cm']:>5.1f}cm {int(r['tier1']):>6d} {int(r['tier2']):>6d} {int(r['tier3']):>6d} "
              f"{int(r['narrow']):>7d} {r['prune_pct']:>13.1f}% {int(r['unsound']):>8d}")

    print("\n" + "=" * 78)
    print("INTERPRETATION:")
    print("=" * 78)
    print("""
Margin = 0.0:   most aggressive prune (tightest bounds).
                Watch for unsound cases.
Margin = 0.05:  Week 1 default. Safer, less prune.
Margin = 0.10:  very conservative, min prune.

If margin=0 shows unsound cases: current inflation (8cm) + margin=0
                                  is at boundary; margin should be > 0.
If unsound stays 0 across margins: 8cm inflation alone is enough safety.

Choose margin: smallest that keeps unsound=0 → optimal prune rate.
""")
