# 實驗數據核實報告 · §4 Experiments 寫作前的 ground truth

**日期**: 2026-10-15
**檢查方法**: Python 讀每個 CSV, 重新計算 mean/range, 不信任任何之前聽到的數字

---

# ✅ 已確認的核心數字 (可直接寫進 §4)

## 1. Wall-clock Speedup · APEX-MR LEGO 11 tasks (`wall_clock_comparison_2026_07_22.csv`)

| Task | Baseline (ms) | KDS (ms) | Speedup | FCL Red. |
|---|---|---|---|---|
| cliff | 21,541 | 4,356 | **4.95×** | 77.6% |
| stairs_rotated | 19,720 | 5,197 | 3.79× | 73.4% |
| bridge | 79,275 | 19,241 | 4.12× | 74.6% |
| faucet | 21,387 | 4,991 | 4.29× | 71.9% |
| vessel | 46,048 | 14,943 | 3.08× | 69.7% |
| R | 27,868 | 6,318 | 4.41× | 76.3% |
| S | 24,819 | 7,962 | 3.12× | 72.3% |
| **big_chair** | **TIMEOUT** | **220,546** | **—** | **—** |
| fish_high | 61,635 | 15,234 | 4.05× | 71.9% |
| guitar | 41,005 | 8,984 | 4.56× | 79.1% |
| rss | 109,595 | 30,036 | 3.65× | 71.2% |

**統計 (10 valid tasks, excluding big_chair TIMEOUT)**:
- **Mean speedup: 4.00×**
- Range: 3.08× (vessel) – 4.95× (cliff)
- **Mean FCL reduction: 73.8%**
- Range: 69.7% – 79.1%

**⚠️ big_chair TIMEOUT 重大發現**:
- Baseline **跑不完**
- KDS 可以在 220 秒內完成
- **這是 Intro 該提的賣點: 「enables tasks that baseline cannot complete」**

---

## 2. T1/T2/T3 Prune Rate · APEX-MR 11 tasks (`comparison_count_3tier_2026_07_20.csv`)

**每個 tier 擋掉的 pair 佔總 pair 的比例** (剩下進 narrow phase):

| Task | T1 | T2 | T3 | → Narrow |
|---|---|---|---|---|
| cliff | 24.9% | 60.6% | 2.9% | 11.6% |
| stairs_rotated | 37.3% | 50.3% | 0.0% | 12.5% |
| bridge | 22.5% | 67.4% | 3.3% | 6.8% |
| faucet | 30.2% | 58.6% | 0.4% | 10.8% |
| vessel | 30.9% | 42.2% | 4.5% | 22.5% |
| R | 41.9% | 40.9% | 1.0% | 16.2% |
| S | 26.3% | 64.8% | 0.1% | 8.9% |
| big_chair | 45.4% | 38.1% | 5.9% | 10.6% |
| fish_high | 24.3% | 66.0% | 0.7% | 9.0% |
| guitar | 39.1% | 43.5% | 3.3% | 14.2% |
| rss | 24.8% | 59.8% | 3.2% | 12.2% |

**統計**:
- **T1 mean 31.6%** (range 22.5-45.4%)
- **T2 mean 53.8%** (range 38.1-67.4%) ← **T2 是主力!**
- **T3 mean 2.3%** (range 0.0-5.9%) ← **T3 貢獻小**
- **Mean total reduction: 77.9%**

**⚠️ 這個發現很重要**:
T2 是 broad-phase 的主力 (平均擋 54%), T3 其實只多擋 2% 左右. **這跟 Intro 「3 層 cascade」的強調不太一致** — 比較誠實的 narrative 是 "T1+T2 擋 85%, T3 補小塊".

---

## 3. T2/T3 Events per Walk · APEX-MR 10 tasks (`event_count_summary.csv`)

| Task | T2 events | T2 upper (2W) | T2 ratio | T3 events | T3 upper (162W) | T3 ratio |
|---|---|---|---|---|---|---|
| cliff | 1.53 | 16.5 | 10.8× | 7.25 | 2005 | 276.7× |
| stairs_rotated | 1.80 | 19.0 | 10.6× | 9.04 | 2612 | 289.0× |
| bridge | 1.33 | 15.9 | 12.0× | 7.95 | 3171 | 398.9× |
| faucet | 1.61 | 16.6 | 10.3× | 9.73 | 3089 | 317.5× |
| vessel | 3.11 | 26.8 | 8.6× | 6.97 | 2201 | 315.9× |
| R | 2.48 | 22.8 | 9.2× | 8.05 | 2055 | 255.2× |
| S | 1.09 | 15.1 | 13.9× | 9.02 | 3289 | 364.6× |
| fish_high | 1.21 | 12.4 | 10.2× | 8.74 | 2848 | 325.7× |
| guitar | 2.19 | 26.1 | 11.9× | 6.56 | 2214 | 337.6× |
| rss | 1.77 | 18.9 | 10.7× | 7.31 | 2651 | 362.5× |

**統計**:
- **T2 mean: 1.81 per walk vs 19.0 upper = 10.8× reduction**
- **T3 mean: 8.06 per walk vs 2613 upper = 324.4× reduction**
- big_chair 不在裡面 (data missing)

---

## 4. mr-shortcut Multi-arm · 數據**分散在 3 個檔案**

### 4a. `multi_arm_summary.csv` · panda_two/three/four (3 envs)

| Env | Arms | T1 Prune | T2 events | T3 events |
|---|---|---|---|---|
| panda_two | 2 | 3.3% | 16.34 | 6.83 |
| panda_three | 3 | 9.2% | 23.80 | 8.06 |
| panda_four | 4 | 41.1% | 7.75 | 1.53 |

### 4b. `extra_scenes.csv` · panda_four_bins + panda_two_rod

| Env | Total pairs | Pruned % | T1 | T2 | T3 | Narrow |
|---|---|---|---|---|---|---|
| panda_four_bins | 150 | 75.3% | 64 | 22 | 27 | 37 |
| panda_two_rod | 25 | 12.0% | 1 | 1 | 1 | 22 |

### 4c. `dual_gp4_survey.csv` · dual_gp4 (cross-arm-type)

| Env | Pairs | Pruned % | T1 | T2 | T3 |
|---|---|---|---|---|---|
| dual_gp4 | 156 | 48.1% | 37 | 31 | 7 |

**總結 · mr-shortcut 6 envs**:
- panda_two (2-arm Panda): T1 擋 3.3% (低, 空間重疊高)
- panda_two_rod (2-arm Panda + rod): 只擋 12% (tight coupling, filter 效果差)
- dual_gp4 (2-arm GP4): 擋 48.1% (**跨 arm type 驗證**)
- panda_three (3-arm Panda): T1 擋 9.2%
- panda_four (4-arm Panda): T1 擋 41.1%
- panda_four_bins (4-arm Panda + bins): 75.3% (**4-arm setup 效果最好**)

---

## 5. Ablation · 每個 tier 的邊際貢獻 (`ablation_2026_07_23.csv`)

**T2 的邊際貢獻 (T1_only → T1+T2 的 FCL 減少)**:

| Task | +% from T2 |
|---|---|
| cliff | +68.7% |
| stairs_rotated | +63.5% |
| bridge | +64.7% |
| faucet | +60.5% |
| vessel | +57.6% |
| R | +65.4% |
| S | +63.8% |
| fish_high | +61.0% |
| guitar | +69.5% |
| rss | +59.0% |
| big_chair | — (T1_only TIMEOUT) |

**T2 平均邊際貢獻: +63.4%** (fast, substantial)

**T3 的邊際貢獻 (T1+T2 → T1+T2+T3)**:

| Task | +% from T3 |
|---|---|
| cliff | +3.4% |
| stairs_rotated | **–3.0%** ← **regression!** |
| bridge | +10.7% |
| faucet | +4.1% |
| vessel | +9.1% |
| R | +1.9% |
| S | **–2.6%** ← **regression!** |
| big_chair | **+30.2%** ← best |
| fish_high | **–5.5%** ← **regression!** |
| guitar | +4.6% |
| rss | +10.1% |

**T3 平均邊際貢獻: +5.7%** (variable, sometimes negative)

**⚠️ 重要發現**:
- **T3 有時反而讓 FCL 數量增加** (stairs_rotated, S, fish_high)
- 這是 T3 overhead > T3 benefit 的 case
- **這是你論文該誠實 disclose 的 limitation** — reviewer 一定會抓

---

## 6. Capsule Margin Sensitivity · 5 tasks × 5 radii (`sensitivity_2026_07_29.csv`)

| Radius (m) | cliff FCL | stairs FCL | bridge FCL | vessel FCL | big_chair FCL |
|---|---|---|---|---|---|
| 0.04 | 32,801 | 81,203 | 48,578 | 201,257 | 692,127 |
| 0.06 | 124,081 | 154,135 | 457,022 | 289,338 | 1,074,749 |
| **0.08** (chosen) | **219,274** | **234,395** | **780,655** | **600,230** | **2,012,582** |
| 0.10 | 349,665 | 317,053 | 1,279,707 | 867,609 | **0 (BREAK)** |
| 0.15 | 665,182 | 633,086 | 2,289,068 | 1,578,308 | **0 (BREAK)** |

**⚠️ 發現**:
- Radius 越小, pruning 越激進 (FCL 數量少), **但 可能 miss collision**
- Radius 越大, pruning 保守 (FCL 數量多), 更安全
- **big_chair 在 radius ≥ 0.10 直接 break (something broke)** — 顯示 0.08 可能是 big_chair 的 ceiling
- **選 0.08 的理由**: trade-off sweet spot, 介於 aggressive (0.04) 和 safe (0.15)

---

## 7. Soundness Check · 123 pairs (`soundness_check_v3.csv`)

- **Total pairs tested: 123**
- Cascade prunes: 79 (64.2%)
- GT collides: 16 (13.0%)
- **UNSOUND cases (prunes but collides): 0** ✓✓✓

**這是 strong result**: filter 在 123 個測試 pairs 中**沒有誤判過**. 0 false negatives.

**⚠️ 但 123 pairs 樣本數相對小** · reviewer 可能問「若測 1000 pairs 呢?」

---

## 8. vs VAMP SOTA Comparison · 9 scenes (`vamp_sota_comparison_2026_07_22.csv`)

| Scene | Env | VAMP (ms) | KDS (ms) | Speedup |
|---|---|---|---|---|
| 1 | panda_two | 7.98 | 7.37 | 1.08× |
| 2 | dual_gp4 | 10.21 | 2.30 | **4.44×** |
| 3 | panda_three | 66.23 | 66.31 | 1.00× (tie) |
| 4 | panda_three | FAIL | — | — |
| 5 | panda_four_bins | 71.99 | 60.45 | 1.19× |
| 6 | panda_four_bins | 100.96 | 73.46 | 1.37× |
| 7 | panda_four_bins | 92.61 | 69.28 | 1.34× |
| 8 | panda_four | 18.19 | 15.95 | 1.14× |
| 9 | panda_four | 76.91 | 83.81 | **0.92× (LOSE)** |

**統計 (8 valid)**:
- Mean: 1.56× (KDS 比 VAMP 快一點點)
- Range: 0.92× (lose) to 4.44× (win)
- **1 scene KDS lose, 1 tie, 6 KDS win (modest)**

**⚠️ 這個數據的解讀**:
- **不是「KDS 全面勝過 VAMP」** · 混合結果
- 有些 scene 可以 比 VAMP 快, 有些差不多, 有一個反而慢
- **Intro 的「VAMP-MR +29% pooled」claim** 從這組數據看**不清楚來自哪裡**
- 若是別的 pooled 計算, 需要你確認

---

# ❓ 需要你**釐清的 3 件事**

## 📌 Q1 · Intro 的「3.86×」是哪個數字?

**我找到的 cliff speedup 候選**:
- `wall_clock_comparison`: 4.95× (ADG construction 總時間)
- `ablation` cliff T1_T2_T3: fcl_ms = 4979 ms (哪個是 baseline 不清楚)
- 可能是**更早的 run** (3.86× 不在最新 CSV)

**選一**:
- (A) 更新 Intro 成 **4.95× cliff / mean 4.00×** (以最新數據為準)
- (B) 保留 Intro **3.86×** (可能是你跟老師講過的數字, 不想動)
- (C) 用 "**mean 4.00×, up to 4.95× (cliff)**" 兩個都報

**我推 C** · 誠實+punchy.

---

## 📌 Q2 · Intro 的「VAMP-MR +29% pooled planning」是哪組實驗?

**我**在以下檔案都找不到明確的 +29% 數字**:
- vamp_sota_comparison (9 scenes, 數字沒 +29%)
- fair_9scene_vs_vamp (9 scenes, mixed)
- final_fair_vs_vamp (9 scenes, 不同 metric)
- vamp_lego_apples_to_apples_2026_07_28 (有 kds_speedup_internal, 不是 vs VAMP)

**選一**:
- (A) 若 +29% 是你**另外跑的實驗**但沒存 CSV: 請你**找出來或重跑**
- (B) 若 +29% 是**估算 / 推算**: 誠實改成 "modest additional speedup when composed with VAMP's SIMD"
- (C) 若 +29% 其實不準: 從 Intro 砍掉, 改成 "demonstrates compatibility with hardware-accelerated per-pair CD" (質的 claim 不是量的)

**我推 B 或 C** · 不確定的數字不要寫

---

## 📌 Q3 · T3 有時 regression · 要誠實寫 §5 Limitations?

**從 ablation 看**:
- T3 平均只 +5.7% 邊際貢獻
- **有 3 個 task T3 讓 FCL 增加** (stairs -3%, S -3%, fish_high -5.5%)
- 原因: T3 overhead > T3 benefit on these tasks

**選**:
- (A) **誠實 §5 寫**: 「T3 is beneficial on average but can regress on tasks with low per-link overlap variability」
- (B) 不提, 希望 reviewer 不細看 ablation
- (C) §4.5 Ablation 寫, §5 Limitations 展開

**我強推 C** · 若不自己寫, reviewer 自己讀 table 看到會更不利

---

# 🔬 建議**要再跑**的實驗 (若你同意)

## 必要
1. **VAMP-MR +29% 的 ground truth** · 需要你確認這數字來源 or 重跑
2. **Soundness 擴大 sample** · 123 pairs 太少, 建議至少跑 1000 pairs 的 soundness check

## 很想要
3. **Multi-arm scaling (8/16 arm)** · 支撐「scalable」claim
4. **Non-arm case study** · 哪怕一個 mobile manipulator example, 支撐 scope claim

## Nice-to-have
5. **T3 regression 的原因分析** · 為什麼 stairs/S/fish_high T3 regress?

---

# 📋 §4 寫作決策 · 請你回答

1. **Q1 (3.86× vs 4.95×)**: A / B / **C 推**
2. **Q2 (+29% VAMP)**: A / B / **C 推**
3. **Q3 (T3 regression)**: A / B / **C 推**
4. **要我重跑/等待哪個實驗嗎?** (VAMP, soundness, scaling, non-arm)

回答後, 我用**正確數據**重寫 §4, 不會再出現 Intro 跟實際數據打架的問題.
