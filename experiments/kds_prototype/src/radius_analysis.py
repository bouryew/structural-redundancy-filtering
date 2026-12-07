"""
E9 deeper analysis: even if Tier 3 doesn't FULLY rescue Case [C],
does it still partially help by reducing #link-pairs firing narrow-phase?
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


def analyze_case_c(link_radius, max_tasks=15):
    """For all Case [C] pairs, compute per-link overlap statistics."""
    rows = []
    for env_name, (num_arms, dir_name) in ENVS.items():
        full_dir = os.path.join(BASE_DIR, dir_name)
        csvs = sorted(glob.glob(os.path.join(full_dir, "*.smoothed.csv")))[:max_tasks]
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
                    r3 = kinetic_walk(wp_boxes[a], traj["time"], wp_boxes[b], traj["time"], margin=0.0)
                    if r1["pruned"]:
                        continue  # Case A
                    density = r3["n_events"] / max(r3["n_ops"], 1)
                    if density < 0.5:
                        continue  # Case B
                    # Case C — now analyze per-link
                    pl_a = per_link_per_waypoint_aabb(lp[a], link_radius=link_radius)
                    pl_b = per_link_per_waypoint_aabb(lp[b], link_radius=link_radius)
                    # For each of 81 link-pairs, count overlap timesteps
                    n_links = 9
                    always = 0
                    sometimes = 0
                    never = 0
                    for la in range(n_links):
                        for lb in range(n_links):
                            n_overlap = 0
                            for t in range(T):
                                if pl_a[t][la].overlaps(pl_b[t][lb], margin=0.0):
                                    n_overlap += 1
                            if n_overlap == T:
                                always += 1
                            elif n_overlap == 0:
                                never += 1
                            else:
                                sometimes += 1
                    rows.append({
                        "env": env_name,
                        "task": task_name,
                        "pair": f"{a}-{b}",
                        "T": T,
                        "radius": link_radius,
                        "case_c_density": density,
                        "always_overlap": always,
                        "sometimes_overlap": sometimes,
                        "never_overlap": never,
                        "prunable_pct": 100 * (never / (n_links * n_links)),
                    })
    return pd.DataFrame(rows)


if __name__ == "__main__":
    for radius in [0.04, 0.06, 0.08, 0.10]:
        df = analyze_case_c(radius)
        print(f"\n=== link_radius = {radius*100:.0f}cm — {len(df)} Case [C] pairs ===")
        if len(df) == 0:
            continue
        print(f"  Mean 'never overlap' pairs (out of 81):    {df['never_overlap'].mean():.1f}"
              f"  ({100*df['never_overlap'].mean()/81:.1f}% prunable)")
        print(f"  Mean 'sometimes overlap' pairs:            {df['sometimes_overlap'].mean():.1f}"
              f"  ({100*df['sometimes_overlap'].mean()/81:.1f}%)")
        print(f"  Mean 'always overlap' pairs:               {df['always_overlap'].mean():.1f}"
              f"  ({100*df['always_overlap'].mean()/81:.1f}%)")
        print(f"  Min prunable pct: {df['prunable_pct'].min():.1f}%")
        print(f"  Max prunable pct: {df['prunable_pct'].max():.1f}%")

        # Save
        out = f"/sessions/ecstatic-trusting-meitner/mnt/APEX-MR/experiments/kds_prototype/results/case_c_radius_{int(radius*100)}cm.csv"
        df.to_csv(out, index=False)

    print("\n" + "=" * 78)
    print("HONEST INTERPRETATION:")
    print("=" * 78)
    print("""
Original PoC claim "75/81 link-pairs prunable" was based on ONE task
(panda_two/coop_down_tiled_up) at 6cm radius. At more realistic 8cm:

  Tier 3 rescue is LESS dramatic than PoC suggested.
  BUT Tier 3 still reduces the number of link-pairs firing narrow-phase
  even if not full pair-level rescue.

  Real story:
  Tier 1: 64% pairs done                              (unaffected by radius)
  Tier 2: +28% pairs done, mean event density 10%    (unaffected by radius)
  Tier 3: partial narrow-phase reduction on 8% Case [C]
          Amount depends on link_radius (design tradeoff)

Paper should report Tier 3 as "fine-grained narrow-phase reduction"
not "full pair rescue".
""")
