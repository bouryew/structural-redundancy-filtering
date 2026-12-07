"""
Generate figures for 7/10 slides showing:
    Fig 1: Static vs Kinetic AABB overlap timeline on a "killer" demo case
    Fig 2: Survey-wide pivot: events distribution (Case A / B / C bars)
    Fig 3: Speedup ratio histogram
"""

import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from aabb import load_trajectory, compute_link_positions_traj, static_aabb, per_waypoint_aabb
from event_kds import static_filter, time_slice_cd, kinetic_walk

FIG_DIR = "/sessions/ecstatic-trusting-meitner/mnt/APEX-MR/experiments/kds_prototype/figures"
RESULTS_DIR = "/sessions/ecstatic-trusting-meitner/mnt/APEX-MR/experiments/kds_prototype/results"
BASE_TPG = "/sessions/ecstatic-trusting-meitner/mnt/mr-shortcut/mr-shortcut/outputs/tpgs"


def fig1_killer_case():
    """A case where Static fails but Kinetic events = 0 → perfect demo."""
    # Use panda_three/shelf_0_wall_2 pair (0,1) — Static fails, events=0
    csv = f"{BASE_TPG}/t=15.0_RRTConnect_panda_three/shelf_0_wall_2.smoothed.csv"
    traj, T = load_trajectory(csv, num_arms=3)
    lp0 = compute_link_positions_traj(traj[0], "panda_three", 0)
    lp1 = compute_link_positions_traj(traj[1], "panda_three", 1)
    sa = static_aabb(lp0); sb = static_aabb(lp1)
    wp_a = per_waypoint_aabb(lp0); wp_b = per_waypoint_aabb(lp1)

    # Per-waypoint: do AABB_A(t) and AABB_B(t) overlap?
    overlaps_kinetic = []  # per timestep (same time array)
    for t in range(T):
        overlaps_kinetic.append(1 if wp_a[t].overlaps(wp_b[t], margin=0.0) else 0)
    overlaps_static = sa.overlaps(sb, margin=0.05)  # single bool for the whole traj

    fig, axes = plt.subplots(2, 1, figsize=(11, 5), sharex=True)

    # Top: Static AABB says "overlap during entire trajectory"
    axes[0].fill_between(traj["time"], 0, 1, color='red' if overlaps_static else 'green',
                         alpha=0.3, label="Static AABB verdict")
    axes[0].text(traj["time"][-1]/2, 0.5,
                 f"Static AABB: {'OVERLAP — cannot prune' if overlaps_static else 'NO overlap — prunable'}",
                 ha='center', va='center', fontsize=14, weight='bold',
                 color='darkred' if overlaps_static else 'darkgreen')
    axes[0].set_ylim(0, 1)
    axes[0].set_yticks([])
    axes[0].set_title("Static AABB (Week 1 baseline) — 1 verdict for entire trajectory", fontsize=12)

    # Bottom: Kinetic per-waypoint
    times = traj["time"]
    axes[1].fill_between(times, 0, overlaps_kinetic, color='red', alpha=0.5, step='mid',
                         label="Kinetic overlap (per waypoint)")
    events_count = sum(overlaps_kinetic)
    axes[1].text(times[-1]/2, 0.5,
                 f"Kinetic AABB(t): {events_count} events / {T} waypoints"
                 + (f"  → 100% PRUNED" if events_count == 0 else f"  → {100*events_count/T:.0f}% events"),
                 ha='center', va='center', fontsize=14, weight='bold',
                 color='darkgreen' if events_count == 0 else 'darkred')
    axes[1].set_ylim(0, 1)
    axes[1].set_yticks([])
    axes[1].set_xlabel("time (s)", fontsize=11)
    axes[1].set_title("Kinetic AABB(t) — per-waypoint verdict", fontsize=12)

    fig.suptitle("Demo case: panda_three / shelf_0_wall_2 / pair (arm 0, arm 1)\n"
                 "Static says 'overlap' (no prune), but Kinetic finds 0 actual overlap events",
                 fontsize=12, weight='bold')
    plt.tight_layout()
    out = os.path.join(FIG_DIR, "fig1_killer_case.png")
    plt.savefig(out, dpi=120, bbox_inches='tight')
    plt.close()
    print(f"Saved {out}  (events={events_count}, T={T})")


def fig2_survey_pivot():
    """Bar chart: Case A / B / C distribution + speedup."""
    df = pd.read_csv(os.path.join(RESULTS_DIR, "task_survey.csv"))
    cat_A = df[df["static_pruned"] == True]
    cat_B = df[(df["static_pruned"] == False) & (df["event_density"] < 0.5)]
    cat_C = df[(df["static_pruned"] == False) & (df["event_density"] >= 0.5)]

    fig, axes = plt.subplots(1, 2, figsize=(13, 4.5))

    # Left: bar chart of A/B/C count
    cats = ["[A] Static already\nprunes", "[B] Kinetic adds\nfilter (sparse events)",
            "[C] Both fail\n→ need Per-link"]
    counts = [len(cat_A), len(cat_B), len(cat_C)]
    colors = ["#88c", "#4a8", "#c66"]
    bars = axes[0].bar(cats, counts, color=colors, edgecolor='black')
    for bar, c in zip(bars, counts):
        axes[0].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 2,
                     f"{c} pairs\n({100*c/len(df):.1f}%)",
                     ha='center', fontsize=11, weight='bold')
    axes[0].set_ylim(0, max(counts) * 1.25)
    axes[0].set_ylabel("# task pairs", fontsize=11)
    axes[0].set_title(f"Where does Kinetic AABB help?  ({len(df)} pairs surveyed across panda_two/three/four)",
                      fontsize=11)
    axes[0].grid(axis='y', alpha=0.3)

    # Right: event_density histogram for Case B (where kinetic helps)
    if len(cat_B) > 0:
        axes[1].hist(cat_B["event_density"], bins=20, color="#4a8", edgecolor='black', alpha=0.8)
        axes[1].axvline(cat_B["event_density"].mean(), color='red', linestyle='--',
                       linewidth=2, label=f"mean = {cat_B['event_density'].mean():.3f}")
        axes[1].set_xlabel("event density = events / total waypoint comparisons", fontsize=11)
        axes[1].set_ylabel("# pairs", fontsize=11)
        axes[1].set_title(f"Case [B]: event density distribution ({len(cat_B)} pairs)\n"
                          f"Mean event density {cat_B['event_density'].mean():.1%}  → ≈"
                          f" {1/cat_B['event_density'].mean():.1f}× narrow-phase reduction",
                          fontsize=11)
        axes[1].legend()
        axes[1].grid(alpha=0.3)

    plt.tight_layout()
    out = os.path.join(FIG_DIR, "fig2_survey_pivot.png")
    plt.savefig(out, dpi=120, bbox_inches='tight')
    plt.close()
    print(f"Saved {out}")


def fig3_speedup_comparison():
    """For Case B pairs, show events vs full time-slice ops ratio."""
    df = pd.read_csv(os.path.join(RESULTS_DIR, "task_survey.csv"))
    cat_B = df[(df["static_pruned"] == False) & (df["event_density"] < 0.5)].copy()
    cat_B["TS_full"] = cat_B["TS_ops"]
    cat_B["K_useful"] = cat_B["K_events"].clip(lower=1)  # narrow-phase CD calls saved

    fig, ax = plt.subplots(figsize=(11, 4.5))
    cat_B_sorted = cat_B.sort_values("TS_ops").reset_index(drop=True)
    x = np.arange(len(cat_B_sorted))
    ax.bar(x - 0.2, cat_B_sorted["TS_ops"], width=0.4, label="Time-slice ops (naive CD)",
           color="#c66", alpha=0.8, edgecolor='black')
    ax.bar(x + 0.2, cat_B_sorted["K_events"], width=0.4, label="Kinetic events (CD calls needed)",
           color="#4a8", alpha=0.8, edgecolor='black')
    ax.set_yscale("log")
    ax.set_xlabel("task pair (sorted by trajectory length)", fontsize=11)
    ax.set_ylabel("# CD operations (log scale)", fontsize=11)
    ax.set_title(f"CD-call savings on Case [B] pairs (n={len(cat_B_sorted)})\n"
                 f"Median speedup: time-slice ops / kinetic events = "
                 f"{(cat_B['TS_ops']/cat_B['K_useful']).median():.0f}×",
                 fontsize=11)
    ax.legend(fontsize=10)
    ax.grid(axis='y', alpha=0.3)
    plt.tight_layout()
    out = os.path.join(FIG_DIR, "fig3_speedup.png")
    plt.savefig(out, dpi=120, bbox_inches='tight')
    plt.close()
    print(f"Saved {out}")


if __name__ == "__main__":
    os.makedirs(FIG_DIR, exist_ok=True)
    fig1_killer_case()
    fig2_survey_pivot()
    fig3_speedup_comparison()
    print("\nAll figures saved.")
