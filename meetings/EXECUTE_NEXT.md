# EXECUTE_NEXT — 照步驟做, 自己抓進度

**背景**: 7/17 meeting 後老師 5 個 feedback, 這份是線性步驟指南, 從**現在**到**投 IROS 2027 (Mar 1)**。

**核心目標**: 拿到「APEX-MR baseline FCL 呼叫次數 vs KDS 縮減後的呼叫次數」對比表, 讓老師下次 meeting 一眼看到 KDS 的加速原因。

---

## PHASE 1 — 驗證 counter patch 有 build 起來 (~15 分)

### Step 1. 開 container

```bash
# 在 WSL 內
bash ~/APEX-MR/docker/run.sh
```

**成功訊號**: 命令列 prompt 變成 `root@xxx:/root/catkin_ws#`

---

### Step 2. 確認我的 patch 已同步到 container

```bash
# 在 container 內
cd /root/catkin_ws/src/APEX-MR
grep "baseline_waypoint_pairs_" code_edit/adg.h
grep "KDS_STATS" code_edit/adg.cpp | head -3
```

**預期結果**:
```
code_edit/adg.h: mutable std::atomic<long> baseline_waypoint_pairs_{0};
code_edit/adg.cpp:       log("KDS_STATS baseline_wp_pairs=" + std::to_string(baseline_wp)
code_edit/adg.cpp:       log("KDS_STATS baseline_wp_pairs=" + std::to_string(baseline_wp)
```

**若沒抓到**: 檔案沒同步, 檢查 `code_edit/` 是不是 mount 進 container (docker/run.sh 的 volume 設定)。

---

### Step 3. 重新 catkin build

```bash
cd /root/catkin_ws
catkin build apex_mr
source devel/setup.bash
```

**預期**: `[100%] Built target apex_mr_xxx`, 沒 error。**~1-2 分**。

**若編譯錯誤**: 抓錯誤訊息看是哪行, 大機率是我漏加 `#include <atomic>` 或 typo。丟給我修。

---

## PHASE 2 — 跑第一次 baseline vs KDS 對比 (~15 分)

### Step 4. 把 benchmark script 放進 container

```bash
# 在 container 內
cp /root/catkin_ws/src/APEX-MR/scripts/benchmark_comparison_count.sh /tmp/
chmod +x /tmp/benchmark_comparison_count.sh
```

---

### Step 5. 先跑一個 task 驗證能動

```bash
# 只跑 cliff 一個 task, 驗證 counter 有輸出
bash /tmp/benchmark_comparison_count.sh cliff
```

**跑約 10 分鐘**。看到:
```
>>> cliff [baseline]: baseline_wp=XXXXX → final_fcl=XXXXX (reduction=X.X%)
>>> cliff [kds_full]: baseline_wp=XXXXX → final_fcl=XXXXX (reduction=X.X%)
```

就 OK。

**預期理論值**:
- `baseline` config: `final_fcl ≈ baseline_wp` (差不多, 沒過濾)
- `kds_full` config: `final_fcl << baseline_wp` (顯著減少)
- `reduction%` 應該在 20-90% 之間

---

### Step 6. 看結果 CSV

```bash
cat /tmp/comparison_count_results.csv | column -t -s,
```

**預期看到 2 行 (baseline + kds_full)**, 都有數字。

**若某欄位是 `?` 或 0**: `grep` 沒抓到 log 行, 打開 `/tmp/cc_cliff_kds_full.log` 手動找 `KDS_STATS` 那行, 貼給我。

---

## PHASE 3 — 整合 Tier 2/3 進 adg.cpp (~2 天工作)

**現況**: Step 5 只驗證 Tier 1 (靜態 AABB) 的貢獻。Tier 2/3 (kinetic AABB + per-link) 的 counter 目前是 0, 因為 `kinetic_cascade/` 還沒 integrate。

### Step 7. 讀 kinetic_cascade 現有 header

```bash
# 在 container 或 host 內
cat code_edit/kinetic_cascade/kinetic_cascade.h | head -200
```

**看 3 個東西**:
- `checkKineticWhole(...)` 的 API
- `checkPerLink(...)` 的 API
- `CascadeStats` struct 定義

---

### Step 8. 在 adg.cpp 加 include + 宣告 stats

**檔案**: `code_edit/adg.cpp` 開頭
```cpp
#include "adg.h"
#include "logger.h"
#include "policy.h"
#include "kinetic_cascade/kinetic_cascade.h"   // ← 加這行
#include <array>
```

**在 `findCollisionDeps()` 函數開頭 (~line 632)** 加:
```cpp
tpg::cascade::CascadeStats cascade_stats;
tpg::cascade::KineticCascadeConfig cascade_cfg;
nh.param<bool>("tier2_enabled", cascade_cfg.tier2_kinetic_enabled, true);
nh.param<bool>("tier3_enabled", cascade_cfg.tier3_per_link_enabled, true);
```

---

### Step 9. 把 Tier 2/3 呼叫塞進 line 720 附近

**檔案**: `code_edit/adg.cpp` 大約 line 724

**改前** (現在):
```cpp
if (aabb_enabled) {
    TaskAABB box_i = computeActivityAABB(act_i_start_node, act_i_end_node, instance);
    TaskAABB box_j = computeActivityAABB(act_j_start_node, act_j_end_node, instance);
    if (!box_i.overlaps(box_j, aabb_margin)) {
        box_filtered_pairs_.fetch_add(1);
        continue;
    }
}
```

**改後**:
```cpp
if (aabb_enabled) {
    // Tier 1: static envelope AABB
    TaskAABB box_i = computeActivityAABB(act_i_start_node, act_i_end_node, instance);
    TaskAABB box_j = computeActivityAABB(act_j_start_node, act_j_end_node, instance);
    if (!box_i.overlaps(box_j, aabb_margin)) {
        box_filtered_pairs_.fetch_add(1);
        continue;
    }
    
    // Tier 2: kinetic whole-arm AABB(t) — event-time analytical solve
    if (cascade_cfg.tier2_kinetic_enabled) {
        auto r2 = tpg::cascade::checkKineticWhole(
            act_i_start_node, act_i_end_node,
            act_j_start_node, act_j_end_node,
            instance, cascade_cfg, &cascade_stats);
        if (r2 == tpg::cascade::CascadeResult::PRUNE_TIER2) {
            tier2_filtered_pairs_.fetch_add(1);
            continue;
        }
    }
    
    // Tier 3: per-link AABB(t)
    if (cascade_cfg.tier3_per_link_enabled) {
        auto r3 = tpg::cascade::checkPerLink(
            act_i_start_node, act_i_end_node,
            act_j_start_node, act_j_end_node,
            instance, cascade_cfg, &cascade_stats);
        if (r3 == tpg::cascade::CascadeResult::PRUNE_TIER3) {
            tier3_filtered_pairs_.fetch_add(1);
            continue;
        }
    }
}
```

**注意**: 若 `checkKineticWhole` / `checkPerLink` API 名字跟你的實際 header 不一樣, 對照 Step 7 的 header 內容改函數名。

---

### Step 10. 重 catkin build + 再跑一次 benchmark

```bash
cd /root/catkin_ws
catkin build apex_mr
source devel/setup.bash

bash /tmp/benchmark_comparison_count.sh cliff stairs_rotated bridge
```

**預期**: 這次 `tier2_pairs` 跟 `tier3_pairs` 應該有非 0 數字。

**看核心表**:
```
Task                 Baseline FCL      KDS FCL        縮減      縮減率
cliff                     XXX,XXX      XX,XXX      -XXX,XXX      -XX.X%
stairs_rotated            XXX,XXX      XX,XXX      -XXX,XXX      -XX.X%
bridge                  X,XXX,XXX     XXX,XXX      -XXX,XXX      -XX.X%
```

**這就是老師想看的 headline number**。

---

## PHASE 4 — 加 wall-clock 計時 (~30 分)

### Step 11. 在 findCollisionDeps 前後加計時

**檔案**: `code_edit/adg.cpp`, `findCollisionDeps()` 呼叫的地方 (可能在 `init()` 或 `init_from_tpgs()`)

用 grep 找呼叫點:
```bash
grep -n "findCollisionDeps" code_edit/adg.cpp
```

**在呼叫前後包 timer**:
```cpp
auto t_cd_start = std::chrono::high_resolution_clock::now();
findCollisionDeps(instance, reached_t, skip_sametask);
auto t_cd_end = std::chrono::high_resolution_clock::now();
double cd_ms = std::chrono::duration<double, std::milli>(t_cd_end - t_cd_start).count();
log("findCollisionDeps wall-clock: " + std::to_string(cd_ms) + " ms", LogLevel::HLINFO);
```

**Benchmark script 已經會 grep `ADG initialized ... in Xs`**, 但 `Xs` 是**整個 ADG 建構時間**(含 findCollisionDeps + 其他)。加 `findCollisionDeps wall-clock` log **只算純過濾/精算時間**, 對比更公平。

**修 script**: 在 `benchmark_comparison_count.sh` 加抓這行:
```bash
CD_MS=$(grep "findCollisionDeps wall-clock" $LOG | grep -oP '[\d.]+(?= ms)' || echo "?")
```

---

## PHASE 5 — 跑 9 場景完整 benchmark (~1 天)

### Step 12. 列出 9 場景 task 名稱

```bash
ls /root/catkin_ws/src/APEX-MR/config/lego_tasks/assembly_tasks/*.json
```

**9 場景對應** (根據 REHEARSAL_0717 Scene 1-9):
- panda_two, dual_gp4, panda_three_T1, panda_three_T2
- panda_four_bins_T1, panda_four_bins_T2, panda_four_bins_T3
- panda_four_T1, panda_four_T2

**確認 task 名稱跟 config 檔案對得上**, 若名字不同, 記下對照關係。

---

### Step 13. 跑全 9 場景 benchmark

```bash
bash /tmp/benchmark_comparison_count.sh panda_two dual_gp4 panda_three_T1 panda_three_T2 \
     panda_four_bins_T1 panda_four_bins_T2 panda_four_bins_T3 panda_four_T1 panda_four_T2
```

**預期 ~1.5 小時**。

**若某 task fail**: 抓 log, 可能是 task assignment ILP timeout, 加 `planning_time_limit:=30` 給更多時間。

---

### Step 14. 把 CSV 貼進 markdown 表 + 更新 slides

**CSV 轉 markdown**:
```bash
python3 <<PYEOF
import csv
with open("/tmp/comparison_count_results.csv") as f:
    reader = csv.DictReader(f)
    rows = list(reader)

tasks = {}
for row in rows:
    t = row['task']
    if t not in tasks:
        tasks[t] = {}
    tasks[t][row['config']] = row

print("| Task | Baseline FCL | KDS FCL | Wall-clock 縮減 | 比較次數縮減 |")
print("|------|-------------:|--------:|:---------------:|:------------:|")
for task, cfgs in tasks.items():
    if 'baseline' in cfgs and 'kds_full' in cfgs:
        try:
            base = int(cfgs['baseline']['final_fcl_calls'])
            kds = int(cfgs['kds_full']['final_fcl_calls'])
            base_ms = float(cfgs['baseline']['tpg_build_s']) * 1000
            kds_ms = float(cfgs['kds_full']['tpg_build_s']) * 1000
            print(f"| {task} | {base:,} | {kds:,} | {base_ms:.0f}→{kds_ms:.0f} ms ({base_ms/kds_ms:.2f}×) | {100*(base-kds)/base:.1f}% |")
        except: pass
PYEOF
```

**產出**貼進 SLIDES v46 的 Slide 8。

---

## PHASE 6 — Event queue slide + Update REHEARSAL (~1 天)

### Step 15. 加 Event queue slide 進 build.js

**位置**: 在現 Phase 2 slide (Page 9-10) 之後加一頁, 或作為附錄。

**內容範本** (可直接改 build.js):
```javascript
{
    let s = pres.addSlide();
    s.background = { color: C.bg };
    addTitleBar(s, "Event Queue — 3 層 KDS 存什麼", "Kim 1998 事件驅動精神的具體實現");
    
    // 3 個並排 card, 每 card 一個 tier
    const queues = [
        { title: "Tier 2 Queue", content: "整臂 AABB(t) 重疊起始時間 t*\n每對 activity pair 一個 event\nPop min-t → 精算 → 若 confirmed 過關進 Tier 3", color: C.deepBlue, x: 0.4 },
        { title: "Tier 3 Queue", content: "Per-link AABB(t) 重疊起始時間\n每對 hot link 一個 event\nPop min-t → 精算 → 若 confirmed 過關進 Phase 2", color: C.accent, x: 3.7 },
        { title: "Phase 2 Queue", content: "capsule 距離逼近閾值的預測 t\n(Lipschitz 保守下界算出)\nPop min-t → 呼叫 FCL 精算 → 若過關 push 下一 anchor", color: "8B5CF6", x: 7.0 },
    ];
    // ... (依 v44 build.js 的 pattern render)
}
```

**改 build.js → node build.js → 出 v46**。

---

### Step 16. Update REHEARSAL_0717.md Q&A

**加 Q14 (Event Queue)**:

```markdown
### Q14: Event queue 存什麼?

3 層各自的 event queue 存不同東西:

**Tier 2 queue**: 每對 activity pair 的**「整臂 AABB(t) 開始重疊」時間 t***。
Pop min-t → 若真重疊, 過關進 Tier 3。

**Tier 3 queue**: 每對 hot link 的**「per-link AABB(t) 開始重疊」時間**。
Pop min-t → 若真重疊, 過關進 Phase 2。

**Phase 2 queue**: 每對 hot link 的**「Lipschitz 距離下界降到閾值」時間**。
Pop min-t → 呼叫 FCL 精算 → 若過關, push 下一 Lipschitz anchor 進 queue。

**KDS 精神**: 不掃時間, 由 min-heap event pop 驅動, 只在真需要的 t 做事。
```

---

## PHASE 7 — Phase 2 tuning: capsule 半徑 + precompute cache (~3 天)

### Step 17. 掃 capsule 半徑 4/6/8/10 cm

```bash
# 新 script scripts/capsule_sensitivity.sh
for RADIUS in 0.04 0.06 0.08 0.10 0.15; do
    for TASK in cliff stairs_rotated bridge; do
        bash /tmp/benchmark_comparison_count.sh $TASK capsule_radius:=$RADIUS
    done
done
```

**目標**: 找 bridge **誤判 <10%** 時的半徑。

---

### Step 18. Port precompute cache 從 dist_kds.cpp 到 APEX-MR

**參考檔**: `kds_docker_bench/dist_kds.cpp`

**要 port 的 3 個 piece**:
1. `KDSCache` class (存 d(t) 表)
2. `precomputeDistances(...)` 函數
3. 在 Phase 2 內部先查 cache 再算距離

**位置**: 加進 `code_edit/kinetic_cascade/kinetic_cascade.cpp` 或新 file `phase2_cache.cpp`。

**預期效果**: bridge 加速從 1.00× → 1.2-1.5×。

---

## PHASE 8 — 擴 task set 到 8-12 個 (~2 天)

### Step 19. 準備新 task

**現有 3 lego task**: cliff / stairs_rotated / bridge
**加**:
- tower (簡單積木塔, medium)
- faucet (需精細對位, medium)
- vessel (容器, large)
- 從 mr-shortcut 移植 3-4 個 non-lego task

**每 task 需要**:
- `config/lego_tasks/assembly_tasks/<name>.json`
- 相關 URDF (若非 Panda)

---

### Step 20. 跑 full sensitivity, 出 IROS 論文表格

```bash
# 8-12 個 task × 5 個 capsule 半徑 × 2 個 config (baseline + kds)
bash /tmp/full_sensitivity.sh
```

**產出**:
1. **比較次數對比表** (8-12 task × baseline vs KDS)
2. **Wall-clock speedup 表**
3. **Capsule sensitivity 曲線** (半徑 vs 誤判率 vs 加速)
4. **Per-tier 貢獻分解表** (Tier 1/2/3/Phase 2 各自秒殺多少)

---

## PHASE 9 — 論文草稿 (~2 週)

### Step 21. IROS 論文 outline

**8 pages, 目標 Mar 1, 2027 submit**:

- **§1 Introduction** (0.75p): 多臂 collision 是 TPG bottleneck, KDS 幾何過濾解方
- **§2 Related work** (0.75p): Kim 1998 KDS + TPG (Kwon 2024) + VAMP-MR (Huang 2026) + AABB 
- **§3 Method** (2.5p):
  - 3.1 Preliminaries (TPG, ADG, activity pair)
  - 3.2 3-Tier AABB Cascade (Tier 1/2/3 各自幾何 + event queue)
  - 3.3 Phase 2 Distance-KDS (Lipschitz + skip)
  - 3.4 Integration into APEX-MR
- **§4 Experiments** (3p):
  - 4.1 比較次數對比 (核心表)
  - 4.2 Wall-clock speedup
  - 4.3 Per-tier 貢獻分解
  - 4.4 Capsule sensitivity
  - 4.5 8-12 task scaling
- **§5 Discussion** (0.5p): limitation (Panda only, tuning) + future work
- **§6 Conclusion** (0.5p)

---

## 卡住時怎麼辦

**編譯錯誤**: 抓 error 訊息前 20 行, 貼給我。

**Benchmark script 抓不到數字**: 打開 `/tmp/cc_<task>_<config>.log`, grep `KDS_STATS` 或 `Collision check stats`, 貼給我。

**Tier 2/3 API 不對**: 打開 `code_edit/kinetic_cascade/kinetic_cascade.h`, 貼函數 signature 給我, 我改 Step 9 的 diff。

**Task 跑不完 (ILP timeout)**: `planning_time_limit:=30` 或 `:=60`。

**論文寫不下去**: 從 §4 Experiments 的核心表格開始寫圖 caption, 反推 §3 method 該怎麼描述。

---

## 檢查點 (每完成一個 phase 停下來看看)

- **Phase 1 完 (Step 3)**: 有無編譯錯誤
- **Phase 2 完 (Step 6)**: CSV 有兩行, baseline vs kds_full 差距明顯
- **Phase 3 完 (Step 10)**: Tier 2/3 counter 有非 0 值, 縮減率 >60%
- **Phase 4 完 (Step 11)**: wall-clock 有 log, 跟 filter rate 對得上
- **Phase 5 完 (Step 14)**: 9 場景表格出爐, 可貼進 slides
- **Phase 6 完 (Step 16)**: v46 slides + REHEARSAL Q14 更新
- **Phase 7 完 (Step 18)**: bridge 加速 ≥1.2×
- **Phase 8 完 (Step 20)**: 8-12 task 完整 sensitivity
- **Phase 9 完 (Step 21)**: 論文 draft 準備 submit

---

## 給老師下次 meeting 的預告

**做完 Phase 5 (Step 14) 就可以開會**:

> 「老師, 我這週補的:
> 1. **比較次數對比表** (Feedback #3+#4): 9 場景 baseline vs KDS, 縮減 XX%~YY%
> 2. **Wall-clock 補齊** (Feedback #2): 每場景 baseline ms → KDS ms → speedup
> 3. **Event queue slide** (Feedback #1): 3 層各自存什麼, event-driven pop 流程
> 4. **Conference deadline** (Feedback #5): 主投 IROS 2027 Mar 1, backup RA-L rolling
>
> 下週 Phase 2 tuning, 目標 bridge 加速回到 1.2×+。」

---

## 附註: 現有基礎設施盤點

**已在的 counter** (`adg.h`):
- `col_hit_count_`, `col_miss_count_`, `col_total_count_` (FCL 呼叫統計)
- `box_filtered_pairs_` (Tier 1 靜態 AABB 秒殺)

**7/17 patch 新增**:
- `baseline_waypoint_pairs_` (理論總 FCL, 對比用)
- `tier2_filtered_pairs_`, `tier3_filtered_pairs_`
- `phase2_skipped_waypoints_`

**已在的 scaffold** (待 integrate):
- `kinetic_cascade/kinetic_cascade.h/cpp` (Tier 2/3 演算法 skeleton)
- `kds_docker_bench/dist_kds.cpp` (Phase 2 precompute cache, Route B 已驗)
- `kds_narrow_phase.hpp` (VAMP-MR patch 用)

**現有 benchmark script**:
- `scripts/margin_sensitivity.sh` (參考模板)
- `scripts/benchmark_comparison_count.sh` (7/17 新加)
- `scripts/fair_benchmark_vamp_mr.py` (Route B 版, 可 copy)

**下 2 週工作**: 把上面的 scaffold **integrate 起來**, 不用寫新演算法。
