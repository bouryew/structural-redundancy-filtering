"""
E13: Consolidated dashboard figure for Slide 8.

4-panel hero image summarizing all key findings:
  (A) Cascade Tier breakdown at margin=0 (sound, 158 pair)
  (B) Margin sensitivity curve
  (C) Cross-robot comparison (Panda vs GP4)
  (D) Radius robustness (E9 always-overlap = 0)

Designed for direct paste into Slide 8.
"""

import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

FIG_DIR = "/sessions/ecstatic-trusting-meitner/mnt/APEX-MR/experiments/kds_prototype/figures"


def fig_dashboard():
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle("Hierarchical KDS Cascade — 158-pair PoC + Full Audit (7/01 版)",
                 fontsize=15, weight='bold', y=0.99)

    # ===== Panel A: Cascade Tier breakdown =====
    ax = axes[0, 0]
    tiers = ["Tier 1\nStatic AABB", "Tier 2\nKinetic Whole", "Tier 3\nPer-link", "Narrow-phase\n(FCL)"]
    counts = [72, 15, 18, 53]  # from margin=0
    colors = ["#2E86AB", "#4A9E4E", "#88C572", "#E63946"]
    bars = ax.bar(tiers, counts, color=colors, edgecolor='black', linewidth=1.2)
    for bar, c in zip(bars, counts):
        pct = 100*c/158
        cum = sum(counts[:list(bars).index(bar)+1])
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
                f"{c}\n({pct:.1f}%)",
                ha='center', fontsize=11, weight='bold')
    ax.set_ylabel("# pairs", fontsize=11)
    ax.set_title("(A) Sound Cascade @ margin=0 — 158 Panda pairs\n"
                 "66.5% prunable (0 unsound, 100% recall on 22 GT collisions)",
                 fontsize=11)
    ax.grid(axis='y', alpha=0.3)

    # Cumulative annotation
    cum_text = "Cumulative:\n" + " → ".join(
        f"Tier{i+1}: {sum(counts[:i+1])}/{158} ({100*sum(counts[:i+1])/158:.1f}%)"
        for i in range(3)
    )
    ax.text(0.98, 0.98, cum_text, transform=ax.transAxes,
            fontsize=9, va='top', ha='right', family='monospace',
            bbox=dict(boxstyle='round', facecolor='#f0f0f0', alpha=0.9))

    # ===== Panel B: Margin sensitivity =====
    ax = axes[0, 1]
    margins = [0.0, 2.5, 5.0, 7.5, 10.0]
    total_prune_pct = [64.2, 54.5, 44.7, 39.8, 31.7]  # from margin_sensitivity 123-pair subset
    unsound_pct = [0, 0, 0, 0, 0]

    ax.plot(margins, total_prune_pct, 'o-', color='#2E86AB', linewidth=2.5,
            markersize=10, label='Prune rate')
    ax.axhline(66.5, color='#88C572', linestyle='--', alpha=0.6, label='158-pair @ margin=0 (66.5%)')
    for m, p in zip(margins, total_prune_pct):
        ax.text(m, p+2, f"{p:.1f}%", ha='center', fontsize=9)
    ax.set_xlabel("margin (cm)", fontsize=11)
    ax.set_ylabel("total prune rate (%)", fontsize=11)
    ax.set_title("(B) Margin sensitivity (all margins SOUND)\n"
                 "Trade-off: aggressive (0cm, 66.5%) vs safe (10cm, 31.7%)",
                 fontsize=11)
    ax.set_ylim(0, 80)
    ax.legend(loc='upper right', fontsize=9)
    ax.grid(alpha=0.3)

    # ===== Panel C: Cross-robot (Panda vs GP4) =====
    ax = axes[1, 0]
    robots = ["Panda 7-DOF\n(158 pairs)", "Yaskawa GP4 6-DOF\n(156 pairs)"]
    prune_rates = [66.5, 48.1]
    unsound = [0, 0]
    x = np.arange(len(robots))
    width = 0.5
    bars = ax.bar(x, prune_rates, width, color=['#2E86AB', '#F79256'],
                  edgecolor='black', linewidth=1.2)
    for bar, p, u in zip(bars, prune_rates, unsound):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1.5,
                f"{p:.1f}% prune\n0 unsound", ha='center', fontsize=11, weight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(robots)
    ax.set_ylabel("Prune rate (%)", fontsize=11)
    ax.set_ylim(0, 90)
    ax.set_title("(C) Cross-robot validation\n"
                 "Cascade generalizes: sound + effective on both families",
                 fontsize=11)
    ax.grid(axis='y', alpha=0.3)

    # ===== Panel D: Radius robustness =====
    ax = axes[1, 1]
    radii = [4, 6, 8, 10]
    always_overlap = [0, 0, 0, 0]  # E9 key finding
    prunable_case_c = [99.8, 96.6, 89.7, 84.4]  # Case C per-link "never overlap" %

    ax2 = ax.twinx()
    bars = ax.bar([r - 0.4 for r in radii], always_overlap, width=0.8,
                  color='#E63946', edgecolor='black', label='"Always-overlap" link-pairs')
    for r, v in zip(radii, always_overlap):
        ax.text(r - 0.4, 1.5, f"{v}", ha='center', fontsize=11, weight='bold', color='darkred')
    ax.set_ylim(0, 10)
    ax.set_ylabel('"Always-overlap link-pair" count', fontsize=10, color='#E63946')
    ax.tick_params(axis='y', labelcolor='#E63946')

    ax2.plot(radii, prunable_case_c, 's-', color='#2E86AB', linewidth=2.5,
             markersize=10, label='Case[C] link-pairs prunable %')
    for r, p in zip(radii, prunable_case_c):
        ax2.text(r + 0.3, p, f"{p:.1f}%", ha='left', va='center', fontsize=9)
    ax2.set_ylim(60, 105)
    ax2.set_ylabel("Case[C] per-link prunable (%)", fontsize=10, color='#2E86AB')
    ax2.tick_params(axis='y', labelcolor='#2E86AB')

    ax.set_xlabel("link radius (cm)", fontsize=11)
    ax.set_xticks(radii)
    ax.set_title("(D) Empirical Sufficient Condition RADIUS-ROBUST\n"
                 "\"always-overlap = 0\" holds at 4/6/8/10cm ⇒ Cascade always applicable",
                 fontsize=11)

    plt.tight_layout(rect=[0, 0, 1, 0.97])
    out = os.path.join(FIG_DIR, "fig5_dashboard.png")
    plt.savefig(out, dpi=130, bbox_inches='tight')
    plt.close()
    print(f"Saved dashboard: {out}")


def fig_wall_clock():
    """Complementary figure: estimated wall-clock speedup."""
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.5))
    fig.suptitle("Estimated Wall-clock Speedup (E11 proxy analysis)",
                 fontsize=13, weight='bold')

    # Left: bar chart baseline vs cascade
    ax = axes[0]
    scenarios = ["Baseline\n(no Cascade)", "Cascade\nmargin=0.05\n(Week 1 safe)", "Cascade\nmargin=0\n(max prune)"]
    times_ms = [1580, 882, 588]
    colors = ["#E63946", "#F79256", "#2E86AB"]
    bars = ax.bar(scenarios, times_ms, color=colors, edgecolor='black')
    for bar, t in zip(bars, times_ms):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 30,
                f"{t} ms", ha='center', fontsize=11, weight='bold')
    ax.set_ylabel("Estimated TPG-CD phase time (ms)", fontsize=11)
    ax.set_title("Baseline vs Cascade — 158 pairs, T_avg=100 waypoints", fontsize=11)
    ax.set_ylim(0, 1800)
    ax.grid(axis='y', alpha=0.3)
    # Annotations
    ax.annotate("2.68× speedup\n(63% saved)", xy=(2, 588), xytext=(1.8, 1200),
                arrowprops=dict(arrowstyle='->', lw=1.5, color='darkgreen'),
                fontsize=11, weight='bold', color='darkgreen', ha='center')

    # Right: sensitivity to FCL cost
    ax = axes[1]
    fcl_costs = [50, 100, 200, 500]
    speedups = [2.44, 2.68, 2.83, 2.92]
    ax.plot(fcl_costs, speedups, 'o-', color='#2E86AB', linewidth=2.5, markersize=10)
    for f, s in zip(fcl_costs, speedups):
        ax.text(f, s+0.05, f"{s:.2f}×", ha='center', fontsize=10, weight='bold')
    ax.set_xlabel("FCL narrow-phase cost per call (μs)", fontsize=11)
    ax.set_ylabel("Speedup vs baseline", fontsize=11)
    ax.set_title("Speedup vs assumed FCL cost (robust to cost estimate)", fontsize=11)
    ax.set_xscale("log")
    ax.set_ylim(2.0, 3.2)
    ax.grid(alpha=0.3)
    ax.axhline(1.0, color='red', linestyle='--', alpha=0.5, label='no speedup')
    ax.legend(fontsize=9)

    plt.tight_layout(rect=[0, 0, 1, 0.95])
    out = os.path.join(FIG_DIR, "fig6_wall_clock_proxy.png")
    plt.savefig(out, dpi=130, bbox_inches='tight')
    plt.close()
    print(f"Saved wall-clock figure: {out}")


if __name__ == "__main__":
    os.makedirs(FIG_DIR, exist_ok=True)
    fig_dashboard()
    fig_wall_clock()
    print("\nAll dashboard figures saved.")
