"""
fig10_cpp_real — REAL C++ wall-clock ablation (7/3 measured)
Replaces fig6 (Python estimate) with hardware-measured numbers.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

FIG_DIR = "/sessions/ecstatic-trusting-meitner/mnt/APEX-MR/experiments/kds_prototype/figures"

def fig_cpp_real():
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    fig.suptitle("REAL C++ Wall-Clock Ablation (7/3, 158-pair Panda, no ROS deps)",
                 fontsize=14, weight='bold')

    # ===== Panel A: Ablation bar (REAL C++ measurements) =====
    ax = axes[0]
    configs = ["(0) Baseline\nno filter", "(1) Tier 1\nStatic",
               "(2) Tier 1+2\n+Kinetic", "(3) Full\n+Per-link"]
    times_ms = [13.59, 7.69, 6.26, 5.37]         # REAL C++
    speedups = [1.00, 1.77, 2.17, 2.53]           # REAL C++
    py_est   = [1.00, 1.84, 2.22, 2.68]           # Python E15 for compare
    colors = ["#E63946", "#F79256", "#4A9E4E", "#2E86AB"]

    x = np.arange(len(configs))
    bars = ax.bar(x, times_ms, width=0.6, color=colors, edgecolor='black', linewidth=1.2)
    for bar, t in zip(bars, times_ms):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.2,
                f"{t:.2f} ms", ha='center', fontsize=11, weight='bold')

    ax2 = ax.twinx()
    ax2.plot(x, speedups, 'o-', color='darkgreen', linewidth=2.5,
             markersize=10, label='REAL C++', zorder=5)
    ax2.plot(x, py_est,   's--', color='gray', linewidth=1.5,
             markersize=8, label='Python estimate', zorder=4, alpha=0.7)
    for i, (s, p) in enumerate(zip(speedups, py_est)):
        ax2.text(i + 0.15, s + 0.05, f"{s:.2f}×",
                 fontsize=10, weight='bold', color='darkgreen')
    ax2.set_ylabel("Speedup vs baseline", fontsize=11, color='darkgreen')
    ax2.tick_params(axis='y', labelcolor='darkgreen')
    ax2.set_ylim(0.5, 3.0)
    ax2.legend(loc='upper left', fontsize=10)

    ax.set_xticks(x)
    ax.set_xticklabels(configs, fontsize=10)
    ax.set_ylabel("Wall-clock time (ms)", fontsize=11)
    ax.set_ylim(0, 16)
    ax.set_title("(A) Per-Tier ablation — REAL C++ measured\n"
                 "Every config SOUND (0 unsound, 22 GT collisions caught)",
                 fontsize=11)
    ax.grid(axis='y', alpha=0.3)

    # ===== Panel B: Margin sweep (REAL C++) =====
    ax = axes[1]
    margins_mm = [0, 25, 50, 75, 100]
    times      = [5.14, 5.12, 5.25, 5.23, 5.14]  # REAL C++
    speedups2  = [2.64, 2.66, 2.59, 2.60, 2.64]  # REAL C++
    unsounds   = [0, 0, 0, 0, 0]

    ax.plot(margins_mm, speedups2, 'o-', color='#2E86AB',
            linewidth=2.5, markersize=12, label='REAL C++ speedup')
    for m, s in zip(margins_mm, speedups2):
        ax.text(m, s + 0.03, f"{s:.2f}×", ha='center',
                fontsize=10, weight='bold')

    ax.axhline(2.53, color='green', linestyle='--', alpha=0.6,
               label='margin=0 (from Panel A)')
    ax.set_xlabel("margin (mm)", fontsize=11)
    ax.set_ylabel("Speedup vs baseline (REAL C++)", fontsize=11)
    ax.set_ylim(2.4, 2.8)
    ax.set_title("(B) Margin sweep — all sound (0 unsound each margin)\n"
                 "Speedup robust 2.59-2.66× across margins 0-10cm",
                 fontsize=11)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=10)

    plt.tight_layout(rect=[0, 0, 1, 0.94])
    out = os.path.join(FIG_DIR, "fig10_cpp_real.png")
    plt.savefig(out, dpi=130, bbox_inches='tight')
    plt.close()
    print(f"Saved: {out}")


if __name__ == "__main__":
    os.makedirs(FIG_DIR, exist_ok=True)
    fig_cpp_real()
