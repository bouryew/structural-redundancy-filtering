"""
E9 sensitivity: how does per-link bounding radius affect Cascade coverage?

Rerun Case [A]/[B]/[C] classification with link_radius ∈ {0.04, 0.06, 0.08, 0.10, 0.12}m
to characterize:
  - Small radius: less prune (under-bound risk = unsound)
  - Large radius: more prune → less prune (over-bound = safe but wasteful)

The "sweet spot" is smallest radius that stays sound.
Panda published spec: link radius ~7-8cm, so 0.08m is realistic.
"""

import os
import glob
import numpy as np
import pandas as pd
from aabb import (load_trajectory, compute_link_positions_traj,
                  static_aabb, per_waypoint_aabb, per_link_per_waypoint_aabb)
from event_kds import static_filter, kinetic_walk, per_link_kinetic_walk

ENVS = {
    "panda_two": (2, "t=15.0_RRTConnect_panda_two"),
    "panda_three": (3, "t=15.0_RRTConnect_panda_three"),
    "panda_four": (4, "t=15.0_RRTConnect_panda_four"),
}
BASE_DIR = "/sessions/ecstatic-trusting-meitner/mnt/mr-shortcut/mr-shortcut/outputs/tpgs"


def run_survey(link_radius, max_tasks_per_env=15):
    rows = []
    for env_name, (num_arms, dir_name) in ENVS.items():
        full_dir = os.path.join(BASE_DIR, dir_name)
        csvs = sorted(glob.glob(os.path.join(full_dir, "*.smoothed.csv")))[:max_tasks_per_env]
        for csv in csvs:
            task_name = os.path.basename(csv).replace(".smoothed.csv", "")
            try:
                traj, T = load_trajectory(csv, num_arms)
            except Exception:
                continue
            if T < 5:
                continue
            lp = {a: compute_link_positions_traj(traj[a], env_name, a) for a in range(num_arms)}
            # NOTE: static AABB uses link origins (point-based), not affected by radius
            #       per_link uses radius inflation
            s_boxes = {a: static_aabb(lp[a]) for a in range(num_arms)}
            wp_boxes = {a: per_waypoint_aabb(lp[a]) for a in range(num_arms)}
            pl_boxes = {a: per_link_per_waypoint_aabb(lp[a], link_radius=link_radius)
                        for a in range(num_arms)}

            for a in range(num_arms):
                for b in range(a+1, num_arms):
                    r1 = static_filter(s_boxes[a], s_boxes[b], margin=0.05)
                    r3 = kinetic_walk(wp_boxes[a], traj["time"], wp_boxes[b], traj["time"], margin=0.0)
                    # Tier 3 with this radius
                    r4 = per_link_kinetic_walk(pl_boxes[a], traj["time"], pl_boxes[b], traj["time"],
                                                margin=0.0, n_links=9)
                    rows.append({
                        "env": env_name,
                        "task": task_name,
                        "pair": f"{a}-{b}",
                        "T": T,
                        "radius": link_radius,
                        "static_pruned": r1["pruned"],
                        "tier2_events": r3["n_events"],
                        "tier3_any_overlap_timesteps": r4["n_any_overlap_events"],
                        "tier3_link_events": r4["n_link_events"],
                    })
    return pd.DataFrame(rows)


def summarize(df, radius):
    total = len(df)
    case_a = (df["static_pruned"] == True).sum()
    non_prunable = df[df["static_pruned"] == False]
    if len(non_prunable) == 0:
        case_b, case_c = 0, 0
    else:
        density = non_prunable["tier2_events"] / (non_prunable["T"] - 1)
        case_b = (density < 0.5).sum()
        case_c = (density >= 0.5).sum()
    # Tier 3 rescue rate on Case C pairs
    case_c_df = non_prunable[(non_prunable["tier2_events"] / (non_prunable["T"] - 1)) >= 0.5]
    if len(case_c_df) > 0:
        # For Case C pairs, count how many have tier3_link_events > 0 (per-link found overlap)
        # Prune rate = pairs where per-link says NO overlap ever
        c_rescue = (case_c_df["tier3_link_events"] == 0).sum()
        c_rescue_rate = 100 * c_rescue / len(case_c_df)
    else:
        c_rescue = 0
        c_rescue_rate = 0
    return {
        "radius_cm": radius * 100,
        "total": total,
        "A": case_a,
        "A_pct": 100 * case_a / total,
        "B": case_b,
        "B_pct": 100 * case_b / total,
        "C": case_c,
        "C_pct": 100 * case_c / total,
        "C_rescued_by_tier3": c_rescue,
        "C_rescue_pct": c_rescue_rate,
    }


if __name__ == "__main__":
    radii = [0.04, 0.06, 0.08, 0.10, 0.12]
    summaries = []
    for r in radii:
        print(f"Running survey with link_radius={r*100:.0f}cm...")
        df = run_survey(r)
        s = summarize(df, r)
        summaries.append(s)

    print("\n" + "=" * 90)
    print("E9 RADIUS SENSITIVITY — Cascade coverage as link_radius changes")
    print("=" * 90)
    print(f"\n{'radius':>7} {'total':>6} {'A':>5} {'A%':>7} {'B':>5} {'B%':>7} {'C':>5} {'C%':>7} {'C_rescued':>10} {'C_rescue%':>10}")
    for s in summaries:
        print(f"{s['radius_cm']:>6.0f}cm {s['total']:>6d} {s['A']:>5d} {s['A_pct']:>6.1f}% "
              f"{s['B']:>5d} {s['B_pct']:>6.1f}% {s['C']:>5d} {s['C_pct']:>6.1f}% "
              f"{s['C_rescued_by_tier3']:>10d} {s['C_rescue_pct']:>9.1f}%")

    print("\n" + "=" * 90)
    print("INTERPRETATION:")
    print("=" * 90)
    print("""
Case [A] % is INDEPENDENT of radius (uses link origin only, not inflated)
Case [B] / [C] transition boundary shifts with radius:
   Smaller radius → more Case [B] (fewer events)
   Larger  radius → more Case [C] (more events)

C_rescued% = fraction of Case [C] pairs where TIER 3 per-link says "no overlap ever"
   Smaller radius → higher rescue (per-link boxes don't overlap → prune)
   Larger  radius → lower  rescue (per-link boxes may overlap → fire narrow-phase)

Panda spec suggests ~7-8cm link radius as realistic.
Look for: at 8cm, is C_rescue% still meaningful? (i.e., Tier 3 still useful)
""")
