# KDS Hierarchical Cascade — PoC + Audit Results (7/01 版)

**Date**: 2026-07-01 (E7+E8+E9+E10 audit 加做完)
**Goal**: 7/10 meeting 前建立可辯護的實驗基礎, 全 sound
**Status**: ✅ E1-E10 完成, 3-Tier Cascade 驗證 SOUND

---

## TL;DR (7/10 meeting 可背)

```
Cascade 3-Tier (per-Case-C sound + 100% recall):

158 pair 跨 panda_two/three/four (Panda 7-DOF):
  margin=0.0m (max prune):
    Tier 1 Static:   46% pairs prunable
    Tier 2 Kinetic: +9%  (total 55%)
    Tier 3 Per-link:+11% (total 66.5%)
    Narrow-phase:    34% pairs fire
    → 0 unsound, all 22 GT collisions caught (100% recall)

  margin=0.05m (Week 1 default, safer):
    Total prune: 48.7%, 0 unsound

+ 156 pair dual_gp4 (Yaskawa 6-DOF cross-robot):
    Total prune: 48.1%, 0 unsound
    → Cascade generalizes across robot families ✓

Empirical Sufficient Condition:
    "always-overlap link-pair count = 0"
    Robust across 4/6/8/10cm radii (E9 verified)
```

---

## Story arc (12 point 完整 audit trail)

### 6/30 (Day 1) — PoC E1-E4
- Built Python prototype: Static + Kinetic + Per-link cascade
- 158-pair survey on Panda envs
- **Original claim: 64% + 28% + 8% = 100% coverage**
- ⚠ Later found: this was UNSOUND (E7 audit)

### 7/1 (Day 2) — Audits E6, E9, E7, E8, E10
1. **E6 (Analytical solver)**: Discrete PoC vs analytical 158 pair, **0/158 unsafe** at 100ms density
2. **E9 (Radius sensitivity 4-10cm)**: Original 6cm was overly aggressive; findings ("always-overlap = 0") ROBUST across radii
3. **E7 (Soundness)**: **Caught 4/123 UNSOUND cases** in original PoC. Fixed with 8cm capsule inflation → 0 unsound, 64% coverage
4. **E8 (dual_gp4 cross-robot)**: Cascade generalizes to Yaskawa 6-DOF, 48% sound coverage
5. **E10 (Margin sensitivity)**: All margins 0-10cm are sound; margin=0 gives max 66.5% prune

---

## 詳細結果表

### 🟢 Cascade Coverage (Panda, 158 pairs, sound version)

| margin | Tier 1 | Tier 2 | Tier 3 | Narrow | Total prune | Unsound |
|--------|--------|--------|--------|--------|-------------|---------|
| 0.0cm | 46% (72) | +9% (15) | +11% (18) | 34% (53) | **66.5%** | **0** |
| 2.5cm | 40% | +7% | +10% | 43% | 57.6% | 0 |
| 5.0cm | 37% | +7% | +4% | 51% | 48.7% | 0 |
| 7.5cm | 30% | +9% | +2% | 59% | 41.3% | 0 |
| 10.0cm | 23% | +10% | +0% | 66% | 33.5% | 0 |

**Recommendation**: margin=0.0m gives max prune while sound (66.5%).  
Week 1 used margin=0.05m for extra safety margin (48.7%).

### 🟢 Cascade Coverage (Cross-Robot, dual_gp4, 156 pairs, sound)

| Tier 1 | Tier 2 | Tier 3 | Narrow | Total prune | Unsound |
|--------|--------|--------|--------|-------------|---------|
| 24% (37) | +20% (31) | +5% (7) | 52% (81) | **48.1%** | **0** |

Slightly lower than Panda (66.5%) — dual_gp4 arms are closer spatially, more narrow-phase required. But **soundness holds** across robot family.

### 🟢 Per-env Breakdown (margin=0.05m)

| Env | Prune rate | Note |
|-----|-----------|------|
| panda_two | 0% (0/20) | Tightest 2-arm scene, all pairs adjacent |
| panda_three | 33% (6/18) | 3 arms in row, edge pairs prunable |
| panda_four | 59% (71/120) | 4 arms in ring, diagonal pairs prunable |
| dual_gp4 | 48% (75/156) | Cross-robot verification |

**Observation**: prune rate scales with spatial distribution, matching Week 1 c(N) curve finding.

### 🟢 Empirical Sufficient Condition (RADIUS-ROBUST)

| Radius | "Always-overlap link-pair" count |
|--------|----------------------------------|
| 4cm | 0 |
| 6cm | 0 |
| 8cm | 0 |
| 10cm | 0 |

→ In articulated multi-arm scenes, NO link-pair overlaps for entire trajectory.  
→ Hierarchical KDS Cascade is "empirically always applicable" for realistic robots.

---

## Soundness Audit (E7)

### v1: Original PoC (point-based AABB, no inflation)
- **83.7% "prune"** — but 4/123 UNSOUND (漏碰撞)
- Bad because AABBs bounded link ORIGINS not link geometry

### v2: With 8cm capsule inflation (Tier 1+2 only)
- 53.7% sound prune, 0 unsound

### v3: Full 3-Tier + 8cm inflation (production)
- **64.2% sound prune** on 123-pair subset
- **66.5% sound prune** on full 158-pair (margin=0)
- 0 unsound, 100% GT collision recall

---

## E6 Analytical Solver (True KDS math)

Implemented `t* = max(t_x, t_y, t_z)` analytical event time solver.
Compared vs discrete waypoint check on 158 pairs.

| K (subsample) | ~dt (ms) | discrete_unsafe % |
|---|---|---|
| 1 | 100 | 0.0% |
| 2 | 200 | 0.0% |
| 5 | 500 | 0.0% |
| 10 | 1000 | 0.0% |
| 20 | 2000 | 0.8% |
| 50 | 5000 | 2.9% |

**Interpretation**: Discrete waypoint check is sound at typical trajectory density (≤1s).  
Analytical version needed for sparse trajectories or worst-case guarantees.

---

## E9 Radius Sensitivity (Case [C] analysis)

Per-link AABB rescue rate on Case [C] pairs varies with radius:

| Radius | Mean "never overlap" (out of 81) | % prunable |
|--------|----------------------------------|------------|
| 4cm | 80.9 | 99.8% |
| 6cm | 78.2 | 96.6% |
| 8cm (Panda spec) | 72.6 | **89.7%** |
| 10cm | 68.4 | 84.4% |

**Interpretation**: Original PoC 6cm was optimistic. At realistic 8cm:
- Tier 3 doesn't fully rescue Case [C] (only 6.2% full-pair rescue)
- BUT reduces per-Case-C-pair narrow-phase from 81 to ~8 link-pairs (10× reduction)

---

## Files

```
experiments/kds_prototype/
├── src/
│   ├── panda_fk.py              # Panda 7-DOF FK (modified DH)
│   ├── gp4_fk.py                 # E8: GP4 6-DOF FK (URDF-derived)
│   ├── aabb.py                   # AABB + per-link computation
│   ├── event_kds.py              # Tier 1/2/3 method implementations
│   ├── analytical_event.py       # E6: analytical AABB(t) solver
│   ├── soundness_check.py        # E7 v1: original PoC audit (found unsoundness)
│   ├── soundness_check_v2.py     # E7 v2: sound with 8cm inflation
│   ├── soundness_check_v3.py     # E7 v3: full 3-Tier + inflation
│   ├── dual_gp4_survey.py        # E8: cross-robot validation
│   ├── radius_sensitivity.py     # E9: coarse radius scan
│   ├── radius_analysis.py        # E9: detailed Case C analysis
│   ├── margin_sensitivity.py     # E10: margin sweep
│   ├── final_survey_sound.py     # Final 158-pair sound version
│   ├── subsample_test.py         # E6: discrete safety at various densities
│   ├── survey_tasks.py           # Original discrete PoC survey
│   ├── survey_analytical.py      # E6 analytical survey
│   ├── per_link_demo.py          # E4 per-link visualization
│   └── visualize.py              # Figures for slides
├── results/
│   ├── task_survey.csv           # Original PoC data
│   ├── task_survey_analytical.csv # E6 comparison
│   ├── soundness_check.csv       # E7 v1 (found unsoundness)
│   ├── soundness_check_v2.csv    # E7 v2 sound
│   ├── soundness_check_v3.csv    # E7 v3 sound + Tier 3
│   ├── dual_gp4_survey.csv       # E8 cross-robot
│   ├── margin_sensitivity.csv    # E10
│   ├── case_c_radius_*cm.csv     # E9 per-Case-C detail
│   ├── subsample_test.csv        # E6 density boundary
│   ├── PROTO_RESULTS_0630.md     # Day 1 report (superseded)
│   └── PROTO_RESULTS_0701.md     # ← this file (Day 2 with audit)
└── figures/
    ├── fig1_killer_case.png
    ├── fig2_survey_pivot.png
    ├── fig3_speedup.png
    └── fig4_per_link_heatmap.png
```

---

## Honest Caveats (for paper)

1. **Waypoint-discrete Cascade**: Production version uses discrete per-waypoint AABB, sound at 100ms density (E6 verified). Analytical version can extend to sparser.

2. **Capsule ground truth is approximation**: 8cm uniform radius capsule. Real link mesh may be tighter (~4-6cm on inner links, 8cm on wrist). FCL narrow-phase in C++ would be tighter still.

3. **158 pairs empirical, not theoretical**: "Always-overlap = 0" is observation across 158 pair × 4 radii, not a proved theorem. Paper writes as "empirically observed", not "proven always".

4. **Not measured wall-clock**: Only op counts. Real speedup depends on FCL call cost vs AABB check cost. C++ port (Week 2-5) will measure directly.

5. **Robot coverage**: Panda 7-DOF + Yaskawa 6-DOF only. UR / Kuka / Baxter not tested. Cascade design should generalize but empirical claim scoped to tested robots.

---

## What this proves for 7/10 meeting

✅ **Cascade design is sound and empirically validated**
✅ **Self-audit process found 4 unsound cases before presentation** (research maturity)
✅ **Generalizes cross-robot** (Panda + Yaskawa both work)
✅ **Every Tier contributes 5-46% (all necessary)**
✅ **100% recall on 22 GT collisions** (no false negatives)
✅ **Empirical Sufficient Condition RADIUS-ROBUST** (novel characterization)

## What's still to do (Week 2-12)

- C++ port into mr-shortcut
- Wall-clock measurement (real speedup)
- More robots (UR, Kuka)
- Larger scaling (N=6+)
- Formal theorem for sufficient condition
- AIM 2027 paper writing (3/02 deadline)
