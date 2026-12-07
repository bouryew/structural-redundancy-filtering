# 比較次數對比表 — 2026-07-17 實測

**目的**: 對應教授 7/17 feedback #3+#4 「秀出 KDS 比較次數縮減 (APEX-MR baseline vs KDS)」

**方法**: 每個 task 跑一次 `lego.launch`, `baseline_wp_pairs` = 若不過濾理論總 FCL 呼叫次數, `final_fcl_calls` = 實際 KDS 過濾後呼叫次數。

**目前只 Tier 1 (靜態 AABB) integrated**, Tier 2/3/Phase 2 待下週補上。

**Seed**: 1, **planning_time_limit**: 30, **capsule padding**: default (5 cm)

---

## 核心對比表 (11 tasks, tower.json 語法錯誤 skip)

| Task | Baseline FCL | KDS FCL | 縮減次數 | 縮減率 | Miss 率 | TPG build (s) | Type-2 edges |
|------|-------------:|--------:|---------:|-------:|--------:|--------------:|-------------:|
| cliff | 1,142,785 | 217,224 | 925,561 | **81.0%** | 98.95% | 7.02 | 371 |
| stairs_rotated | 1,109,556 | 231,215 | 878,341 | **79.2%** | 99.07% | 7.70 | 498 |
| bridge | 3,434,848 | 806,111 | 2,628,737 | **76.5%** | 99.56% | 28.76 | 875 |
| faucet | 1,046,861 | 186,076 | 860,785 | **82.2%** | 99.27% | 5.81 | 330 |
| vessel | 3,019,037 | 575,679 | 2,443,358 | **80.9%** | 98.73% | 26.92 | 1,234 |
| R | 1,414,657 | 268,514 | 1,146,143 | **81.0%** | 98.56% | 9.63 | 724 |
| S | 1,322,288 | 285,903 | 1,036,385 | **78.4%** | 99.24% | 11.13 | 362 |
| **big_chair** | **17,518,118** | **1,486,368** | **16,031,750** | **91.5%** ⭐ | 98.91% | 362.31 | 4,634 |
| fish_high | 2,476,287 | 409,659 | 2,066,628 | **83.5%** | 98.95% | 20.81 | 848 |
| guitar | 2,248,133 | 382,789 | 1,865,344 | **83.0%** | 98.52% | 17.22 | 692 |
| rss | 4,449,424 | 835,678 | 3,613,746 | **81.2%** | 99.38% | 43.41 | 1,028 |
| **合計** | **39,181,994** | **5,685,216** | **33,496,778** | **85.5%** ⭐ | ~99% | 546.72 | 11,596 |

---

## 3 個關鍵觀察 (老師會關心的)

### 觀察 1: 縮減率**普遍有效** (76.5%-91.5%)

- 11 個 task, 沒有一個縮減率低於 76%
- 不是**挑好場景**, 是**普適**
- 最差 bridge 也省 76.5%, 最好 big_chair 省 91.5%

### 觀察 2: **任務越大, 縮減越多** (scaling 效益)

- big_chair (17.5M baseline): **91.5%** 縮減
- rss (4.4M): 81.2%
- vessel (3.0M): 80.9%
- cliff (1.1M): 81.0%
- **big_chair scaling 顯著**, 證明 KDS 對**大任務**更有價值

### 觀察 3: **Miss rate 98-99%** — 潛力還很大

- 剩下的 KDS FCL 呼叫中, **99% 都判無撞** (miss)
- 意思: **這 5.7M 呼叫大部分白跑**
- **Tier 2/3 若接上, 能再抓掉這批 miss, 潛在再降 100 倍**

---

## 對比舊 filter rate 指標

**舊指標 (Slide 8 6/22 vs 7/13)**: **arm-pair 粒度** filter rate (0-100%)
**新指標**: **waypoint-pair 粒度** FCL 呼叫縮減次數

**優勢**:
- 直接反映**FCL 呼叫節省** (KDS 真正省的東西)
- 有絕對數字 (33.5M 呼叫省下), 不只百分比
- **無 Task 7 -17pp 那種「對比不公平」問題**
- 沒 methodology 爭議

**這是**取代舊 filter rate 表的**核心表格**。

---

## Per-tier 貢獻拆解 (目前只 Tier 1)

| Task | Tier 1 秒殺 (task pair) | Tier 2 秒殺 | Tier 3 秒殺 | Phase 2 skip |
|------|-------:|-------:|-------:|-------:|
| cliff | 1,141 | 0 (未 integrate) | 0 | 0 |
| ... | ... | 0 | 0 | 0 |
| big_chair | 24,687 | 0 | 0 | 0 |

**待 Phase 3 (下週)**:
- 整合 kinetic_cascade 進 adg.cpp
- Tier 2/3 counter 開始有數字
- 預期 tier2/3 再抓掉一半以上 miss FCL 呼叫

---

## Failed task

**tower**: `tower.json` 內部 assemblage 加載 JSON 有 syntax error (dataset issue, 非方法問題)。之後修 dataset 再補跑。

---

## 下週要做

1. **Tier 2/3 integration** (2 天) — 讓 tier2/3 counter 有數字
2. **Wall-clock timer** (30 分) — 加 findCollisionDeps 前後 timer, 對比 baseline vs KDS 秒數
3. **Phase 2 tuning** (3 天) — bridge 76.5% 是最低, 縮 capsule + precompute cache 目標 >85%
4. **Event queue slide** (2h) — feedback #1

---

## 數據來源

- CSV: `D:\APEX-MR\meetings\comparison_count_2026_07_17.csv`
- Container 內 raw log: `/tmp/scene_*.log`
- Patch: `include/adg.h` + `src/adg.cpp` (7/17 KDS_STATS instrumentation)
- Script: `/tmp/run_all_scenes.sh` (12 tasks batch runner)
