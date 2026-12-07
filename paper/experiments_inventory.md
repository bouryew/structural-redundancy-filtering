# 實驗數據盤點 · 全部你跑過的

**掃完 meetings/ 和 experiments/kds_prototype/results/ 兩個資料夾**, 以下是你有的實驗:

---

## 🟢 **必放 §4** (核心)

### 1. **Wall-clock Speedup · 11 LEGO tasks** (`wall_clock_comparison_2026_07_22.csv`)
- 11 tasks baseline vs KDS, speedup **3.08x - 4.95x** (mean ≈ 4.0x)
- cliff 4.95x, bridge 4.12x, big_chair baseline **TIMEOUT** (KDS 完成)
- FCL reduction 69.7%-79.1% (mean ≈ 74%)
- **⚠️ Intro 說「3.86x」, 實際最新測量是 4.95x cliff / mean 4.0x · 要更正嗎?**

### 2. **T1 Prune Rate · 11 LEGO tasks** (`comparison_count_3tier_2026_07_20.csv`)
- 22.5%-45.4% range, 11 tasks, mean 31%

### 3. **T2/T3 Events per Walk · 10 LEGO tasks** (`event_count_summary.csv`)
- T2: 1.09-3.11 per walk vs upper bound 12-27, ~10x reduction
- T3: 6.56-9.73 per walk vs upper bound 2000-3290, ~300x reduction

### 4. **Multi-arm Scaling · 6 mr-shortcut envs** (`multi_arm_summary.csv`)
- panda_two/three/four (+ dual_gp4, panda_two_rod, panda_four_bins)
- T1 prune 3.3%-44.4% (depends on arm count + setup)
- T2/T3 per walk 7.7-23.8 / 1.5-8.1

### 5. **Ablation · T1_only vs T1+T2 vs T1+T2+T3** (`ablation_2026_07_23.csv`) ← **我漏掉的重要實驗**
- 11 tasks, 每個 tier 的邊際貢獻
- cliff: T1_only 724K FCL → T1+T2 227K → T1+T2+T3 219K
- big_chair: T2 → T3 幫很多 (2.88M → 2.01M FCL, 30% 額外減少)
- **這個 reviewer 一定會問「為什麼要 3 層, 2 層不夠嗎」**

---

## 🟡 **強推放** (support 核心 claim)

### 6. **Capsule Margin Sensitivity** (`sensitivity_2026_07_29.csv`) ← **我漏掉**
- 5 tasks × 5 radius (0.04, 0.06, 0.08, 0.10, 0.15)
- cliff: 0.04 → 33K FCL (太緊可能漏檢), 0.08 → 219K (sweet spot), 0.15 → 665K
- **答 reviewer「為什麼選 0.08?」**

### 7. **Soundness Check** (`soundness_check_v3.csv`) ← **我漏掉**
- 124 pairs 測試, 檢查 cascade prunes 是否 miss GT collision
- unsound 率需我計算
- **答 reviewer「correctness guarantee?」· 必有**

### 8. **vs VAMP SOTA** (`vamp_sota_comparison_2026_07_22.csv`, `fair_9scene_vs_vamp.csv`, `final_fair_vs_vamp.csv`) ← **我漏掉**
- 9 scenes 直接 vs VAMP, 顯示 KDS 在哪些 scene 贏
- **支撐 Intro 「跟硬體加速正交 +29%」claim**

---

## 🔵 **可放** (若篇幅夠)

### 9. **K-scale with Stride** (`kscale_results.csv`)
- stride 1/2/4/8, K per walk 怎麼變化
- 支撐 "sampling density" 選擇

### 10. **Dual-GP4 Cross-arm-type Validation** (`dual_gp4_survey.csv`)
- 157 dual_gp4 pairs, 證明不只 Panda work

### 11. **Panda_four_bins Extra Scenes** (`extra_scenes.csv`)
- 176 pairs, panda_four_bins + 其他 4-arm setup

### 12. **Collision Patterns Heat Map** (`collision_patterns.csv`)
- 2333 collision patterns 記錄 (link_i, link_j, time)
- 可以做成熱圖 figure, 顯示「哪些 link 真的 collide」

### 13. **Task Survey** (`task_survey.csv`, `task_survey_analytical.csv`)
- 159 tasks 系統 survey, discrete vs analytical
- 補強 methodology

---

## 🟣 **內部參考** (可能不直接寫進 §4)

### 14. **Arm Config Winner** (`arm_config_winner_2026_07_30.csv`)
- mr-shortcut vs VAMP-MR 誰贏 (哪個 setup)
- 可能進 §5 Discussion

### 15. **Distance Function 3 variants** (`dist_function_kds.csv`, `dist_kds_lipschitz.csv`, `dist_kds_stronger.csv`)
- KDS 內部 distance function 的 3 種實作
- 可能進 Appendix

### 16. **Case C Radius Study** (`case_c_radius_4cm.csv` 到 `10cm.csv`)
- Case C pairs 的 per-link prunable %, 支撐 T3 argument
- 很細節, 可能進 Appendix

### 17. **Subsample Test** (`subsample_test.csv`)
- 719 rows, 不同 K 下 analytical vs discrete
- 支撐 "sampling 不會漏" argument

### 18. **Nine Scene KDS** (`nine_scene_kds.csv`)
- 9 scenes 總表, 跟 fair_9scene_vs_vamp 配對

---

# 📋 建議的 §4 新架構 (9 subsections)

```
§4 Experiments

§4.1 Experimental Setup
     - vehicle, baselines, platforms, environments, metrics

§4.2 Spatial Redundancy (Tier 1)                       <- (data 1, 4)
     - APEX-MR 11 tasks + mr-shortcut 6 envs

§4.3 Temporal Redundancy (Tier 2)                      <- (data 3, 4)
     - APEX-MR activity-level + mr-shortcut arm-pair

§4.4 Geometric-Hierarchical Redundancy (Tier 3)        <- (data 3, 4)
     - APEX-MR activity-level + mr-shortcut arm-pair

§4.5 Ablation Study · Per-tier Marginal Contribution   <- (data 5) ★ 新加
     - T1_only vs T1+T2 vs T1+T2+T3

§4.6 End-to-End Wall-Clock Speedup                     <- (data 1)
     - 11 APEX-MR LEGO tasks + big_chair timeout case
     - VAMP-MR +29% orthogonality (if we have data)

§4.7 Sensitivity to Capsule Margin                     <- (data 6) ★ 新加
     - 5 tasks × 5 radius

§4.8 Soundness Verification                            <- (data 7) ★ 新加
     - 124 pairs, correctness check

§4.9 FCL Cost Breakdown                                <- (已 draft)
     - FCL dominates ADG wall-clock, per-call cost
```

---

# ⚠️ 要先確認的 3 個數字

1. **cliff speedup**: Intro 說 3.86x, 最新 wall_clock_comparison 說 **4.95x** (更新?)
2. **mean FCL reduction**: Intro 說 78%, 實際 mean **74%** (74% 更誠實, 但 78% 是 cliff upper range)
3. **big_chair TIMEOUT**: baseline 跑不完, KDS 可以 — **這是重要賣點**, 我 Intro 沒提

要我**保留 Intro 的 3.86x / 78%** (已過老師), 還是**更新成最新數據** (4.95x cliff / 74% mean)?

或者**同時列**: Intro 說 "up to 78% / 3.86x" (保守說法), §4 展開 full range.

---

# 下一步

**我重寫 §4** · 用你全部實驗數據. 要我:
- **A**: 直接整個 §4 重寫 (9 subsections)
- **B**: 你先確認上面「必放/強推/可放」清單, 刪除不要的, 我再寫
- **C**: 一個 subsection 一個 subsection 寫, 你 review 每個 OK 再下一個

哪個? 我建議 **B** (你 10 分鐘審核清單, 我寫得更精準).
