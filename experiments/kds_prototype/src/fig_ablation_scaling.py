"""
Figure for E14 N-scaling + E15 Ablation.
Two panels: (A) Ablation bars + speedup line, (B) N-scaling per env.
"""

import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

FIG_DIR = "/sessions/ecstatic-trusting-meitner/mnt/APEX-MR/experiments/kds_prototype/figures"


def fig_ablation_scaling():
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    fig.suptitle("E14 N-scaling + E15 Cascade Ablation (158 pairs, sound)",
                 fontsize=14, weight='bold')

    # ===== Panel A: Ablation with speedup =====
    ax = axes[0]
    configs = ["None\n(baseline)", "Tier 1\n(Static)", "Tier 1+2\n(+Kinetic)", "Tier 1+2+3\n(Full)"]
    prune_pcts = [0.0, 45.6, 55.1, 66.5]
    speedups = [1.00, 1.84, 2.22, 2.68]
    colors = ["#E63946", "#F79256", "#4A9E4E", "#2E86AB"]

    x = np.arange(len(configs))
    width = 0.6
    bars = ax.bar(x, prune_pcts, width, color=colors, edgecolor='black', linewidth=1.2)
    for bar, p in zip(bars, prune_pcts):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1.5,
                f"{p:.1f}%", ha='center', fontsize=11, weight='bold')

    # Speedup on secondary y-axis
    ax2 = ax.twinx()
    ax2.plot(x, speedups, 'o-', color='darkgreen', linewidth=2.5, markersize=10,
             label='wall-clock speedup', zorder=5)
    for i, s in zip(x, speedups):
        ax2.text(i + 0.15, s + 0.05, f"{s:.2f}×", fontsize=10,
                 color='darkgreen', weight='bold')
    ax2.set_ylabel("Wall-clock speedup vs baseline", fontsize=11, color='darkgreen')
    ax2.tick_params(axis='y', labelcolor='darkgreen')
    ax2.set_ylim(0.5, 3.2)
    ax2.grid(False)

    ax.set_xticks(x)
    ax.set_xticklabels(configs, fontsize=10)
    ax.set_ylabel("Sound prune rate (%)", fontsize=11)
    ax.set_ylim(0, 80)
    ax.set_title("(A) Ablation — each Tier's marginal contribution\n"
                 "Tier 1: +45.6% / Tier 2: +9.5% / Tier 3: +11.4%",
                 fontsize=11)
    ax.grid(axis='y', alpha=0.3)

    # ===== Panel B: N-scaling =====
    ax = axes[1]
    envs = ["N=2\npanda_two", "N=3\npanda_three", "N=4\npanda_four", "N=2 (GP4)\ndual_gp4"]
    n_pairs = [20, 18, 120, 156]
    prune_pcts = [10.0, 55.6, 77.5, 48.1]
    gt_collisions = [16, 3, 3, 1]
    colors_n = ["#E63946", "#F79256", "#2E86AB", "#7986CB"]

    x = np.arange(len(envs))
    bars = ax.bar(x, prune_pcts, width, color=colors_n, edgecolor='black', linewidth=1.2)
    for bar, p, n_p, n_g in zip(bars, prune_pcts, n_pairs, gt_collisions):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 2,
                f"{p:.1f}% prune", ha='center', fontsize=11, weight='bold')
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() - 6,
                f"{n_p} pairs\n{n_g} GT coll", ha='center', fontsize=9, color='white',
                weight='bold' if bar.get_height() > 20 else 'normal')
    ax.set_xticks(x)
    ax.set_xticklabels(envs, fontsize=10)
    ax.set_ylabel("Sound prune rate (%)", fontsize=11)
    ax.set_ylim(0, 100)
    ax.set_title("(B) N-scaling — prune rate ↑ as arms spatially distribute\n"
                 "N=2 tight (0/20 pairs are diagonal) vs N=4 ring (many diagonal pairs)",
                 fontsize=11)
    ax.grid(axis='y', alpha=0.3)

    # Add annotation about c(N) closed-loop
    ax.annotate("Confirms Week 1 c(N) curve —\nlarger N ⇒ more spatially\ndistributed pairs ⇒ higher prune",
                xy=(2, 77.5), xytext=(0.5, 92),
                fontsize=9, ha='left',
                arrowprops=dict(arrowstyle='->', lw=1.2, color='darkblue'),
                bbox=dict(boxstyle='round', facecolor='#e8f4f8', alpha=0.9))

    plt.tight_layout(rect=[0, 0, 1, 0.94])
    out = os.path.join(FIG_DIR, "fig7_ablation_scaling.png")
    plt.savefig(out, dpi=130, bbox_inches='tight')
    plt.close()
    print(f"Saved: {out}")


if __name__ == "__main__":
    os.makedirs(FIG_DIR, exist_ok=True)
    fig_ablation_scaling()
