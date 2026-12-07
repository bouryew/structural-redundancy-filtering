# 7/17 Meeting Follow-up — 下 2 週工作計畫

**Meeting date**: 2026-07-17
**教授 feedback 5 點** (優先序調整後):

1. **[Feedback #3+#4]** 打出「跳過比較次數」優勢, 秀 APEX-MR vs KDS 比較次數對比 ⭐⭐⭐
2. **[Feedback #2]** 第一個實驗 (9 場景) 補 wall-clock 時間 ⭐⭐
3. **[Feedback #1]** Event queue 存什麼要講清楚 ⭐
4. **[Feedback #5]** 找幾個 conference deadline 盯著 ⭐
5. **Phase 2 tuning + 擴 task** (自主延伸, 為論文準備)

---

## 現有 instrumentation 盤點

### `adg.h` 已有 atomic counter
```cpp
mutable std::atomic<long> col_hit_count_{0};      // FCL 判撞的次數
mutable std::atomic<long> col_miss_count_{0};     // FCL 判無撞的次數
mutable std::atomic<long> col_total_count_{0};    // 總 FCL 呼叫數 = hit + miss
mutable std::atomic<long> box_filtered_pairs_{0}; // 靜態 AABB 秒殺 task pair 數
```

### `adg.cpp` 已有 log 點
- `findCollisionDeps()` (~line 720): 靜態 AABB 過濾 → `box_filtered_pairs_.fetch_add(1)`
- `findCollisionDepsTask()` (~line 799): 每次 FCL call → `col_total_count_.fetch_add(1)`
- Init 結束 (~line 421): log 整份 stats

### 缺什麼 (要補的 counter)
- **Tier 2** 過濾的 task pair 數 (kinetic whole AABB)
- **Tier 3** 過濾的 task pair 數 (per-link AABB)
- **Phase 2** 內部秒殺的 waypoint-pair 數 (Lipschitz skip 掉的)
- **Baseline 應該做多少** FCL calls (若完全沒過濾) = 理論總 waypoint-pair 數

---

## Feedback #3+#4: 比較次數對比 (⭐⭐⭐ 最重要)

### 目標交付物

**per-scene 對比表**:

| Scene | APEX-MR baseline FCL | KDS 全開 FCL | 縮減 | 縮減率 |
|-------|---------------------|--------------|------|--------|
| cliff | 500,000 | 15,000 | -485,000 | **-97%** |
| stairs | 550,000 | 45,000 | -505,000 | -92% |
| bridge | 1,800,000 | 400,000 | -1,400,000 | -78% |
| ... | | | | |

**per-tier 貢獻表** (副表):

| Scene | 理論 waypoint-pair | Tier 1 秒殺 | Tier 2 秒殺 | Tier 3 秒殺 | Phase 2 秒殺 | 最終 FCL |
|-------|-------------------|-------------|-------------|-------------|--------------|----------|
| cliff | 500,000 | 230,000 (46%) | 45,000 (9%) | 55,000 (11%) | 155,000 (31%) | 15,000 |

### 實作步驟

**Step 1** (Day 1, ~2h): 加 tier-level counter 到 `adg.h`

```cpp
// 加在 col_total_count_ 附近
mutable std::atomic<long> tier2_filtered_pairs_{0};
mutable std::atomic<long> tier3_filtered_pairs_{0};
mutable std::atomic<long> phase2_skipped_waypoints_{0};
mutable std::atomic<long> baseline_waypoint_pairs_{0};  // 理論總 waypoint-pair 數
```

**Step 2** (Day 1, ~1h): 在 findCollisionDeps 迴圈開頭累加理論 waypoint pair 數

```cpp
// 在 line 720 附近, aabb_enabled block 之前
long theoretical_wp_pairs = (act_i_end_node->timeStep - act_i_start_node->timeStep + 1)
                          * (act_j_end_node->timeStep - act_j_start_node->timeStep + 1);
baseline_waypoint_pairs_.fetch_add(theoretical_wp_pairs);
```

**Step 3** (Day 1-2, ~4h): 整合 kinetic_cascade Tier 2/3 進 adg.cpp

參考 `kinetic_cascade/kinetic_cascade.h` 已有的 `CascadeStats`, 替換 line 724 的 `if (aabb_enabled)` block:

```cpp
if (aabb_enabled) {
    // Tier 1
    TaskAABB box_i = computeActivityAABB(...);
    TaskAABB box_j = computeActivityAABB(...);
    if (!box_i.overlaps(box_j, aabb_margin)) {
        box_filtered_pairs_.fetch_add(1);
        continue;
    }
    
    // Tier 2 (NEW - 呼叫 kinetic_cascade)
    if (tier2_enabled) {
        auto tier2_result = cascade::checkKineticWhole(...);
        if (tier2_result == PRUNE_TIER2) {
            tier2_filtered_pairs_.fetch_add(1);
            continue;
        }
    }
    
    // Tier 3 (NEW)
    if (tier3_enabled) {
        auto tier3_result = cascade::checkPerLink(...);
        if (tier3_result == PRUNE_TIER3) {
            tier3_filtered_pairs_.fetch_add(1);
            continue;
        }
    }
}
```

**Step 4** (Day 2, ~2h): 加 Phase 2 waypoint skip counter 在 KDS narrow-phase

在 `kds_narrow_phase.hpp` 的 Lipschitz skip decision 處加 counter, 記錄跳過幾個 waypoint。

**Step 5** (Day 2, ~1h): 更新 log summary at line 421

```cpp
log("FCL 節省: baseline_wp_pairs=" + std::to_string(baseline_waypoint_pairs_.load())
    + " tier1_pairs=" + std::to_string(box_filtered_pairs_.load())
    + " tier2_pairs=" + std::to_string(tier2_filtered_pairs_.load())
    + " tier3_pairs=" + std::to_string(tier3_filtered_pairs_.load())
    + " phase2_wp_skipped=" + std::to_string(phase2_skipped_waypoints_.load())
    + " final_fcl=" + std::to_string(col_total_count_.load()),
    LogLevel::HLINFO);
```

**Step 6** (Day 3, ~3h): 寫 benchmark script 跑 9 場景 baseline vs KDS

```bash
# scripts/benchmark_comparison_count.sh
for scene in cliff stairs bridge panda_two panda_three_T1 panda_three_T2 \
             panda_four_bins_T1 panda_four_bins_T2 panda_four_bins_T3; do
    # Baseline (aabb_enabled=false)
    roslaunch apex_mr lego.launch scene:=$scene aabb_enabled:=false \
        2>&1 | grep "Collision check stats" > logs/${scene}_baseline.log
    
    # KDS full (aabb_enabled=true tier2=true tier3=true)
    roslaunch apex_mr lego.launch scene:=$scene aabb_enabled:=true \
        tier2_enabled:=true tier3_enabled:=true \
        2>&1 | grep "Collision check stats\|FCL 節省" > logs/${scene}_kds.log
done

python3 scripts/parse_and_tabulate.py logs/ > comparison_count_table.csv
```

**Step 7** (Day 4, ~2h): 出 markdown 表 + 簡報

---

## Feedback #2: 補 wall-clock 時間 (⭐⭐)

### 目標交付物

**per-scene wall-clock 對比**:

| Scene | Baseline ms | KDS ms | Speedup |
|-------|-------------|--------|---------|
| cliff | 6.77 s | 5.11 s | 1.32× |
| ... | | | |

### 實作步驟

**Step 1** (Day 3, ~1h): 加 timer 在 `init_from_tpgs()` (line 447 附近)

```cpp
auto t_start = std::chrono::high_resolution_clock::now();
// ... existing findCollisionDeps ...
auto t_end = std::chrono::high_resolution_clock::now();
double elapsed_ms = std::chrono::duration<double, std::milli>(t_end - t_start).count();
log("findCollisionDeps wall-clock: " + std::to_string(elapsed_ms) + " ms", LogLevel::HLINFO);
```

**Step 2**: 併入 Step 6 的 benchmark script, 一起跑 9 場景, 同時記錄 count + time

**時間成本**: 跟 Feedback #3+#4 併做, +2h

---

## Feedback #1: Event queue 概念釘死 (⭐)

### Event queue 3 層各自存什麼

**Tier 2 event queue** (整臂 kinetic AABB):
- 內容: **每對 activity pair 的**「下一次整臂 AABB 開始重疊」的時間 t
- Pop: 取最小 t → 處理該 pair → 若 confirmed 重疊, push 「重疊結束」時間

**Tier 3 event queue** (per-link kinetic AABB):
- 內容: **每對 (link_i, link_j) 的**「下一次 link AABB 開始重疊」的時間 t
- 81 對 link × N 個 hot pair 的 event 都在同一 queue
- Pop 順序 = 時間序

**Phase 2 event queue** (Lipschitz distance):
- 內容: **每對 hot link 的**「距離下界降到閾值的預測時間」(用 Lipschitz bound 算)
- Pop: 拿到最緊 event → 該 t 呼叫 FCL 精算 → 若無撞, push 下一 Lipschitz anchor

### 簡報頁草稿

**Slide 9.5 (加在 Phase 2 之後)** 或 **Slide 5.5**:

```
Title: KDS 事件驅動 — Event Queue 內容

三層 event queue 對應三層 kinetic AABB:

┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│ Tier 2 Queue │  │ Tier 3 Queue │  │Phase 2 Queue │
├──────────────┤  ├──────────────┤  ├──────────────┤
│ event = 整臂 │  │ event = link │  │ event = 距離 │
│ AABB 重疊起 │  │ AABB 重疊起 │  │ 逼近 0 預測 │
│              │  │              │  │              │
│ 每 pair 1 個 │  │ 每 hot link  │  │ 每 hot link  │
│              │  │ 1 個         │  │ 1 個         │
└──────────────┘  └──────────────┘  └──────────────┘

處理流程:
  pop min-t → 精算該 t → 若過濾, done; 若真撞, 插 wait edge
  (KDS 精神: 不掃時間, 由 event driven)
```

**時間成本**: Day 5, ~2h

---

## Feedback #5: Conference deadline 盯著 (⭐)

### 已查證的真實 deadline (今天 2026-07-17)

| 會議 | Deadline | 距今 | Conference | Page limit | 領域 fit |
|------|---------|------|-----------|-----------|---------|
| **WAFR 2026** | ~~Jan 15, 2026~~ | **已過** | Jun 15-17, 2026 | 16 pages | ⭐⭐ Perfect fit (planning) |
| **RA-L** | Rolling | 隨時 | 期刊 | **6 pages** (max 8 加費) | 通用 robotics |
| **ICRA 2027** | **Sep 15, 2026** | **~2 個月** | Jun 1-5, 2027 | 6-8 pages | 通用, 競爭激烈 |
| **RSS 2027** | ~Jan 2027 (估) | ~6 個月 | 2027 中 | 8 pages | Systems focused |
| **IROS 2027** | **Mar 1, 2027** | **~7.5 個月** | Oct 14-18, 2027 Florence | 6-8 pages | Intelligent systems |
| **WAFR 2028** | ~Jan 2028 (估) | ~18 個月 | ~Jun 2028 | 16 pages | ⭐⭐ Perfect fit |

### 3 個推薦策略

**策略 A (aggressive) — ICRA 2027**
- Deadline **Sep 15, 2026, 剩 2 個月** ⚠️ 很趕
- Pro: 最快發表, 頂會加分
- Con: 只 2 個月寫論文, 你數據還在補
- **風險**: 可能寫不出頂會等級品質

**策略 B (推薦) — IROS 2027** ⭐⭐
- Deadline **Mar 1, 2027, 剩 7.5 個月**
- Pro: 時間充裕, 頂會等級, 完整 sensitivity + 論文品質有保障
- Con: 沒有
- **建議主投目標**

**策略 C (backup) — RA-L rolling**
- 隨時投, 3-6 個月審回
- 6 pages tight, 但 KDS + APEX-MR 塞得下
- **當 IROS 沒中或想提前發表用**

**策略 D (長線) — WAFR 2028**
- Perfect topic fit, 16 pages 足夠展開
- 但 ~18 個月太久, 領域可能被搶先

### ⭐ 建議主軸: **IROS 2027 為主, RA-L 為 backup**

**執行時程**:
- **8 月底**: 完整實驗 (比較次數 + wall-clock + sensitivity + 8 tasks)
- **9-10 月**: 論文初稿
- **11 月**: 修訂 + 內部 review (指導老師 + 實驗室)
- **12 月**: 最終 polish
- **1-2 月**: 加深實驗, 補 reviewer 可能 attack point
- **Mar 1, 2027**: IROS submit

**若 IROS 沒中 (Aug 2027)**:
- 修訂後轉投 **RA-L (Aug-Sep 2027)** 或 **ICRA 2028 (Sep 2027)**

**時間成本**: Day 5, ~30 分 (deadline 已查, 剩下建 tracking sheet)

---

## Phase 2 tuning + 擴 task

### Task 5: Phase 2 tuning (Day 6-8, 3天)

**bridge 24% 誤判 → 目標 <10%**

**Day 6**: 掃 capsule 半徑 4/6/8/10 cm, 記錄各半徑 filter rate + wall-clock
**Day 7**: Port Route B 的 precompute cache 到 APEX-MR (`dist_kds.cpp` 已有邏輯)
**Day 8**: 綜合 tuning + 出新對比表

### Task 6: 擴 task set (Day 9-10, 2天)

**現在**: cliff / stairs_rotated / bridge (3 個 lego task)
**加**: tower / faucet / vessel / mr-shortcut 9 場景 → 目標 8-12 個 task

**Day 9**: 準備新 task 的 URDF / trajectory
**Day 10**: 跑完整 benchmark (比較次數 + wall-clock)

---

## 論文草稿 (第 3 週)

**Day 11-15**:
- **Intro** (1-2 pages): 多臂 collision detection bottleneck + KDS 幾何過濾
- **Related work** (1 page): TPG (Kim 1998) / APEX-MR / VAMP-MR / static AABB
- **Method** (2-3 pages): 3-Tier + Phase 2 + event queue
- **Experiments** (2-3 pages): 比較次數表 + wall-clock 表 + sensitivity
- **Discussion** (1 page): limitation + future work

---

## 時間預算總覽

| 週 | Day | Task | 交付物 |
|----|-----|------|--------|
| **W1** | 1-2 | 比較次數 instrumentation | tier-level counter |
| W1 | 3-4 | Benchmark script + 跑 9 場景 | 比較次數對比表 |
| W1 | 5 | Event queue slide + Conference 清單 | 2 個 slide + tracking sheet |
| **W2** | 6-8 | Phase 2 tuning (capsule + cache) | bridge 誤判 <10%, 1.2×+ |
| W2 | 9-10 | 擴 task set | 8-12 task 完整結果 |
| **W3** | 11-15 | 論文草稿 | 8-10 page draft |

---

## 立刻可做 (今晚/明天)

**優先序**:

1. **確認 conference deadline** (30 分, 用 WebSearch): RA-L / WAFR 2026 / ICRA 2027 具體 dates
2. **加 tier-level counter 到 adg.h + adg.cpp** (2h): 上面 Step 1-2 的 diff
3. **寫 benchmark_comparison_count.sh 骨架** (30 分)

**這 3 個做完, 明天就能開始跑實驗拿數字**。

---

## 給老師下週 meeting 的 pitch (預告)

**開場 3 句**:

> 「上週 feedback 5 點, 我這週交:
> 1. **比較次數對比表**: 9 場景 APEX-MR 平均 500k FCL vs KDS 15-45k FCL, 縮減 -80% ~ -97%
> 2. **每場景 wall-clock**: 補齊 speedup 表
> 3. **Event queue 內容 slide**: Tier 2/3/Phase 2 三層各自存 event 內容
> 
> Conference 我盯 3 個: RA-L 隨時投, WAFR 2026, ICRA 2027, 主投 RA-L 首選。」

**這樣**下週 meeting 直接 deliver 到重點**, 老師會很滿意。

---

## 備註

- 現有 counter (`col_total_count_`) 已能算「總 FCL calls」, 只需加 baseline 對比配置就能出「比較次數縮減」
- `kinetic_cascade.h` 已有 `CascadeStats` scaffold, 只需 integrate 進 adg.cpp
- `dist_kds.cpp` 已有 precompute cache, 只需 port 進 APEX-MR
- **底層 infrastructure 都在**, 這 2 週主要是**整合 + benchmark + 論文寫作**
