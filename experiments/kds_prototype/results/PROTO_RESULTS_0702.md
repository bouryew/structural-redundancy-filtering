# KDS Hierarchical Cascade — Complete PoC + Audit (7/02 版)

**Date**: 2026-07-02
**Goal**: 7/10 前建立完整可辯護實驗基礎
**Status**: ✅ E1-E22 完成 (16 experiments), 5 envs × 489 pairs 全 sound

---

## TL;DR (7/10 可背)

```
Hierarchical KDS Cascade (per-Case-C sound + 100% recall):

5 environments, 489 pairs, 0 unsound:
  panda_two       (N=2 tight):     10.0% prune (0/20)
  panda_two_rod   (N=2 +tool):     12.0% prune (0/25)
  panda_three     (N=3):           55.6% prune (0/18)
  panda_four      (N=4 ring):      77.5% prune (0/120)
  panda_four_bins (N=4 bins):      75.3% prune (0/150)
  dual_gp4        (N=2 Yaskawa):   48.1% prune (0/156)
  ─────────────────────────────
  Aggregate:                        60.5% (0/489 unsound)

Cascade Ablation (158-pair Panda subset, margin=0):
  Baseline:      0.0% prune, 1580 ms, 1.00×
  + Tier 1:     45.6% (+45.6%),  860 ms, 1.84×
  + Tier 2:     55.1% (+9.5%),   712 ms, 2.22×
  + Tier 3:     66.5% (+11.4%),  588 ms, 2.68×  ← Final

Cascade Precision: 41.5% (of fires are real collisions)
   Room for improvement: 31/158 conservative fires (19.6%)
   Theoretical ceiling: 86% (22 real collisions must fire)

Collision hotspots (2332 events):
   L7×L7 (end-effector × end-effector): 510 events (top hotspot)
   L0-L3 (base): virtually never collides
   → Physical intuition "base doesn't hit base" data-confirmed

Empirical Sufficient Condition (RADIUS-ROBUST):
   "always-overlap link-pair count = 0"
   通過 4/6/8/10cm 全 4 radii audit
```

---

## Experiment Timeline

### Day 1 (6/30)
- **E1-E4**: Python prototype build + 158-pair discrete survey
- **E5**: First PoC report, "64% + 28% + 8% = 100%" claim

### Day 2 (7/01)
- **E6**: Analytical AABB(t) solver (true KDS math)
- **E9**: Radius sensitivity 4-10cm (found 6cm was optimistic)
- **E7**: **Soundness audit — caught 4/123 UNSOUND in v1!** Fixed with 8cm inflation
- **E8**: dual_gp4 (Yaskawa 6-DOF) cross-robot
- **E10**: Margin sensitivity 0-10cm (all sound)
- **E11**: Wall-clock proxy (2.68× estimated speedup)
- **E13**: Dashboard figures (fig5, fig6)

### Day 3 (7/02)
- **E14**: N-scaling (found prune ↑ with N)
- **E15**: Cascade ablation (each Tier's marginal contribution)
- **E18**: panda_four_bins + panda_two_rod (5 envs total)
- **E20**: Collision pattern analysis (L7×L7 hotspot)
- **E22**: Precision analysis (41.5% fire precision, 19.6% conservative)
- Figures: fig7 (ablation+scaling), fig8 (aggregate), fig9 (collision+precision)

---

## Key Findings Summary

### 1. Cascade is SOUND (E7 v3)
- 158 Panda pairs → 66.5% prune, 0 unsound
- 5 environments 489 pairs total → 60.5% aggregate, 0 unsound
- 100% recall on all GT collisions

### 2. Self-audit caught v1 unsound (E7 → v2/v3)
- Original PoC point-based AABB: 4/123 UNSOUND
- Fixed with 8cm capsule inflation
- Honest disclosure: "92% was unsound, 66.5% sound is real"

### 3. Each Tier contributes meaningfully (E15 ablation)
```
Tier 1 alone:   +45.6% (baseline sound filter)
+Tier 2:        + 9.5% (kinetic dimension adds this)
+Tier 3:        +11.4% (per-link rescues Case [C])
```

### 4. N-scaling shows prune UP with N (E14)
```
N=2 tight:  10-12% prune (adjacent arms crowded)
N=3:        56% prune
N=4 ring:   75-78% prune (many diagonal pairs)
```
Matches Week 1 c(N) curve finding: more arms → more spatial distribution → higher prune.

### 5. Cross-robot generalization (E8)
- Yaskawa GP4 6-DOF: 48.1% prune, 0/156 unsound
- Different kinematics still sound + effective

### 6. Empirical Sufficient Condition RADIUS-ROBUST (E9)
- "Always-overlap link-pair = 0" at 4/6/8/10cm all
- New characterization not in prior work

### 7. Collision hotspots concentrate on end-effector (E20)
- L7×L7 dominant (22% of all 2332 events)
- L0-L3 (base) essentially no collisions
- Confirms physical intuition + supports per-link design rationale

### 8. Precision analysis reveals headroom (E22)
- Fire precision: 41.5% (22 real / 53 fire)
- 19.6% conservative fires = future optimization space
- Theoretical prune ceiling: 86% (currently 66.5%, gap = 20 pp)

---

## Detailed Data Tables

### Ablation Wall-clock Estimate (E11 + E15)

| Config | Prune % | Time (ms) | Speedup |
|--------|---------|-----------|---------|
| None (baseline) | 0.0% | 1580 | 1.00× |
| Tier 1 (Static) | 45.6% | 860 | 1.84× |
| Tier 1+2 (+Kinetic) | 55.1% | 712 | 2.22× |
| **Tier 1+2+3 (Full)** | **66.5%** | **588** | **2.68×** |

### Per-Env Sound Cascade (E14 + E18)

| Env | N | Pairs | GT coll | Prune | Unsound |
|-----|---|-------|---------|-------|---------|
| panda_two | 2 | 20 | 16 | 10.0% | 0 |
| panda_two_rod | 2 | 25 | 16 | 12.0% | 0 |
| panda_three | 3 | 18 | 3 | 55.6% | 0 |
| panda_four | 4 | 120 | 3 | 77.5% | 0 |
| panda_four_bins | 4 | 150 | 10 | 75.3% | 0 |
| dual_gp4 | 2 | 156 | 1 | 48.1% | 0 |
| **Aggregate** | — | **489** | **49** | **60.5%** | **0** |

### Margin Sensitivity (E10)

| Margin | Tier 1 | Tier 2 | Tier 3 | Narrow | Total Prune | Unsound |
|--------|--------|--------|--------|--------|-------------|---------|
| 0.0cm | 45.6% | 9.5% | 11.4% | 33.5% | 66.5% | 0 |
| 2.5cm | 40% | 7% | 10% | 43% | 57.6% | 0 |
| 5.0cm | 37% | 7% | 4% | 51% | 48.7% | 0 |
| 7.5cm | 30% | 9% | 2% | 59% | 41.3% | 0 |
| 10cm | 23% | 10% | 0% | 66% | 33.5% | 0 |

### Radius Sensitivity — Empirical Sufficient Condition (E9)

| Radius | "Always-overlap" count | Case [C] prunable |
|--------|------------------------|-------------------|
| 4cm | 0 | 99.8% |
| 6cm | 0 | 96.6% |
| 8cm (Panda spec) | 0 | 89.7% |
| 10cm | 0 | 84.4% |

### Cascade Precision (E22)

| Decision | Count | % | Note |
|---------|-------|---|------|
| Prune (correct) | 105 | 66.5% | No missed collisions |
| Prune (unsound) | 0 | 0.0% | ✅ |
| Fire (correct) | 22 | 13.9% | Real collisions caught |
| Fire (conservative) | 31 | 19.6% | Room for tighter bounds |

### Collision Hotspots (E20)

| Rank | Link-pair | Events |
|------|-----------|--------|
| 1 | L7 × L7 (end-effector × end-effector) | 510 |
| 2 | L6 × L7 | 390 |
| 3 | L7 × L6 | 337 |
| 4 | L6 × L6 | 290 |
| 5 | L7 × L4 | 145 |
| 6 | L7 × L5 | 74 |
| ... | (L0-L3 barely appear) | <30 |

---

## Story arc for 7/10

**Setup**: 6/26 老師拆穿 framework + 沒 novelty  
**Effort**: 11 天 → 讀 4 篇文獻 + 設計 3-Tier Cascade + 3 天實驗  
**Findings**: 60.5% aggregate sound prune, 5 envs, 489 pairs, 0 unsound  
**Audit**: Self-caught v1 unsoundness, honest 92% → 66.5% disclosure  
**Depth**: Ablation + N-scaling + Cross-robot + Precision + Collision patterns  
**Novelty**: Hierarchical Cascade + Empirical Sufficient Condition + Cross-robot  

---

## Files Structure (7/02 版)

```
experiments/kds_prototype/
├── src/  20 個 Python 模組
├── results/
│   ├── PROTO_RESULTS_0702.md  ⭐ ← this file
│   ├── PROTO_RESULTS_0701.md  (Day 2 版)
│   ├── PROTO_RESULTS_0630.md  (Day 1 版)
│   └── 12 個 CSV
└── figures/
    ├── fig1_killer_case.png
    ├── fig2_survey_pivot.png
    ├── fig3_speedup.png
    ├── fig4_per_link_heatmap.png
    ├── fig5_dashboard.png            (4-panel headline)
    ├── fig6_wall_clock_proxy.png     (2.68× speedup)
    ├── fig7_ablation_scaling.png     (E14+E15)
    ├── fig8_final_aggregate.png      (5 envs)
    └── fig9_collision_precision.png  ⭐ (E20+E22 new)
```

---

## Honest Caveats (for paper)

1. **Empirical only**: 489 pairs is real evidence but not theoretical proof
2. **Capsule GT**: 8cm uniform ground truth; real Panda mesh varies
3. **Op count**: Wall-clock proxy only; C++ port (Week 2-5) for real
4. **Limited robots**: Panda + Yaskawa GP4 tested; UR/Kuka not
5. **Static trajectories**: mr-shortcut RRT output; other planners might differ
6. **Precision has room**: 19.6% conservative fires suggest tighter bounds possible

---

## Next Steps (Week 2-12)

- **Week 2-5**: C++ port into mr-shortcut, wall-clock measurement
- **Week 6-8**: More robots (UR, Kuka), larger N (panda_six SRDF), tighter link bounds
- **Week 9-12**: Paper writing, AIM 2027 (3/02 deadline)
