# VAMP-MR Benchmark · 嚴謹實驗計畫 (以論文嚴謹性為前提)

**目的**: 得到可信的 VAMP-MR vs VAMP-MR+Filter 比較數據, 替換 Intro 的 "+29%" (實際只 17.5%).

---

## 🎯 Research Question (RQ)

**我們的 3-Tier Cascade Filter 跟 VAMP-MR 的 SIMD-加速碰撞檢查 compose 起來, 是否提供額外加速 (orthogonality claim)?**

**Hypothesis**: Yes · broad-phase filtering 跟 per-pair 硬體加速是正交 dimension, 兩者可以疊加.

**失敗假設 (null hypothesis)**: 若兩者有重複的 computation, filter 的 overhead 可能吃掉 SIMD 加速後的邊際收益, 導致 **no speedup 或 slowdown**.

---

## 🔬 實驗設計 · Fair Comparison Protocol

### Baselines (2 個 configurations)

**(A) VAMP-MR vanilla** (control)
- SIMD per-pair CD
- No broad-phase filter
- Current `fair_benchmark_vamp_mr.py` 已有

**(B) VAMP-MR + 3-Tier Cascade Filter** (treatment)
- SIMD per-pair CD + 我們的 broad-phase filter 作為前處理
- 需要 flag / 另一個 binary / 修改 script

### Workload · 兩個選項

**選項 1: 現有 9 arm-motion scenes** (快, 1 小時)
- 跟 7/22 setup 一致, 可以直接比對
- panda_two × 1, dual_gp4 × 1, panda_three × 2, panda_four_bins × 3, panda_four × 2

**選項 2: 11 APEX-MR LEGO tasks** (完整, 半天)
- 對應 Intro「APEX-MR 11 tasks」claim
- cliff, stairs_rotated, bridge, faucet, vessel, R, S, big_chair, fish_high, guitar, rss
- 需要新寫 script 讓 VAMP-MR 跑 LEGO assembly setup

**選項 3: 兩個都跑** (最嚴謹, 一天)

**我強推 · 選項 1 (9 scenes)** · 因為:
- 現有 script 已準備好
- 跟 7/22 數據可比對 (validate 新數據合理性)
- 1 小時可完成, 不影響其他進度
- 論文可以寫「on 9 representative multi-arm scenes」, 不 overclaim 到 LEGO

### Metrics · Primary + Secondary

**Primary (論文主要報告)**:
1. **End-to-end wall-clock** · 從 start/goal 給進去到完整 trajectory 出來, 包含 filter precompute
2. **Pooled speedup** · sum(A times) / sum(B times) over 9 scenes

**Secondary (論文輔助)**:
3. TPG build time
4. Col_checks count
5. Filter precompute time (單獨列, 誠實交代)
6. Final makespan (驗證 trajectory 品質一樣)

### Statistical Rigor

- **3 seeds per task** · 不同 random seed, 控制 planner 隨機性
- 總共 **9 scenes × 2 configs × 3 seeds = 54 runs**
- 每個 run 5 分鐘 timeout
- Report **mean ± std** per task, pooled across seeds
- 若有任何 run FAIL (planner infeasible), 明確標記, 不隱藏

### Fair Precompute Accounting (這是前次的洞)

**兩種 reporting**:

**(i) Runtime only (不公平, 但 Intro 風格)**:
- 只算 VAMP 執行時間 vs KDS runtime (不含 precompute)
- Previous: VAMP 445ms, KDS runtime 379ms = +17.5%

**(ii) End-to-end (fair, 包含 precompute)** ✓ 我們應該用這個
- 算 KDS = runtime + precompute
- Previous: VAMP 445ms, KDS total 554ms = **-19.7% (KDS 慢!)**
- 若這個結果仍然成立, Intro 要大改

**我強推 (ii)** · 論文應該 fair. 若 fair comparison 後 KDS 輸, 就承認, 改 claim.

---

## 📋 需要你確認的 3 件事

### Q1 · VAMP-MR 怎麼跑 "with filter" ?

現有 script 只跑 vanilla VAMP (`mr_planner_core_plan` 這個 binary). 要跑 with filter:

**選項 a**: `mr_planner_core_plan` 有 `--use-filter` 之類 flag?
**選項 b**: 另一個 binary 專門跑 with filter (e.g., `mr_planner_core_plan_kds`)?
**選項 c**: filter 是 pre-processing step, 跑完後把結果餵給 VAMP?
**選項 d**: 都不是, 需要我們修改 VAMP source code?

**請你確認 Docker 裡怎麼跑 "VAMP + filter"**.

### Q2 · 9 scenes 還是 11 LEGO ?

- **9 scenes** (推, 1 小時, 已有 script)
- **11 LEGO** (半天, 要寫新 script)
- **兩個都跑** (一天)

### Q3 · Precompute 要算進 wall-clock 嗎?

- **要算 (fair)** · 可能導致 claim 從「+17.5% speedup」變「-20% slowdown」
- **不算 (optimistic)** · 跟 Intro 風格一致, +17.5%
- **分開報** · 最誠實 (論文可以列兩個數字, discussion 比較)

**我強推分開報**, 兩個數字都誠實列.

---

## 🚀 準備動作 · 若方案確認

**若 Q1 答 "a" (有 flag)**:
我寫一個新 script `scripts/benchmark_vamp_mr_vs_filter.py`, 把現有 script 擴充:
- 跑 2 configs (vanilla + filter)
- 跑 3 seeds
- 自動算 pooled speedup
- 把 precompute 分開報

**若 Q1 答 "b" (兩個 binary)**:
同上, 但 cmd 不同

**若 Q1 答 "c" (pre-processing)**:
我寫 2-stage script: 先跑 filter 存 pair list, 再給 VAMP 跑

**若 Q1 答 "d" (要改 source)**:
這個複雜, 可能需要你老師/實驗室幫忙

---

## 📊 預期結果 (若 experiment 成功)

**好的 case** (filter 真的有正交加速):
- Pooled speedup +10% to +25% (end-to-end, 含 precompute)
- Intro 改成「+15-20% orthogonal speedup」(以實際為準)
- 可以寫 strong claim

**壞的 case** (filter 吃不住 SIMD):
- Pooled speedup 可能 -10% 到 +5% (end-to-end)
- 需要改 Intro: 拿掉「+29%」claim, 改成質的 claim「compatibility」
- Discussion 討論 filter 更適合 non-SIMD baselines

**中間 case** (mixed, 某些 scenes 贏某些輸):
- Per-scene 分析, discuss filter 何時 beneficial
- Intro 改成 "up to 4.4× on dual_gp4 scene" + "mixed on other scenes"

**不管哪個 case, 嚴謹實驗後我們都知道真相, 論文可以誠實寫**.

---

## ✅ 下一步

**請回答 Q1 (怎麼跑 with filter)**, 我就能:
1. 寫 benchmark script (10 分鐘)
2. 你在 Docker 執行 (1 小時)
3. 回傳結果 CSV (或貼進對話)
4. 我算 pooled speedup, 更新 Intro + §4

**同時我開始寫 §4 其他部分** (T1/T2/T3/soundness/sensitivity), 這些不受 VAMP benchmark 影響.
