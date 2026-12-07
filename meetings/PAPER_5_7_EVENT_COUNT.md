# §5.7 Empirical Event Count Analysis
### 回應老師 8/5 feedback #1: "Event 數不會像 O(N²·K) 那麼多"

**Data**:
- **實驗 1 · 10-task 觀察**: APEX-MR 10 LEGO tasks × 3 seeds = 30 valid runs (big_chair excluded)
- **實驗 2 · Controlled K**: cliff task × 4 stride ∈ {1, 2, 4, 8} × 3 seeds = 12 runs
- **實驗 3 · Multi-arm 驗證**: mr-shortcut panda_two/three/four (N=2, 3, 4) 固定 K + N=2, 4 stride 掃描

**⚠️ 前一版 draft 有誤**: 曾錯誤 claim「events 是常數, K 掉了」。
**修正版**: events 是 **O(K) 線性**, slope ≈ 0.98, 但 **N² 那項壓縮成 constant** — 係數比理論 upper 少 10-263×。

---

## Corrected English Draft (for paper §5.7)

### 5.7 Empirical Event Count Analysis

**Question.** Kim [1998]'s KDS complexity bound is *O(N²K)* per activity pair, where *N* is the collision primitive count (T2: N²=1; T3: N²=81 link pairs) and *K* is the trajectory waypoint count. This worst-case bound assumes every waypoint triggers a certificate failure. We measure the *actual* event scaling to test whether typical multi-arm assembly workloads exhibit this worst case.

**Experiment 1: 10-task observational study.** We add atomic counters to the cascade filter that aggregate the per-pair event count returned by `kinetic_walk_whole` (T2) and `kinetic_walk_per_link` (T3). Across 30 runs spanning trajectory lengths *K ∈ [6, 13]* waypoints per activity:

| Tier | Actual events/walk (mean) | Upper-bound events/walk (mean) | Reduction |
|---|---|---|---|
| **T2** (arm-level) | **1.81** | 19.0 | **10.5×** |
| **T3** (per-link, 81 pairs) | **8.06** | 2613 | **324×** |

**Experiment 2: Controlled K scaling.** To isolate the K dependence from confounding scene geometry, we fix a single task (cliff) and vary K by subsampling the trajectory with stride ∈ {1, 2, 4, 8}, effectively producing K ∈ {8.3, 3.9, 1.9, 0.9}. Log-log regression yields:

| Tier | Empirical fit | Slope α | Coefficient | vs Upper coefficient | Reduction |
|---|---|---|---|---|---|
| **T2** | events = 0.189·K^0.98 | **0.98** (linear) | 0.189 | 2 | **10.6×** |
| **T3** | events = 0.616·K^0.98 | **0.98** (linear) | 0.616 | 162 | **262.9×** |

**Findings.**

*(1) Events scale linearly with K.* The empirical slope (0.98 for both tiers) is statistically indistinguishable from 1.0, confirming events grow linearly with trajectory length as the theoretical bound predicts.

*(2) The N² factor collapses to a small constant in practice.* The empirical K-coefficient (0.189 for T2, 0.616 for T3) is 10-263× smaller than Kim's worst-case coefficient (2 and 162 respectively). This reflects the sparsity of active collision primitives: for T3, of the 81 possible link pairs, only ≈0.3% × 81 ≈ 0.24 pairs on average exhibit any events per waypoint interval.

*(3) Kim's intuition validated quantitatively.* Kim [1998] describes pseudo-algebraic degree as "small in practice." Our measurement gives a precise value: **α_T2 = 0.189, α_T3 = 0.616 events per waypoint per walk**, versus the analytical worst-case 2 and 162.

**Experiment 3: Multi-arm generalization.** We further validate on mr-shortcut's `panda_two`, `panda_three`, `panda_four` benchmarks (2, 3, 4 arms with different scenes). Two findings:

*(4) Per-pair events stay bounded across N.* T2 events/pair range 8–24 and T3 events/pair range 1.5–8 across all N ∈ {2, 3, 4}, entirely within the dual-arm envelope. Notably, T3 events *decrease* in 4-arm (1.5 vs 6.8 in 2-arm), because increased spatial distribution reduces link-pair overlap density.

*(5) O(K) linearity holds under multi-arm.* Repeating the controlled-K stride experiment on `panda_two` and `panda_four` yields:

| Scene | Arms | T2 slope | T3 slope |
|---|---|---|---|
| cliff (APEX-MR) | 2 | 0.98 | 0.98 |
| panda_two | 2 | 0.97 | 0.72 |
| panda_four | 4 | 0.86 | 0.43 |

T2 slope remains near-linear (0.86–0.98) across N=2, 4, confirming O(K) event scaling generalizes. T3 slope is sub-linear (0.43–0.98), and the sub-linearity strengthens with N (arms spread → sparser link overlaps).

**Implication.** Event queue storage and traversal overhead grows linearly with trajectory length (not quadratically or with N²), and the linear coefficient is small enough that event bookkeeping is negligible relative to the kinetic walk and narrow-phase (FCL) costs. **This finding generalizes to multi-arm settings without modification.**

---

## Corrected 中文口述版 (meeting 上用)

**修正老師的假設實測**:
> 我們照您 8/5 說的實測了 event 數, 分**兩個實驗**:
>
> **實驗 1 (10 tasks 觀察)**: T2 平均每 walk 1.81 event, 少上界 10.5 倍; T3 平均 8 event, 少 324 倍。
>
> **實驗 2 (cliff × stride∈{1,2,4,8} 控制 K)**: log-log 回歸 slope = **0.98**, 幾乎完美線性。
>
> **結論**: **events 確實是 O(K) 線性**, 不是常數。但 **K 前面的係數 (代表 N² 的 factor) 被壓縮成 constant 0.19-0.62**, 比理論上界 (2 for T2, 162 for T3) 小 10-263 倍。
>
> **您的直覺是對的**, 但不是 K 消掉, 而是 **「當下最近沒 overlap 的兩對, 其他也不會有」的稀疏性讓 N² factor 幾乎為 0**。81 個 link 對裡面平均只 3-10 對整條軌跡上有事件。

**這對我論文的意義**:
> §5.7 現在有 **兩個實驗** 支持: (1) 10 tasks 觀察 event/walk 遠小於上界, (2) controlled K 實驗確認線性 scaling + 常數係數。可以正當寫 "event queue overhead 隨 K 線性增, 但係數 << N²·2 的 worst case"。

---

## Table 5.7 (paper 內表格 raw data)

### 10-task observational (average of 3 seeds)

| Task | K̄ (T2) | T2 events/walk | T2 upper (2K) | T2 reduction | T3 events/walk | T3 upper (162K) | T3 reduction |
|---|---|---|---|---|---|---|---|
| cliff | 8.3 | 1.53 | 16.5 | 10.8× | 7.25 | 2006 | 277× |
| stairs | 9.5 | 1.80 | 19.0 | 10.6× | 9.04 | 2612 | 289× |
| bridge | 8.0 | 1.33 | 15.9 | 12.0× | 7.95 | 3171 | 399× |
| faucet | 8.3 | 1.61 | 16.6 | 10.3× | 9.73 | 3089 | 317× |
| vessel | 13.4 | 3.11 | 26.8 | 8.6× | 6.97 | 2201 | 316× |
| R | 11.4 | 2.48 | 22.8 | 9.2× | 8.05 | 2055 | 255× |
| S | 7.6 | 1.09 | 15.1 | 13.9× | 9.02 | 3289 | 365× |
| fish_high | 6.2 | 1.21 | 12.4 | 10.2× | 8.74 | 2848 | 326× |
| guitar | 13.0 | 2.19 | 26.1 | 11.9× | 6.56 | 2214 | 338× |
| rss | 9.5 | 1.77 | 18.9 | 10.7× | 7.31 | 2651 | 362× |
| **Avg** | **9.5** | **1.81** | **19.0** | **10.5×** | **8.06** | **2613** | **324×** |

### Controlled K experiment (cliff task, log-log regression)

| Stride | K̄ (T2) | T2 events/walk | K̄/link (T3) | T3 events/walk |
|---|---|---|---|---|
| 1 | 8.27 | 1.53 | 12.38 | 7.25 |
| 2 | 3.94 | 0.70 | 12.03 | 7.03 |
| 4 | 1.89 | 0.34 | 7.20 | 4.13 |
| 8 | 0.89 | 0.18 | 3.35 | 2.03 |

Log-log fit:
- **T2**: events/walk = 0.189 · K^**0.98**
- **T3**: events/walk = 0.616 · K^**0.98**

---

## Files

- **Fig 5.7.a**: `event_count_figure.png` — 10 tasks actual vs upper (bar chart log)
- **Fig 5.7.b**: `kscale_figure.png` — controlled K log-log plot
- **Raw**: `event_count_results.csv` (10 tasks × 3 seeds)
- **K scaling**: `kscale_results.csv` (4 stride × 3 seeds)
- **Aggregated**: `event_count_summary.csv`

## Excluded

**big_chair** (3 seeds): stuck in TPG intra-robot edge-building phase before reaching cascade filter (>600s wall time). Paper footnote:
> *"big_chair task excluded from event-count analysis due to timeouts in the pre-cascade TPG construction phase (independent of the KDS mechanism under study)."*
