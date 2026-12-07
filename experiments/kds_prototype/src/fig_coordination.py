"""fig12: Coordination-Aware KDS PoC (F 方向 hack demo)"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RESULTS = "/sessions/ecstatic-trusting-meitner/mnt/APEX-MR/experiments/kds_prototype/results"
FIG_DIR = "/sessions/ecstatic-trusting-meitner/mnt/APEX-MR/experiments/kds_prototype/figures"

df = pd.read_csv(os.path.join(RESULTS, "coordination_kds.csv"))
df_O = df[df['mode'] == 'O']

fig, axes = plt.subplots(1, 3, figsize=(16, 5))
fig.suptitle("Coordination-Aware KDS PoC (F direction — hack demo on Panda pairs)",
             fontsize=14, weight='bold')

# ==== Panel A: Mode 分佈 ====
ax = axes[0]
mode_names = {'S': 'Sequential\n明確 leader', 'O': 'Overlap\n必須加 edge', 'I': 'Independent\nnear-miss'}
counts = [(df['mode']==m).sum() for m in ['S','O','I']]
colors = ['#4A9E4E', '#E63946', '#65A9C7']
bars = ax.bar([mode_names[m] for m in ['S','O','I']], counts, color=colors,
              edgecolor='black', linewidth=1.5)
for bar, c in zip(bars, counts):
    pct = 100*c/len(df)
    ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.5,
            f"{c} ({pct:.0f}%)", ha='center', fontsize=12, weight='bold')
ax.set_ylabel("# pair (Tier 1 pass)", fontsize=12)
ax.set_ylim(0, max(counts)*1.25)
ax.set_title(f"(A) Coordination mode 分佈 ({len(df)} pair)", fontsize=12)
ax.grid(axis='y', alpha=0.3)

# ==== Panel B: Naive vs KDS wait time (Mode O 專項) ====
ax = axes[1]
if len(df_O):
    naive_tot = df_O['naive_wait'].sum()
    kds_tot   = df_O['kds_wait'].sum()
    savings   = naive_tot - kds_tot
    pct_saved = 100*savings/max(naive_tot,1e-6)
    bars = ax.bar(['Naive baseline\n(always A→B)', 'Coord-KDS\n(選最短 wait)'],
                  [naive_tot, kds_tot], color=['#F79256', '#2E86AB'],
                  edgecolor='black', linewidth=1.5)
    for bar, v in zip(bars, [naive_tot, kds_tot]):
        ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+2,
                f"{v:.1f} s", ha='center', fontsize=12, weight='bold')
    # savings arrow
    ax.annotate(f"−{savings:.1f} s\n({pct_saved:.1f}% saved)",
                xy=(1, kds_tot), xytext=(0.5, (naive_tot+kds_tot)/2),
                fontsize=13, weight='bold', color='darkgreen', ha='center',
                arrowprops=dict(arrowstyle='->', color='darkgreen', lw=2))
    ax.set_ylabel("Total wait time (s)", fontsize=12)
    ax.set_title(f"(B) Mode O wait time — Naive vs Coord-KDS\n({len(df_O)} pair)",
                 fontsize=12)
    ax.grid(axis='y', alpha=0.3)

# ==== Panel C: Direction flip ratio ====
ax = axes[2]
if len(df_O):
    A_lead = (df_O['leader']=='A').sum()
    B_lead = (df_O['leader']=='B').sum()
    flip_pct = 100 * B_lead / len(df_O)
    bars = ax.bar(['Naive baseline\n(強制 A→B)', 'Coord-KDS\n(A 領)', 'Coord-KDS\n(B 領, 翻方向)'],
                  [len(df_O), A_lead, B_lead],
                  color=['#F79256', '#4A9E4E', '#E63946'],
                  edgecolor='black', linewidth=1.5)
    for bar, v in zip(bars, [len(df_O), A_lead, B_lead]):
        ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.3,
                f"{v}", ha='center', fontsize=13, weight='bold')
    ax.set_ylabel("# pair", fontsize=12)
    ax.set_title(f"(C) Coord-KDS 翻轉方向: {flip_pct:.0f}% pair\nNaive 錯了一半",
                 fontsize=12)
    ax.grid(axis='y', alpha=0.3)

plt.tight_layout(rect=[0, 0, 1, 0.94])
out = os.path.join(FIG_DIR, "fig12_coordination_kds.png")
plt.savefig(out, dpi=130, bbox_inches='tight')
plt.close()
print(f"Saved: {out}")
