"""
Final aggregated figure: 5-env + 3-Tier Cascade summary.
"""

import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

FIG_DIR = "/sessions/ecstatic-trusting-meitner/mnt/APEX-MR/experiments/kds_prototype/figures"


def fig_final_aggregate():
    fig, axes = plt.subplots(1, 2, figsize=(15, 5.5))
    fig.suptitle("Hierarchical KDS Cascade — Final Aggregated Results (5 envs, 489 pairs)",
                 fontsize=14, weight='bold')

    # ===== Panel A: All 5 envs side by side =====
    ax = axes[0]
    envs = ["panda_two\n(N=2)", "panda_two_rod\n(N=2 +tool)", "panda_three\n(N=3)",
            "panda_four\n(N=4)", "panda_four_bins\n(N=4 bins)", "dual_gp4\n(N=2, Yaskawa)"]
    prune = [10.0, 12.0, 55.6, 77.5, 75.3, 48.1]
    n_pairs = [20, 25, 18, 120, 150, 156]
    n_gt = [16, 16, 3, 3, 10, 1]
    unsound = [0, 0, 0, 0, 0, 0]
    colors = ["#E63946", "#B71C1C", "#F79256", "#2E86AB", "#1E5C8A", "#7986CB"]

    x = np.arange(len(envs))
    width = 0.65
    bars = ax.bar(x, prune, width, color=colors, edgecolor='black', linewidth=1.2)
    for bar, p, n_p, n_g in zip(bars, prune, n_pairs, n_gt):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 2,
                f"{p:.1f}%", ha='center', fontsize=11, weight='bold')
        ax.text(bar.get_x() + bar.get_width()/2,
                min(bar.get_height() - 5, 5),
                f"n={n_p}\ngt={n_g}", ha='center', fontsize=8,
                color='white' if p > 15 else 'black')
    ax.set_xticks(x)
    ax.set_xticklabels(envs, fontsize=9, rotation=0)
    ax.set_ylabel("Sound prune rate (%)", fontsize=11)
    ax.set_ylim(0, 100)
    ax.set_title("(A) Cascade on 5 environments (Panda + Yaskawa)\n"
                 "0 unsound across ALL 489 pairs → Cascade generalizes",
                 fontsize=11)
    ax.grid(axis='y', alpha=0.3)

    # Aggregate line
    aggregate = 100 * (10.0*20 + 12.0*25 + 55.6*18 + 77.5*120 + 75.3*150 + 48.1*156) / (100 * sum(n_pairs))
    ax.axhline(aggregate, color='green', linestyle='--', alpha=0.7, linewidth=2,
               label=f'Aggregate: {aggregate:.1f}% (n=489)')
    ax.legend(loc='upper right', fontsize=10)

    # ===== Panel B: Cascade cumulative coverage on original 3 envs =====
    ax = axes[1]
    tiers = ["None\n(baseline)", "Tier 1\nStatic", "+Tier 2\nKinetic", "+Tier 3\nPer-link"]
    cumulative_pct = [0.0, 45.6, 55.1, 66.5]
    speedup = [1.00, 1.84, 2.22, 2.68]
    colors_t = ["#E63946", "#F79256", "#4A9E4E", "#2E86AB"]

    x = np.arange(len(tiers))
    width = 0.55
    bars = ax.bar(x, cumulative_pct, width, color=colors_t, edgecolor='black', linewidth=1.2)
    for i, (bar, p) in enumerate(zip(bars, cumulative_pct)):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1.5,
                f"{p:.1f}%", ha='center', fontsize=11, weight='bold')
        if i > 0:
            delta = p - cumulative_pct[i-1]
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height()/2,
                    f"+{delta:.1f}%\n(new)", ha='center', fontsize=10,
                    color='white', weight='bold')

    ax2 = ax.twinx()
    ax2.plot(x, speedup, 'o-', color='darkgreen', linewidth=2.5, markersize=10,
             label='wall-clock speedup')
    for i, s in zip(x, speedup):
        ax2.text(i + 0.15, s + 0.05, f"{s:.2f}×", fontsize=10, weight='bold', color='darkgreen')
    ax2.set_ylabel("Speedup vs baseline (E11 proxy)", fontsize=10, color='darkgreen')
    ax2.tick_params(axis='y', labelcolor='darkgreen')
    ax2.set_ylim(0.5, 3.2)

    ax.set_xticks(x)
    ax.set_xticklabels(tiers, fontsize=10)
    ax.set_ylabel("Sound prune rate (%)", fontsize=11)
    ax.set_ylim(0, 80)
    ax.set_title("(B) Cascade Ablation on 158-pair Panda subset\n"
                 "Each Tier adds concrete coverage + speedup",
                 fontsize=11)
    ax.grid(axis='y', alpha=0.3)

    plt.tight_layout(rect=[0, 0, 1, 0.94])
    out = os.path.join(FIG_DIR, "fig8_final_aggregate.png")
    plt.savefig(out, dpi=130, bbox_inches='tight')
    plt.close()
    print(f"Saved: {out}")


if __name__ == "__main__":
    os.makedirs(FIG_DIR, exist_ok=True)
    fig_final_aggregate()
