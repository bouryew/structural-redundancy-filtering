"""
E6 Rerun of 158-pair survey using ANALYTICAL event solver.
Compare against discrete PoC to find:
  1. Cases where discrete PoC was UNSAFE (missed events between waypoints)
  2. New Case [A]/[B]/[C] distribution under analytical
  3. Speedup / precision changes
"""

import os
import glob
import pandas as pd
from aabb import load_trajectory, compute_link_positions_traj, static_aabb, per_waypoint_aabb
from event_kds import static_filter, time_slice_cd, kinetic_walk
from analytical_event import compare_discrete_vs_analytical, analytical_first_event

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
        except Exception:
            continue
        if T < 5:
            continue
        lp = {a: compute_link_positions_traj(traj[a], env_name, a) for a in range(num_arms)}
        s_boxes = {a: static_aabb(lp[a]) for a in range(num_arms)}
        wp_boxes = {a: per_waypoint_aabb(lp[a]) for a in range(num_arms)}

        for a in range(num_arms):
            for b in range(a+1, num_arms):
                r1 = static_filter(s_boxes[a], s_boxes[b], margin=0.05)
                cmp = compare_discrete_vs_analytical(wp_boxes[a], wp_boxes[b], traj["time"])
                rows.append({
                    "env": env_name,
                    "task": task_name,
                    "T": T,
                    "pair": f"{a}-{b}",
                    "static_pruned": r1["pruned"],
                    "discrete_events": cmp["discrete_events"],
                    "analytical_segments": cmp["analytical_n_segments_with_event"],
                    "analytical_first_t": cmp["analytical_first_event_time"],
                    "discrete_says_no_event": cmp["discrete_says_no_event"],
                    "analytical_says_event": cmp["analytical_says_event"],
                    "discrete_unsafe": cmp["discrete_unsafe"],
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
    out_csv = "/sessions/ecstatic-trusting-meitner/mnt/APEX-MR/experiments/kds_prototype/results/task_survey_analytical.csv"
    df.to_csv(out_csv, index=False)
    print(f"\n✅ Saved {len(df)} rows to {out_csv}\n")

    # Analysis
    print("=" * 78)
    print("E6 ANALYTICAL SURVEY — Comparison with Discrete PoC")
    print("=" * 78)

    total = len(df)
    unsafe = df[df["discrete_unsafe"]]
    print(f"\n[SOUNDNESS] Discrete PoC UNSAFE cases (missed between-waypoint events):")
    print(f"  {len(unsafe)}/{total} pairs ({100*len(unsafe)/total:.2f}%)")
    if len(unsafe) > 0:
        print(f"  → Discrete PoC would have said 'safe to prune' but analytical detected event")
        print(f"\n  Top unsafe cases:")
        for _, r in unsafe.head(10).iterrows():
            print(f"    {r['env']:13} {r['task']:30} pair {r['pair']}  "
                  f"analytical_events={r['analytical_segments']}, first_t={r['analytical_first_t']:.3f}s")
    else:
        print(f"  → PoC discrete method was SOUND on all 158 pairs (matches analytical)")

    # Count agreement
    both_no_event = df[df["discrete_says_no_event"] & (~df["analytical_says_event"])]
    both_have_event = df[(~df["discrete_says_no_event"]) & df["analytical_says_event"]]
    disagreement = df[df["discrete_says_no_event"] != (~df["analytical_says_event"])]

    print(f"\n[AGREEMENT]:")
    print(f"  Both agree: NO event → {len(both_no_event)} pairs")
    print(f"  Both agree: EVENT   → {len(both_have_event)} pairs")
    print(f"  Disagree           → {len(disagreement)} pairs")

    # Case [A]/[B]/[C] under analytical
    # [A] static prunes | [B] static fails but analytical events sparse | [C] dense
    case_a = df[df["static_pruned"] == True]
    non_prunable = df[df["static_pruned"] == False]
    if len(non_prunable) > 0:
        # Analytical event density = segments_with_event / (T-1)
        non_prunable_c = non_prunable.copy()
        non_prunable_c["ana_density"] = non_prunable_c["analytical_segments"] / (non_prunable_c["T"] - 1)
        case_b = non_prunable_c[non_prunable_c["ana_density"] < 0.5]
        case_c = non_prunable_c[non_prunable_c["ana_density"] >= 0.5]

        print(f"\n[CASE DISTRIBUTION under ANALYTICAL]:")
        print(f"  [A] Static prunes:                             {len(case_a):3d} pairs ({100*len(case_a)/total:.1f}%)")
        print(f"  [B] Static fails, analytical events sparse:    {len(case_b):3d} pairs ({100*len(case_b)/total:.1f}%)")
        print(f"  [C] Static fails, analytical events dense:     {len(case_c):3d} pairs ({100*len(case_c)/total:.1f}%)")
        print(f"\n  [B] mean ana_density: {case_b['ana_density'].mean():.3f}"
              f"  (PoC discrete was 9.8%)")
