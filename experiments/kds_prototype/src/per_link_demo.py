"""
E4: Per-link AABB demo on Case [C] tasks where whole-robot kinetic also fails.

Shows: even when whole-robot AABBs always overlap, per-link 9×9 pairs
may show MOST link-pairs prunable (only a few "active" link-pairs).
"""

import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from aabb import (load_trajectory, compute_link_positions_traj,
                  static_aabb, per_waypoint_aabb, per_link_per_waypoint_aabb)
from event_kds import static_filter, kinetic_walk, per_link_kinetic_walk

BASE_TPG = "/sessions/ecstatic-trusting-meitner/mnt/mr-shortcut/mr-shortcut/outputs/tpgs"
FIG_DIR = "/sessions/ecstatic-trusting-meitner/mnt/APEX-MR/experiments/kds_prototype/figures"
RESULTS_DIR = "/sessions/ecstatic-trusting-meitner/mnt/APEX-MR/experiments/kds_prototype/results"

# Pick worst Case [C] panda_two task: coop_down_tiled_up (event density 82%)
DEMO = ("panda_two", "t=15.0_RRTConnect_panda_two", "coop_down_tiled_up", 2)


def run_per_link_analysis():
    env_name, dir_name, task, num_arms = DEMO
    csv = f"{BASE_TPG}/{dir_name}/{task}.smoothed.csv"
    traj, T = load_trajectory(csv, num_arms)
    print(f"=== {env_name} / {task} ===")
    print(f"  {T} waypoints, dur {traj['time'][-1]:.1f}s, {num_arms} arms\n")

    # Per-link link positions
    lp = {a: compute_link_positions_traj(traj[a], env_name, a) for a in range(num_arms)}

    s_boxes = {a: static_aabb(lp[a]) for a in range(num_arms)}
    wp_boxes = {a: per_waypoint_aabb(lp[a]) for a in range(num_arms)}
    pl_boxes = {a: per_link_per_waypoint_aabb(lp[a], link_radius=0.06)
                for a in range(num_arms)}

    # Pair 0-1
    print("--- Layer comparison on pair (0,1) ---")
    r1 = static_filter(s_boxes[0], s_boxes[1], margin=0.05)
    r3 = kinetic_walk(wp_boxes[0], traj["time"], wp_boxes[1], traj["time"], margin=0.0)
    r4 = per_link_kinetic_walk(pl_boxes[0], traj["time"], pl_boxes[1], traj["time"],
                                margin=0.0, n_links=9)
    print(f"  M1 Static whole-robot:    pruned={r1['pruned']}")
    print(f"  M3 Kinetic whole-robot:   {r3['n_events']}/{r3['n_ops']} events  "
          f"(density {r3['n_events']/r3['n_ops']*100:.1f}%)")
    print(f"  M4 Per-link kinetic:      {r4['n_any_overlap_events']}/{r4['T_A']} timesteps with any overlap")
    print(f"                            {r4['n_link_events']}/{r4['n_ops']} link-pair events  "
          f"(density {r4['n_link_events']/r4['n_ops']*100:.1f}%)")

    # Per-timestep, which link-pairs actually overlap?
    n_links = 9
    link_pair_overlap_count = np.zeros((n_links, n_links), dtype=int)
    timeline_per_link_pair = {}
    for t in range(T):
        for la in range(n_links):
            for lb in range(n_links):
                if pl_boxes[0][t][la].overlaps(pl_boxes[1][t][lb], margin=0.0):
                    link_pair_overlap_count[la, lb] += 1
                    timeline_per_link_pair.setdefault((la, lb), []).append(t)

    # Compute "always-overlapping" link pairs vs "sometimes/never"
    always = np.sum(link_pair_overlap_count == T)
    never = np.sum(link_pair_overlap_count == 0)
    sometimes = n_links*n_links - always - never
    print(f"\n  Link-pair classification ({n_links}×{n_links}={n_links**2} total):")
    print(f"    Always overlapping:    {always} pairs  → cannot prune")
    print(f"    Sometimes overlapping: {sometimes} pairs → kinetic can prune temporal windows")
    print(f"    Never overlapping:     {never} pairs  → static-prunable at link level")

    return {
        "env": env_name, "task": task, "T": T,
        "r1": r1, "r3": r3, "r4": r4,
        "overlap_matrix": link_pair_overlap_count,
        "always": always, "sometimes": sometimes, "never": never,
    }


def fig4_per_link_heatmap(data):
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))

    # Left: heatmap of overlap frequency per link-pair
    matrix = data["overlap_matrix"]
    T = data["T"]
    fraction = matrix / T
    im = axes[0].imshow(fraction, cmap='Reds', vmin=0, vmax=1, aspect='auto')
    axes[0].set_xticks(range(9))
    axes[0].set_yticks(range(9))
    axes[0].set_xticklabels([f"L{i}" for i in range(9)])
    axes[0].set_yticklabels([f"L{i}" for i in range(9)])
    axes[0].set_xlabel("arm 1 link", fontsize=11)
    axes[0].set_ylabel("arm 0 link", fontsize=11)
    axes[0].set_title(f"Per-link overlap fraction over {T} waypoints", fontsize=11)
    for i in range(9):
        for j in range(9):
            v = fraction[i, j]
            if v > 0.01:
                axes[0].text(j, i, f"{v:.2f}", ha='center', va='center',
                            color='white' if v > 0.5 else 'black', fontsize=8)
    plt.colorbar(im, ax=axes[0], label="overlap fraction")

    # Right: classification bar
    cats = ["Never overlap\n(static-prunable)", "Sometimes overlap\n(kinetic-prunable temporal)",
            "Always overlap\n(narrow-phase needed)"]
    counts = [data["never"], data["sometimes"], data["always"]]
    colors = ["#4a8", "#fc4", "#c66"]
    bars = axes[1].bar(cats, counts, color=colors, edgecolor='black')
    for bar, c in zip(bars, counts):
        axes[1].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
                     f"{c}/81\n({100*c/81:.1f}%)",
                     ha='center', fontsize=11, weight='bold')
    axes[1].set_ylim(0, 81 * 1.2)
    axes[1].set_ylabel("# link-pairs (out of 9×9 = 81)", fontsize=11)
    axes[1].set_title(f"Per-link kinetic AABB classification\n"
                      f"on {data['env']}/{data['task']} pair (0,1)", fontsize=11)
    axes[1].grid(axis='y', alpha=0.3)

    plt.suptitle(f"E4 demo: Whole-robot AABB always overlaps, "
                 f"but {data['never']}/81 link-pairs are prunable",
                 fontsize=12, weight='bold')
    plt.tight_layout()
    out = os.path.join(FIG_DIR, "fig4_per_link_heatmap.png")
    plt.savefig(out, dpi=120, bbox_inches='tight')
    plt.close()
    print(f"\nSaved {out}")


if __name__ == "__main__":
    os.makedirs(FIG_DIR, exist_ok=True)
    data = run_per_link_analysis()
    fig4_per_link_heatmap(data)
