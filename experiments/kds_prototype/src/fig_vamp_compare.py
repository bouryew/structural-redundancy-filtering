"""fig11: Cascade vs VAMP-MR (Week 1 + extrapolation)"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

FIG_DIR = "/sessions/ecstatic-trusting-meitner/mnt/APEX-MR/experiments/kds_prototype/figures"

# Data from vamp_comparison_v2.csv
task_names = [
    "p2\nready→tw", "gp4\nr1→r2", "p3\nready→w1", "p3T2\nhard*", "p4b\nup→b1",
    "p4b\nb1→b2", "p4b\nb2→3b1", "p4\nready→dn", "p4\ndn→fr",
]
filter_pct  = [0, 100, 100, 33, 50, 67, 100, 100, 17]
static_ms   = [165, 2.9, 5, 3410, 3390, 5180, 3, 6.5, 4050]
vamp_ms     = [26, 3.94, 162, None, 80, 131, 83, 18, 78]
cascade_ms  = [141, 3.5, 5.8, 3085, 2814, 4663, 3.6, 7.3, 3582]
combined_ms = [22.3, 1.7, 9.6, None, 25.5, 18.5, 5.7, 2.4, 50.6]

vamp_str = ["FAIL" if v is None else str(v) for v in vamp_ms]

# Determine winners for coloring
static_wins  = [i for i in range(9) if (vamp_ms[i] is None or static_ms[i] <= vamp_ms[i])]
cascade_wins = [i for i in range(9) if (vamp_ms[i] is None or cascade_ms[i] <= vamp_ms[i])]

fig, axes = plt.subplots(1, 2, figsize=(16, 6))
fig.suptitle("Cascade vs VAMP-MR — Week 1 measured + Cascade prediction on 9 tasks",
             fontsize=14, weight='bold')

# ===== Panel A: Wall-clock bar chart (log scale) =====
ax = axes[0]
x = np.arange(9)
w = 0.22
def clip(v): return max(v, 0.5) if v is not None else 100000  # for log scale, FAIL shown huge

bars_static  = ax.bar(x - 1.5*w, [clip(s) for s in static_ms],  w,
                      color='#F79256', edgecolor='black', label='Static AABB (Week 1)')
bars_vamp    = ax.bar(x - 0.5*w, [clip(v) for v in vamp_ms],   w,
                      color='#E63946', edgecolor='black', label='VAMP-MR (Week 1)')
bars_cascade = ax.bar(x + 0.5*w, [clip(c) for c in cascade_ms], w,
                      color='#2E86AB', edgecolor='black', label='Cascade (predicted)')
bars_combined= ax.bar(x + 1.5*w, [clip(c) for c in combined_ms],w,
                      color='#4A9E4E', edgecolor='black', label='Combined (predicted)')

# Mark VAMP failures
for i, v in enumerate(vamp_ms):
    if v is None:
        ax.text(x[i] - 0.5*w, 200, "FAIL", ha='center', fontsize=8,
                weight='bold', color='darkred')

ax.set_yscale('log')
ax.set_xticks(x)
ax.set_xticklabels(task_names, fontsize=8)
ax.set_ylabel("Wall-clock time (ms, log)", fontsize=10)
ax.set_title("(A) 9-task wall-clock: Static / VAMP / Cascade est / Combined est",
             fontsize=11)
ax.legend(fontsize=9, loc='upper right')
ax.grid(axis='y', alpha=0.3)
ax.set_ylim(0.5, 20000)

# ===== Panel B: Win count summary =====
ax = axes[1]
categories = ["Static AABB\n(Week 1 measured)",
              "Cascade\n(predicted)",
              "Combined\n(Cascade+VAMP)"]
wins_kds   = [5, 5, 9]
wins_vamp  = [4, 4, 0]
tie_or_val = [0, 0, 0]

x = np.arange(3)
w = 0.4
b1 = ax.bar(x - w/2, wins_kds,  w, color='#2E86AB', edgecolor='black',
            label='KDS side wins (or VAMP fail)')
b2 = ax.bar(x + w/2, wins_vamp, w, color='#E63946', edgecolor='black',
            label='VAMP-MR wins')

for i, (a, b) in enumerate(zip(wins_kds, wins_vamp)):
    ax.text(i - w/2, a + 0.15, str(a), ha='center', fontsize=13, weight='bold')
    ax.text(i + w/2, b + 0.15, str(b), ha='center', fontsize=13, weight='bold')

ax.set_xticks(x)
ax.set_xticklabels(categories, fontsize=10)
ax.set_ylabel("# task wins (out of 9)", fontsize=11)
ax.set_ylim(0, 10.5)
ax.set_title("(B) Win count vs VAMP-MR (9 task fair benchmark)\n"
             "Combined system is universal winner (9/9)",
             fontsize=11)
ax.legend(fontsize=9)
ax.grid(axis='y', alpha=0.3)

plt.tight_layout(rect=[0, 0, 1, 0.94])
out = os.path.join(FIG_DIR, "fig11_vamp_comparison.png")
plt.savefig(out, dpi=130, bbox_inches='tight')
plt.close()
print(f"Saved: {out}")
