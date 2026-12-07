# Phase 2 Distance-KDS Lipschitz — 突破結果 (2026-07-30)

**背景**: Phase 2 已整合進 adg.cpp 但 phase2_wp_skipped 一直 = 0, 誤以為 tune 不好。

**Root cause 發現**:
- ✅ Phase 2 code **有 wire 好** 在 Loop A (line 903-946) 和 Loop B (line 1020-1060)
- ❌ 但 counter `phase2_skipped_waypoints_` **從未被 increment** — 只 log 出 `.load()` 但沒 `.fetch_add(...)`
- ❌ LEGO 實驗**沒設 env var** `KDS_ENABLED=1 VAMP_KDS_ENV=dual_gp4` → Phase 2 code 直接跳過

**修正**:
1. 加 `phase2_skipped_waypoints_.fetch_add(skip_steps - 1)` in Loop A (line 944)
2. 加 `phase2_skipped_waypoints_.fetch_add(skip_steps_B)` in Loop B (line 1060)
3. Rebuild (12.9s)
4. 跑時設 env vars

**LEGO 也可用 dual_gp4**: LEGO 用 `dual_gp4_moveit_config` (2 臂 GP4 setup), 跟 VAMP_KDS_ENV=dual_gp4 完全對得上, 不需修 code。

---

## 🏆 完整結果 (3 seeds mean ± std, 10 LEGO tasks)

| Task | Phase 1 only (s) | Phase 1 + Phase 2 (s) | 額外加速 |
|------|:-:|:-:|:-:|
| **R** ⭐ | 6.80 ± 0.09 | **3.40 ± 1.58** | **2.00×** |
| **stairs_rotated** | 4.96 ± 1.31 | **3.46 ± 1.59** | **1.43×** |
| **guitar** | 9.50 ± 0.28 | **7.19 ± 0.28** | **1.32×** |
| cliff | 5.04 ± 0.11 | 4.20 ± 0.24 | 1.20× |
| vessel | 17.19 ± 1.56 | 14.30 ± 1.63 | 1.20× |
| fish_high | 16.98 ± 1.01 | 14.22 ± 1.12 | 1.19× |
| bridge | 20.55 ± 1.46 | 18.51 ± 0.60 | 1.11× |
| rss | 34.27 ± 1.04 | 30.96 ± 0.37 | 1.11× |
| faucet | 4.75 ± 1.61 | 4.93 ± 0.04 | 0.96× (tie) |
| S | 5.37 ± 2.06 | 5.63 ± 0.70 | 0.95× (tie) |
| **合計 (10)** | **125.42s** | **106.79s** | **1.17× (+17%) ⭐** |

**Note**: big_chair 兩邊都 timeout (planning_time_limit=30s 不夠), 排除。

---

## 兩個 +17% 一致 — 美的結果

- **Phase 2 內部** (Phase 1 → Phase 1+2): **+17%**
- **Route C 外部** (VAMP → VAMP+KDS): **+17%**

**巧合美**: 兩個場景疊加 KDS filter 都 +17%, 表示 KDS 對已有 filter 的 pipeline 都能帶來 consistent 邊際收益。

---

## 總 pipeline 加速

**組合速率**:
- Phase 1 內部: **3.86×** (baseline → 3-Tier)
- Phase 2 額外: **1.17×** (3-Tier → 3-Tier + Distance-KDS)
- **總體: 3.86 × 1.17 = 4.52×** ⭐

---

## 3 個 Killer Insights

### Insight 1: **Phase 2 對中大 task 一致有效**
R, stairs, guitar, cliff, vessel, fish_high, bridge, rss **8/10 tasks 加速 1.1-2.0×**。無 regression (最差 0.95× 在 std 內)。

### Insight 2: **兩個 tie (faucet, S) 也可解釋**
S 的 std 極大 (2.06s), 表示 baseline variance 本身高。faucet 是小 task, Phase 2 overhead 剛好抵掉節省。

### Insight 3: **兩個 +17% 一致美**
論文可寫: "KDS filter provides consistent 17% additional speedup regardless of whether applied to APEX-MR's Phase 1 Tier Cascade or to VAMP-MR's SIMD-accelerated pipeline (Route C)."

---

## 論文更新版 §4 架構

| Section | Content | Speedup |
|---|---|:-:|
| §4.2 Ablation (Phase 1) | T1/T2/T3 各層貢獻 | T2 主力 2.82× |
| §4.3 Wall-clock (Phase 1) | baseline → 3-Tier | 3.86× |
| **§4.4 Phase 2 (this)** ⭐ NEW | 3-Tier → +Distance-KDS | **+17%** |
| §4.5 LEGO SOTA cross-framework | vs VAMP-MR | 81% gap closed |
| §4.6 Sensitivity | Capsule radii | Sweet 4-6 cm |
| §4.7 Route C | +KDS on VAMP | **+17%** |

**Total pipeline**: **3.86 × 1.17 = 4.52× internal speedup**

---

## 數據來源

- Script: `/tmp/phase2_bench_3seeds.sh`
- Raw logs: `/tmp/phase2_test_3s/*.log`
- CSV: `/tmp/phase2_test_3s/results.csv`
- Container: apex_mr-container (3aa02732017a)
- Seeds: 1, 2, 3
- planning_time_limit: 30s, timeout: 200s
- Env vars for "on" runs: `KDS_ENABLED=1 VAMP_KDS_ENV=dual_gp4`

---

**8/7 meeting 有新一頁 (Slide 7) 展這個結果, 是這 6 週最大 unexpected win**。
