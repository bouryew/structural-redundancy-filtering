"""
Survey all available trajectories — for each pair, compute:
    - Static AABB pruned? (Y/N)
    - Events count (kinetic)
    - Time-slice ops
    - Speedup ratio
Highlights cases where Static fails BUT Kinetic events << timesteps.
"""

import os
import glob
import numpy as np
import pandas as pd
from aabb import load_trajectory, compute_link_positions_traj, static_aabb, per_waypoint_aabb
from event_kds import static_filter, time_slice_cd, kinetic_walk

ENVS = {
    "panda_two": (2, "t=15.0_RRTConnect_panda_two"),
    "panda_three": (3, "t=15.0_RRTConnect_panda_three"),
    "panda_four": (4, "t=15.0_RRTConnect_panda_four"),
}

BASE_DIR = "/sessions/ecstatic-trusting-meitner/mnt/mr-shortcut/mr-shortcut/outputs/tpgs"


def survey_env(env_name, num_arms, dir_name, max_tasks=None):
    full_dir = os.path.join(BASE_DIR, dir_name)
    csvs = sorted(glob.glob(os.path.join(full_dir, "*.smoothed.csv")))
    if max_tasks:
        csvs = csvs[:max_tasks]
    rows = []
    for csv in csvs:
        task_name = os.path.basename(csv).replace(".smoothed.csv", "")
        try:
            traj, T = load_trajectory(csv, num_arms)
        except Exception as e:
            continue
        if T < 5:
            continue
        # Compute link positions per arm
        lp = {a: compute_link_positions_traj(traj[a], env_name, a)
              for a in range(num_arms)}
        s_boxes = {a: static_aabb(lp[a]) for a in range(num_arms)}
        wp_boxes = {a: per_waypoint_aabb(lp[a]) for a in range(num_arms)}

        for a in range(num_arms):
            for b in range(a+1, num_arms):
                r1 = static_filter(s_boxes[a], s_boxes[b], margin=0.05)
                r2 = time_slice_cd(wp_boxes[a], wp_boxes[b], margin=0.0)
                r3 = kinetic_walk(wp_boxes[a], traj["time"],
                                  wp_boxes[b], traj["time"], margin=0.0)
                rows.append({
                    "env": env_name,
                    "task": task_name,
                    "T": T,
                    "pair": f"{a}-{b}",
                    "static_pruned": r1["pruned"],
                    "TS_ops": r2["n_ops"],
                    "TS_events": r2["n_events"],
                    "K_ops": r3["n_ops"],
                    "K_events": r3["n_events"],
                    "speedup_K_over_TS": r2["n_ops"] / r3["n_ops"],
                    "event_density": r3["n_events"] / max(r3["n_ops"], 1),
                })
    return rows


if __name__ == "__main__":
    all_rows = []
    for env_name, (num_arms, dir_name) in ENVS.items():
        print(f"\n=== {env_name} ===")
        rows = survey_env(env_name, num_arms, dir_name, max_tasks=20)
        print(f"  {len(rows)} pairs analyzed")
        all_rows.extend(rows)

    df = pd.DataFrame(all_rows)
    out_csv = "/sessions/ecstatic-trusting-meitner/mnt/APEX-MR/experiments/kds_prototype/results/task_survey.csv"
    df.to_csv(out_csv, index=False)
    print(f"\n✅ Saved {len(df)} rows to {out_csv}")
    print()

    # === Summary ===
    print("="*78)
    print("SUMMARY: Where does Kinetic AABB add value over Static?")
    print("="*78)
    # Case A: Static prunes → Kinetic redundant
    case_a = df[df["static_pruned"] == True]
    print(f"\n[A] Static AABB already prunes: {len(case_a)} pairs ({100*len(case_a)/len(df):.1f}%)")
    print(f"    → Kinetic AABB is redundant here. Static is enough.")

    # Case B: Static fails AND events sparse → Kinetic wins big
    case_b = df[(df["static_pruned"] == False) & (df["event_density"] < 0.5)]
    print(f"\n[B] Static fails BUT events sparse (<50%): {len(case_b)} pairs ({100*len(case_b)/len(df):.1f}%)")
    print(f"    → Kinetic AABB filters narrow-phase CD substantially.")
    if len(case_b) > 0:
        print(f"    → mean event_density = {case_b['event_density'].mean():.3f}")
        print(f"    → mean events count = {case_b['K_events'].mean():.1f}")
        print(f"    → Top 5 (lowest event density):")
        top = case_b.nsmallest(5, "event_density")[["env", "task", "pair", "T", "K_events", "event_density"]]
        for _, r in top.iterrows():
            print(f"      {r['env']:13} {r['task']:30} pair {r['pair']}  T={r['T']:4d}  events={r['K_events']:4d}  density={r['event_density']:.3f}")

    # Case C: Static fails AND events dense → Kinetic degenerates
    case_c = df[(df["static_pruned"] == False) & (df["event_density"] >= 0.5)]
    print(f"\n[C] Static fails AND events dense (≥50%): {len(case_c)} pairs ({100*len(case_c)/len(df):.1f}%)")
    print(f"    → Kinetic AABB degenerates here, no help from broad-phase alone.")
    if len(case_c) > 0:
        print(f"    → Per-link upgrade needed (E4 test target).")

    print("\n" + "="*78)
    print(f"Pivot: Static-prunes={len(case_a)} | Kinetic-saves={len(case_b)} | Kinetic-degenerates={len(case_c)}")
    print("="*78)
