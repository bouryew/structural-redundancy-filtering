#!/usr/bin/env python3
"""
Generate figures for §4 Experiments:
  fig_scaling.png     · N vs CD reduction % with error bars (from scaling_v2.csv)
  fig_fcl_reduction.png · Per-task FCL reduction bar chart (11 APEX-MR LEGO tasks)

Run from WSL / Linux:
  python3 plot_figures.py
Outputs: /mnt/d/APEX-MR/paper/figs/*.png
"""
import csv
import os
from pathlib import Path

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
except ImportError:
    print("Install matplotlib: pip3 install matplotlib numpy")
    exit(1)

OUT_DIR = Path("/mnt/d/APEX-MR/paper/figs")
OUT_DIR.mkdir(parents=True, exist_ok=True)
SCALING_CSV = "/tmp/scaling_v2.csv"

# =========================================================
# Figure 1 · Scaling (N vs CD reduction % with error bars)
# =========================================================

def plot_scaling():
    data = {}  # N -> list of CD reduction%
    t1_data = {}  # N -> list of T1%
    with open(SCALING_CSV) as f:
        reader = csv.DictReader(f)
        for row in reader:
            N = int(row["N"])
            data.setdefault(N, []).append(float(row["cd_reduction_pct"]))
            t1_data.setdefault(N, []).append(float(row["t1_prune_pct"]))

    Ns = sorted(data.keys())
    means = [np.mean(data[N]) for N in Ns]
    stds = [np.std(data[N]) for N in Ns]
    t1_means = [np.mean(t1_data[N]) for N in Ns]
    t1_stds = [np.std(t1_data[N]) for N in Ns]

    fig, ax = plt.subplots(figsize=(5.5, 3.5))
    ax.errorbar(Ns, means, yerr=stds, marker="o", linewidth=2, capsize=4,
                color="#1f77b4", label="Total CD-call reduction")
    ax.errorbar(Ns, t1_means, yerr=t1_stds, marker="s", linewidth=2, capsize=4,
                color="#ff7f0e", linestyle="--", label="Tier 1 prune rate")

    ax.set_xlabel("Number of arms N", fontsize=11)
    ax.set_ylabel("Reduction (%)", fontsize=11)
    ax.set_title("Filter effectiveness scales to $N=16$ arms", fontsize=11)
    ax.set_xticks(Ns)
    ax.set_ylim(0, 100)
    ax.grid(alpha=0.3)
    ax.legend(loc="lower left", fontsize=9)
    plt.tight_layout()
    out = OUT_DIR / "fig_scaling.png"
    plt.savefig(out, dpi=200)
    print(f"Saved {out}")
    plt.close()


# =========================================================
# Figure 2 · Per-task FCL reduction bar chart (APEX-MR 11)
# =========================================================

APEX_DATA = [
    # (task, speedup, fcl_reduction%) — segment-based cascade
    ("cliff",          5.24, 76.9),
    ("stairs_rot.",    5.00, 73.2),
    ("bridge",         4.49, 71.1),
    ("faucet",         4.26, 70.7),
    ("vessel",         3.07, 66.7),
    ("R",              7.34, 75.8),
    ("S",              3.68, 74.2),
    ("big_chair",      None, 83.9),  # baseline TIMEOUT; filter completes with 83.9% FCL red.
    ("fish_high",      4.88, 70.8),
    ("guitar",         5.89, 78.1),
    ("rss",            4.06, 70.8),
]

def plot_fcl_reduction():
    fig, ax = plt.subplots(figsize=(6.5, 3.5))

    names = [t for t, _, _ in APEX_DATA]
    reds  = [r if r is not None else 0 for _, _, r in APEX_DATA]

    x = np.arange(len(names))
    width = 0.6
    bars = ax.bar(x, reds, width, color="#2ca02c", alpha=0.85, edgecolor="black", linewidth=0.5)
    for i, (_, s, r) in enumerate(APEX_DATA):
        if s is None and r is not None:
            # Baseline TIMEOUT: filter still completed with FCL reduction, highlight
            ax.text(x[i], r + 1.5, "baseline\nTIMEOUT", ha="center", va="bottom",
                    fontsize=7, color="darkred", fontweight="bold")
            bars[i].set_color("#d62728")
            bars[i].set_alpha(0.6)
        elif s is not None:
            ax.text(x[i], r + 1.5, f"{s:.2f}x", ha="center", va="bottom", fontsize=8)

    ax.axhline(np.mean([r for _, s, r in APEX_DATA if r is not None and s is not None]), color="gray",
               linestyle=":", linewidth=1, label="Mean 73.2%")
    ax.set_xticks(x)
    ax.set_xticklabels(names, rotation=35, ha="right", fontsize=8)
    ax.set_ylabel("FCL call reduction (%)", fontsize=11)
    ax.set_ylim(0, 100)
    ax.set_title("APEX-MR LEGO: FCL call reduction + wall-clock speedup (above bars)",
                 fontsize=10)
    ax.grid(axis="y", alpha=0.3)
    ax.legend(loc="lower right", fontsize=9)
    plt.tight_layout()
    out = OUT_DIR / "fig_fcl_reduction.png"
    plt.savefig(out, dpi=200)
    print(f"Saved {out}")
    plt.close()


if __name__ == "__main__":
    plt.rcParams["text.usetex"] = False  # Avoid LaTeX dep
    try:
        plot_scaling()
    except Exception as e:
        print(f"Scaling plot failed: {e}")
    try:
        plot_fcl_reduction()
    except Exception as e:
        print(f"FCL plot failed: {e}")
    print("Done.")
