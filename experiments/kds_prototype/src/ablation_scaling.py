"""
E14 (N-scaling) + E15 (Cascade ablation) combined.

E14: How does sound Cascade prune rate change with N?
   panda_two (N=2), panda_three (N=3), panda_four (N=4)

E15: What if we ONLY use Tier 1, or Tier 1+2, or full Cascade?
   Shows each Tier's marginal contribution rigorously.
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
    "panda_two":   (2, "t=15.0_RRTConnect_panda_two"),
    "panda_three": (3, "t=15.0_RRTConnect_panda_three"),
    "panda_four":  (4, "t=15.0_RRTConnect_panda_four"),
}
BASE_DIR = "/sessions/ecstatic-trusting-meitner/mnt/mr-shortcut/mr-shortcut/outputs/tpgs"
R = 0.08

# ---------------------------------------------------------------------
# Configuration levels (E15 ablation)
# ---------------------------------------------------------------------
def config_none(s_A, s_B, wp_A, wp_B, pl_A, pl_B, times):
    """No filter — every pair fires narrow-phase."""
    return False, "narrow"


def config_static(s_A, s_B, wp_A, wp_B, pl_A, pl_B, times):
    """Tier 1 only (Week 1 baseline with inflation)."""
    if not s_A.overlaps(s_B, margin=0.0):
        return True, "tier1"
    return False, "narrow"


def config_static_kinetic(s_A, s_B, wp_A, wp_B, pl_A, pl_B, times):
    """Tier 1 + Tier 2."""
    if not s_A.overlaps(s_B, margin=0.0):
        return True, "tier1"
    r = kinetic_walk(wp_A, times, wp_B, times, margin=0.0)
    if r["n_events"] == 0:
        return True, "tier2"
    return False, "narrow"


def config_full(s_A, s_B, wp_A, wp_B, pl_A, pl_B, times):
    """Full 3-Tier Cascade."""
    if not s_A.overlaps(s_B, margin=0.0):
        return True, "tier1"
    r = kinetic_walk(wp_A, times, wp_B, times, margin=0.0)
    if r["n_events"] == 0:
        return True, "tier2"
    r3 = per_link_kinetic_walk(pl_A, times, pl_B, times, margin=0.0, n_links=9)
    if r3["n_any_overlap_events"] == 0:
        return True, "tier3"
    return False, "narrow"


CONFIGS = [
    ("None (baseline)", config_none),
    ("Tier 1 (Static)", config_static),
    ("Tier 1+2 (Static+Kinetic)", config_static_kinetic),
    ("Tier 1+2+3 (Full Cascade)", config_full),
]


def collect_all_pairs():
    all_pairs = []
    for env_name, (num_arms, dir_name) in ENVS.items():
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
                        "env": env_name, "num_arms": num_arms,
                        "task": task, "pair": f"{a}-{b}",
                        "s_A": s[a], "s_B": s[b],
                        "wp_A": wp[a], "wp_B": wp[b],
                        "pl_A": pl[a], "pl_B": pl[b],
                        "times": traj["time"], "gt": gt,
                    })
    return all_pairs


def evaluate_config(pairs, config_fn):
    n_prune = n_unsound = 0
    for p in pairs:
        prune, _ = config_fn(p["s_A"], p["s_B"], p["wp_A"], p["wp_B"],
                             p["pl_A"], p["pl_B"], p["times"])
        if prune:
            n_prune += 1
        if prune and p["gt"]:
            n_unsound += 1
    return n_prune, n_unsound


def wall_clock_estimate(pairs, config_fn, T_avg=100):
    """Estimated wall-clock time (μs) for this config on given pairs."""
    FCL = 100.0; AABB_CHK = 0.1; KIN = 0.2; PL = 8.0
    total_us = 0
    for p in pairs:
        prune, tier = config_fn(p["s_A"], p["s_B"], p["wp_A"], p["wp_B"],
                                p["pl_A"], p["pl_B"], p["times"])
        # cost breakdown by which tier decided
        if tier == "tier1":
            total_us += AABB_CHK
        elif tier == "tier2":
            total_us += AABB_CHK + KIN * T_avg
        elif tier == "tier3":
            total_us += AABB_CHK + KIN * T_avg + PL * T_avg
        else:  # narrow
            # cost = whatever tiers ran + narrow-phase
            if config_fn == config_none:
                total_us += FCL * T_avg
            elif config_fn == config_static:
                total_us += AABB_CHK + FCL * T_avg
            elif config_fn == config_static_kinetic:
                total_us += AABB_CHK + KIN * T_avg + FCL * T_avg
            else:  # full
                total_us += AABB_CHK + KIN * T_avg + PL * T_avg + FCL * T_avg
    return total_us


if __name__ == "__main__":
    print("Collecting all pairs (this may take a moment)...")
    all_pairs = collect_all_pairs()
    total = len(all_pairs)
    n_gt_all = sum(1 for p in all_pairs if p["gt"])
    print(f"Total: {total} pairs, {n_gt_all} GT collisions")

    # ============ E15: Ablation across configs ============
    print("\n" + "=" * 78)
    print("E15 ABLATION — coverage + wall-clock across configurations")
    print("=" * 78)
    print(f"\n{'Config':<30} {'Prune %':>10} {'Sound?':>8} {'Time (ms)':>12} {'vs Baseline':>13}")
    print("-" * 80)

    baseline_us = None
    for name, fn in CONFIGS:
        n_prune, n_unsound = evaluate_config(all_pairs, fn)
        time_us = wall_clock_estimate(all_pairs, fn)
        if baseline_us is None:
            baseline_us = time_us
        speedup = baseline_us / time_us if time_us > 0 else 1.0
        print(f"{name:<30} {100*n_prune/total:>9.1f}% "
              f"{'✅ 0' if n_unsound==0 else f'⚠ {n_unsound}':>8} "
              f"{time_us/1000:>11.1f}  {speedup:>11.2f}×")

    # ============ E14: N-scaling ============
    print("\n" + "=" * 78)
    print("E14 N-SCALING — sound Cascade coverage by env")
    print("=" * 78)
    print(f"\n{'Env':<15} {'N':>3} {'#pairs':>7} {'GT coll':>8} {'Prune%':>8} {'Unsound':>8}")
    print("-" * 70)

    for env_name, (num_arms, _) in ENVS.items():
        env_pairs = [p for p in all_pairs if p["env"] == env_name]
        env_gt = sum(1 for p in env_pairs if p["gt"])
        n_prune, n_unsound = evaluate_config(env_pairs, config_full)
        prune_pct = 100 * n_prune / len(env_pairs) if env_pairs else 0
        print(f"{env_name:<15} {num_arms:>3} {len(env_pairs):>7} {env_gt:>8} "
              f"{prune_pct:>7.1f}% {n_unsound:>8}")

    # ============ E15 detail: marginal contribution per Tier ============
    print("\n" + "=" * 78)
    print("MARGINAL CONTRIBUTION of each Tier (delta over previous config)")
    print("=" * 78)
    prev_prune = 0
    for i, (name, fn) in enumerate(CONFIGS):
        n_prune, _ = evaluate_config(all_pairs, fn)
        pct = 100 * n_prune / total
        if i == 0:
            print(f"  {name:<30}: {pct:5.1f}% (baseline)")
        else:
            delta = pct - prev_prune_pct
            print(f"  {name:<30}: {pct:5.1f}% (+{delta:.1f}% vs prev)")
        prev_prune_pct = pct

    # Save
    out = "/sessions/ecstatic-trusting-meitner/mnt/APEX-MR/experiments/kds_prototype/results/ablation_scaling.txt"
    with open(out, "w") as f:
        f.write("E14+E15 raw results, see stdout output.\n")
    print(f"\n(Detailed data — see printed table above)")
