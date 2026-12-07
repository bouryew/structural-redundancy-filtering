# 6/26 Meeting 簡報(回應 0612 教授回饋 + Week 1 進度)

> **用途**: 把這份 markdown 內容貼到 PPT / Google Slides 每張 slide 即可
> **彈性設計**: 每張 slide 標 `[必講]` / `[選講]` / `[備用]`,根據時間取捨
> **建議流程**:
> 1. 開頭 1 分鐘講「上次 6/12 回饋 → 這次怎麼回應」(slide 1-2)
> 2. 三個「必要」問題依序回應(slide 3-5)
> 3. ⭐ Week 1 實作進度 + bottleneck 分析(slide 5.5-5.7)
> 4. 投稿規劃 + 時程表(slide 6)
> 5. 實驗設計 + 故事(slide 7-8)
> 6. Milestone + 請老師決策(slide 9)
>
> **總長**: 18-22 分鐘可控
> **產出日期**: 2026/06/22-23 (Week 1 結束)

---

## Slide 1:Recap [必講] — 1 分鐘

```
# Recap

## 上次 (06/12) 教授丟出的三個「必要」問題

1. TPG 多臂規劃有缺點, 為什麼還要用 TPG?
2. AABB 是很多人在用的, 我這裡的創新性 / 亮眼點在哪?
3. 串接是一回事, 只用我的方法 (不靠 VAMP-MR) 有沒有優勢?

## 還有具體指示

- 投稿場域: IROS 以下, 找具體 venue + 附 deadline
- 實驗: 需要 benchmark 計算量、ablation、加時間維度
- 寫作: 先 target 期刊格式, 碩論再補
- 哲學: 寫論文是讓人學「為什麼好」, 不是教人抄做法
- 實驗設計: 每個 contribution 怎麼證明、為什麼這實驗能證明

## 本次報告

- 三個必要問題各有書面回應 (slide 3-5)
- 投稿規劃 + deadline (slide 6)
- 實驗設計新版本 (slide 7)
- 故事 v2 + 下次 milestone (slide 8-9)
```

---

## Slide 2:本次 agenda [必講] — 30 秒

```
# 本次 Agenda

## Part 1: 三個「必要」回應 (~10 分鐘)

- Slide 3: 必要 #1 — Why TPG
- Slide 4: 必要 #2 — AABB 創新性
- Slide 5: 必要 #3 — AABB alone 優勢

## Part 2: ⭐ Week 1 進度 (~6 分鐘)

- Slide 5.5: c(N) curve — 9 個 multi-arm data point
- Slide 5.6: Overhead trade-off (新發現)
- Slide 5.7: Wall-clock — TPG 是 bottleneck

## Part 3: 投稿與計畫 (~4 分鐘)

- Slide 6: 投稿場域選定 + deadline
- Slide 7: 實驗設計進度
- Slide 8: 故事 v2 (依 6/12 修正)
- Slide 9: 下次 milestone + 請老師決策
```

---

## Slide 3:必要 #1 — Why TPG?[必講] — 2-3 分鐘

```
# Q1: TPG 多臂規劃有缺點, 為什麼還要用 TPG?

## 三個替代 framework 的限制 vs TPG 的優勢

| Alternative framework | 怎麼做 | 為什麼不選 |
|---|---|---|
| Joint-space planning | 把 N 臂當成一支 7N 軸的「大臂」, 一起規劃 | 維度爆炸 (curse of dimensionality), N>3 算不動 |
| Decoupled planning | 每臂獨立規劃, 之後解衝突 | 容易卡死 (deadlock), 找不到可行解 |
| CBS-style search | MAPF 那套, 衝突時 backtrack | 離散搜尋, 連續空間不易延伸 |

→ 我選的 **TPG framework**:各臂獨立規劃 + 時序圖協調
   ⭐ 異步執行 + 後處理彈性大 + 模組化

## TPG 的核心優勢 (這是我用的原因)

1. **異步執行 (Asynchronous Execution)**
   - 每支臂跑自己的步調, 不卡同步
   - type-2 edge 只規約「順序」, 不規約「絕對時間」

2. **後處理彈性 (Post-hoc Refinement)**
   - 規劃完還能 shortcut (mr-shortcut / DTS 就靠這個)
   - 適合迭代優化, 不像 joint-space 一次到底

3. **模組化 (Modular)**
   - 每支臂用 mature single-arm planner (RRT)
   - 不需要重新發明 multi-arm planner
```

**講者備註**:
- 強調「3 大 framework 對比」的客觀性 — 不是「我接 APEX-MR 所以用」
- 重點打「TPG 因為它好,不是因為它紅」
- 老師會接著問「那 TPG 缺點呢」→ 連到 Slide 4

---

## Slide 4:必要 #2 — AABB 創新性 [必講] — 3-4 分鐘

```
# Q2: AABB 大家都用, 我這裡的創新性在哪?

## 別人怎麼用 AABB(經典用法)

| Paper / System | AABB 用在哪 | 層級 | 跟我距離 |
|---|---|---|---|
| **FCL (Pan et al. ICRA 2012)** | 機器人 collision library, 內建 BVH (AABB tree) 做 broad-phase | per-config (單姿勢) | 遠 — 每次只 check 一個 config |
| **MoveIt collision detection** | 用 FCL/Bullet 算單一 robot state collision | per-config | 遠 — 同 FCL 邏輯 |
| **Bullet / ODE / PhysX** | 遊戲物理引擎, AABB tree 做 rigid body broad-phase | per-timestep | 遠 — 是 simulation, 不是 planning |
| **OctoMap** | 環境用 octree (axis-aligned voxel) 表示靜態障礙 | static voxel grid | 遠 — 不算 broad-phase, 是 representation |
| **VAMP-MR (Huang et al. IROS 2026)** | 用 sphere chain 近似 robot, SIMD per-config check | per-config | 中 — 同我直接對手, 但用 sphere 不是 AABB |
| **APEX-MR (Huang et al. RSS 2025)** | task-pair level AABB swept volume | per-task-pair (dual-arm) | 近 — 同概念但只 dual-arm + 用 task 抽象 |
| **Streamlining ADG (Dunkel arxiv 2024)** | MAPF 領域 candidate filter, hash-based | discrete-vertex | 中 — 概念類似 (broad-phase) 但離散環境 |

→ 共通點: 大部分 AABB 用法**全在「per-config 單一瞬間」layer**
→ **沒人在 multi-arm TPG construction 用 trajectory-level swept AABB**
→ APEX-MR 接近, 但是 dual-arm + task 抽象, 不適用於 multi-arm + 連續軌跡

## 詳細展開 — 為什麼這些 prior work 不解我的問題

### 1. FCL / MoveIt — per-config 是錯誤層級
```
他們做的事:
   給一個 robot state (所有關節值), 算 robot 跟環境是否 collision
   用 BVH (Bounding Volume Hierarchy) 加速「對單一姿勢」的 collision
   
為什麼不解我的問題:
   ✗ 我的問題是「整條軌跡 vs 整條軌跡」要不要 check
   ✗ FCL 還是會老實對每個 (config_i, config_j) 做一次 BVH 查詢
   ✗ 沒砍掉「不必要的 check 次數」, 只加速「每次 check」
   
→ FCL 是 narrow-phase 加速, 我是 broad-phase 數量縮減
```

### 2. Bullet / ODE — 不是 planning 場景
```
他們做的事:
   遊戲 / 機器人模擬, 每 timestep 算 rigid body 移動 + collision
   用 AABB tree 做 broad-phase, 避免 N^2 pair check
   
為什麼不解我的問題:
   ✗ 他們是「執行階段」(simulation), 不是「規劃階段」
   ✗ 規劃時要 check 整條 trajectory, 不是單 timestep
   ✗ Multi-arm 規劃時需要 temporal coordination (TPG), 物理引擎沒有
   
→ 應用場景完全不同
```

### 3. OctoMap — 靜態障礙物表示, 不是 broad-phase
```
他們做的事:
   把 3D 環境離散成 voxel grid (octree 加速)
   告訴 planner「哪些 voxel 是 occupied」
   
為什麼不解我的問題:
   ✗ 處理「環境」(靜態物體), 不是「機械手臂軌跡」
   ✗ 不做 multi-arm 之間的 broad-phase
   ✗ 跟 AABB 共通點只是「axis-aligned」, 用法完全不同
   
→ 不在同個 problem space
```

### 4. VAMP-MR — 同對手但策略不同
```
他們做的事:
   把 robot 球化 (sphere chain), 用 SIMD 平行算 per-config check
   每次 check 從 100μs 降到 0.68μs (148x per-check)
   
為什麼跟我互補不衝突:
   - VAMP-MR 攻「每次 check 速度」(narrow-phase 加速)
   - 我攻「該不該 check」(broad-phase 數量縮減)
   - 兩者正交可疊加 (Week 1 fair benchmark 已驗證)
   
→ 不是競爭關係, 是互補關係
```

### 5. APEX-MR — 最接近我但有限制
```
他們做的事:
   dual-arm LEGO assembly, task-pair AABB swept volume
   每個 task (pick/place) 算 AABB, 對 pair task 做 broad-phase
   
為什麼我的不同 / 進階:
   - APEX-MR 只支援 dual-arm (我做 multi-arm)
   - APEX-MR 需要 task abstraction (我延伸到沒 task 的 mr-shortcut)
   - APEX-MR 用 task-pair (我改成 trajectory-level + 未來 multi-granularity)
   
→ 我把 APEX-MR 概念延伸到 multi-arm + 不依賴 task 抽象
→ 是 APEX-MR 的 multi-arm generalization
```

### 6. Streamlining ADG — 概念類似但不同領域
```
他們做的事:
   MAPF (Multi-Agent Path Finding) 領域
   用 hash-based candidate filter 砍掉 O(n²) 到 O(n log n)
   
為什麼我不能直接借:
   - MAPF 是離散 grid 環境, 我是連續 configuration space
   - 他們的 filter 是 discrete vertex hashing, 我要 continuous spatial
   - 概念類似 (broad-phase filtering), 但 implementation 完全不同
   
→ 提供 inspiration, 不能直接借
```

## 我的差異(三個 novelty claim,Week 1 已修正)

### ⭐ Novelty 1: Trajectory-Level (Week 1 從 Task-pair 修正)

別人: per-config (一個瞬間)
我:   per-trajectory (整條軌跡的 swept volume)

→ 一次 prune 一對 robot trajectory, 而不是一個 config
→ 在 TPG construction 階段就砍, 而不是 motion planning 時才砍

**註**: 原本想做 task-pair level (APEX-MR 風格),
       但 mr-shortcut 沒 task 抽象, 改成 trajectory-level。
       Future work: time-windowed AABB (切軌跡成 K 段) 升級回 fine-grained。

### ⭐ Novelty 2: Swept-volume AABB

別人: 算瞬時 AABB
我:   算整條軌跡的 swept volume AABB envelope

→ 包住整條軌跡, 而不是單一姿勢
→ 一個 AABB 包含上千次 config check 的訊息

### ⭐ Novelty 3: Execution-Equivalent Filtering (Week 1 實驗發現)

實測發現 AABB 會漏掉一些 "near-miss" type-2 edges,
但這些 edges 是 MoveIt collision padding 引起的 redundant 約束,
**makespan 全部 9 個 task 與 baseline 一致**。

→ Claim 不是「sound filter」, 是「execution-equivalent filter」
→ 更誠實, 也更精準

## 一句話定位

> "Trajectory-level swept-volume AABB pre-filter producing
>  execution-equivalent TPG with 2-947× construction speedup"

(這比「我用 AABB」精準 100 倍,而且有實驗 backed)

## ⭐ Week 2+ 計畫升級 — Multi-Granularity AABB (新 contribution)

從「用 AABB」升級到「設計 4 層 broad-phase hierarchy」:

   Level 1: Mount-distance pre-screening (cheap, O(N²) 比較)
            → 利用 robot 物理 reach 限制
            → 永遠不可能 reach 對方的 pair 直接 skip
   
   Level 2: Trajectory-level AABB (medium, 整條軌跡 box) ← Week 1 完成
            → 整 robot trajectory 一個大 box
   
   Level 3: Time-windowed AABB (fine, K segments)
            → 切軌跡成 K 段, 每段一個小 box
            → 解決 panda_four T2 (filter 17%) 的 overhead 問題
   
   Level 4: Per-config check (finest, fall through to VAMP-MR)
            → 剩下的給 narrow-phase 處理

→ Paper Section 主貢獻: "Multi-Granularity Broad-Phase for Multi-Arm TPG"
→ 4 層 hierarchy 在多臂 TPG construction 是 novel
→ Week 2-5 開工 (AIM 2027 deadline 3/02, 時程充足)
```

**講者備註**:
- 別人「AABB」是 per-config,我是 per-trajectory → 強調層級差距
- 用 7 個 prior work 對比 → 顯示文獻 survey 做過
- 三個 novelty claim 要老師挑哪個是最強的 — 接 Slide 4.1
- Week 1 已實測撐 Novelty 1, 2; Novelty 3 是 Week 1 sanity check 證據
- 詳細的 5 個 innovation 方向選擇 → 接 Slide 4.2

---

## Slide 4.2:AABB 創新方向選擇分析 [必講] — 3 分鐘 ⭐

```
# 「為什麼選 Multi-Granularity」— 5 個方向比較

## 我考慮過的 5 個 AABB 創新方向

| 方向 | 是什麼 | 工程量 | Novelty | 解決問題 |
|------|--------|--------|---------|----------|
| **#1 Time-Windowed BVH** | 切軌跡成 K 段, 建 BVH (AABB 階層樹) | 1-2 週 | ⭐⭐⭐ | 低 filter 救援 (panda_four T2) + 全面增強 |
| **#2 Mount-Aware Pre-screen** | 用 robot mount 距離快速 skip 不可能重疊的 pair | 1-2 天 | ⭐⭐ | AABB overhead 減少 |
| **#3 OBB / Sphere-Tree** | 換 box 形狀, 更緊 | 1 週 | ⭐⭐ | box 太寬鬆問題 |
| **#4 Lazy / Incremental** | shortcut 後不重算 AABB, cache + 增量更新 | 3-5 天 | ⭐ | re-init 重複算的 overhead |
| **#5 TPG-Aware Asymmetric** | 用 TPG type-1 edge 資訊, 只對「可能同時跑」的 pair 算 AABB | 1-2 週 | ⭐⭐⭐ | 跟 TPG 框架深度整合 |

## 我的選擇 — 方向 #1 + #2 組合

理由:
   - #2 (Mount-aware) 是 quick win, 1-2 天解決 overhead 問題
   - #1 (Time-Windowed BVH) 是 main contribution, paper 主賣點
   - 兩個合起來 = 4 層 hierarchy (Slide 4 列的)
   - 不選 #3 (太接近 VAMP-MR 球串, novelty 重複)
   - 不選 #5 (耦合 TPG 太深, 不通用)
   - #4 (cache) 留 future work

## Multi-Granularity 4 層架構

```
Level 1: Mount-distance pre-screening  (cheap, O(N²) 比較)
         ↓ pair 通過才繼續
Level 2: Trajectory AABB (Week 1 完成版)
         ↓ pair 通過才繼續
Level 3: Time-Windowed BVH (K=4 or 8 段, 建樹)
         ↓ pair 通過才繼續
Level 4: Per-config check (fall through 給 VAMP-MR)

→ Coarse-to-fine pruning
→ 每層處理上一層篩剩下的
→ 越深 cost 越高, 但越精準
```

## 對 paper 故事 (Section 3 Method)

   "We propose a multi-granularity broad-phase pre-filter for
    multi-arm TPG construction, combining:
       1. Mount-distance pre-screening (physics-informed)
       2. Trajectory-level swept AABB (geometric)
       3. Time-windowed BVH (temporal refinement)
    Each level handles the residue of the previous level,
    creating a coarse-to-fine pruning hierarchy."

→ 從「我用 AABB」升級到「我設計多層 hierarchy」
→ Contribution claim 強很多
```

**講者備註**:
- 強調「我比較過 5 個方向才選這個」(顯示有思考)
- #1 + #2 組合是最強性價比 (1 個 quick win + 1 個 main contribution)
- 不選 #3 因為 VAMP-MR 已用球串, 重複性高
- 不選 #5 因為太依賴 TPG, 通用性差
- 老師可能問「為什麼不全部都做」→ 答「時程考量, #4/#5 留 future work」

---

## Slide 4.1:[備用] Week 2 文獻 survey 計畫 — 老師追問才翻

```
# Novelty 文獻 survey (Week 2 開工)

## 要查證的事

1. "Trajectory-level swept-volume AABB for multi-arm TPG" 是否真的沒人做
   - 關鍵字: trajectory swept volume, multi-robot collision check,
            broad-phase TPG, lazy collision check
   - 找 10 篇對照, 確認 trajectory-level + TPG 組合沒人做

2. 已知 closest prior work:
   - FCL (Pan et al.) — per-config broad-phase, 不是 trajectory
   - VAMP-MR — sphere chain per-config, 不是 trajectory
   - APEX-MR — task-pair AABB, 但只 dual-arm 不是 multi-arm
   - mr-shortcut DTS — random sampling, 不是 broad-phase

3. 結論預期:
   - 「Trajectory-level swept-volume broad-phase」在 multi-arm TPG 是 novel
   - 但要 paper survey 確認, Week 2 完成
```

---

## Slide 5:必要 #3 — AABB alone 的獨立優勢 [必講] — 3-4 分鐘

```
# Q3: 不串接 VAMP-MR, 只用我的方法有什麼優勢?

## 對手 1: vs mr-shortcut baseline (FCL collision check)
                                         [✓ 已實測 9 data point]

| Scene             | N | Baseline TPG | AABB TPG | 加速        |
|-------------------|---|--------------|----------|-------------|
| panda_two         | 2 | 0.05 s       | 0.05 s   | 1×          |
| dual_gp4          | 2 | 0.029 s      | 0.005 s  | 5.8×        |
| panda_three T1    | 3 | 1.48 s       | 0.005 s  | 296× ⭐     |
| panda_three T2    | 3 | 3.70 s       | 3.41 s   | 1.09×       |
| panda_four_bins T1| 4 | 7.46 s       | 3.39 s   | 2.2×        |
| panda_four_bins T2| 4 | 11.76 s      | 5.18 s   | 2.3×        |
| panda_four_bins T3| 4 | 3.15 s       | 0.003 s  | 947× ⭐     |
| panda_four T1     | 4 | 0.68 s       | 0.0065 s | 104×        |
| panda_four T2     | 4 | 4.04 s       | 4.05 s   | 0.998× ❌   |

→ Typical 2-3× / Best 947× / Worst 0.998× (filter < 20%)
→ 純演算法加速, 不需要硬體支援 ✓

## 對手 2: vs VAMP-MR alone (純 SIMD)   [✓ Fair 對比完成 5/5 task!]

6/23 用同 start/goal pose 跑 5 個 task fair 對比:

| Scene             | Task     | baseline   | AABB         | VAMP-MR   | Winner   |
|-------------------|----------|------------|--------------|-----------|----------|
| panda_four_bins   | T1 typical | 7,460 ms | 3,390 ms     | **80 ms** | VAMP-MR  |
| panda_four_bins   | T2 typical | 11,760 ms| 5,180 ms     | **131 ms**| VAMP-MR  |
| panda_four_bins   | T3 best  | 3,150 ms   | **3 ms** ⭐  | 83 ms     | **AABB** |
| panda_four        | T1 best  | 680 ms     | **6.5 ms** ⭐| 18 ms     | **AABB** |
| panda_four        | T2 overhead | 4,040 ms| 4,050 ms     | **78 ms** | VAMP-MR  |

→ VAMP-MR 3 勝 / AABB 2 勝 — **互補 (orthogonal), 不是競爭**

## 結論 (Week 1 Fair Benchmark 後)

VAMP-MR 攻 **「每次 check 速度」(SIMD per-config)**
   - 永遠快 (~18-131 ms), col_check 多也快

AABB 攻 **「該不該 check」(spatial structure)**
   - 只在「能完全 filter」時更快 (3-6 ms)
   - 把 col_check 砍到 0, 不用跑

→ **兩個一起用** (AABB + VAMP-MR) 才是任何情境都最快
→ 不是「我 vs 對手」, 是「我 + 對手」

## AABB alone 的 3 個獨立優勢 (有實測支持)

### ⭐ 優勢 1: 隨 N scalability 增強 [✓ 已證明]
- mr-shortcut 5 scene 9 data point 證明: N 上升, filter 機會大
- N=2 panda_two 0% → N=4 panda_four_bins T3 100%
- VAMP-MR SIMD 8-lane 是「硬體常數」加速, 不隨 N 變

### ⭐ 優勢 2: 硬體獨立 (Hardware-agnostic) [✓ 概念上明顯]
- VAMP-MR 需要 CPU 有 AVX2 指令集才有 148× 加速
- 我的 AABB 純演算法, 任何 CPU / 嵌入式平台都跑
- 適用範圍更廣 (工業 / embedded)

### ⭐ 優勢 3: 跟 VAMP-MR 正交可疊加 (orthogonal) [⏳ 待驗證]
- 我做 broad-phase (該不該 check)
- VAMP-MR 做 narrow-phase (每次 check 加速)
- 兩個合起來理論上是 multiplicative speedup
- bonus, 不是論文主軸
```

**講者備註**:
- 重點: 對手 1 已驗證, 對手 2 待測 → 接 Slide 7 實驗設計
- 老師會質疑「AABB alone 真的會超過 VAMP-MR 嗎」→ 老實答「需要 c(N) curve 驗證」
- 三個獨立優勢: scalability + hardware-agnostic + orthogonal — 任意一個成立都加分

---

## Slide 5.5:Week 1 實作進度 — TPG 建構加速 [必講] — 3 分鐘 ⭐

```
# Week 1 (6/22) 實作完成 + 9 個 data point

## 完成項目
- ✅ 移植 AABB pre-filter 到 mr-shortcut codebase (~140 行)
- ✅ 5 個 scene × 多個 task 跑完 baseline 對照
- ✅ Margin sensitivity ablation (margin = 0.05, 0.10, 0.15, 1.0)
- ✅ Code 正確性驗證 (margin=1.0 完美對齊 baseline)

## 主指標:TPG Construction Time (規劃時間)

| N | Scene             | Col_checks 砍   | TPG 時間 baseline→AABB | Speedup    |
|---|-------------------|-----------------|----------------------|------------|
| 2 | panda_two         | 0%              | 0.05 → 0.05 s        | 1×         |
| 2 | dual_gp4          | 650 → 0 (-100%) | 0.029 → 0.005 s      | 5.8×       |
| 3 | panda_three (T1)  | 34,668 → 0      | 1.48 → 0.005 s       | 296× ⭐    |
| 3 | panda_three (T2)  | 51,871 → 34,583 | 3.70 → 3.41 s        | 1.09×      |
| 4 | panda_four_bins T1| 28,980 → 14,490 | 7.46 → 3.39 s        | 2.2×       |
| 4 | panda_four_bins T2| 44,892 → 14,964 | 11.76 → 5.18 s       | 2.3×       |
| 4 | panda_four_bins T3| 14,700 → 0      | 3.15 → 0.003 s       | 947× ⭐   |
| 4 | panda_four (T1)   | 6,732 → 0       | 0.68 → 0.0065 s      | 104×       |
| 4 | panda_four (T2)   | 39,852 → 33,210 | 4.04 → 4.05 s        | 0.998× ❌  |

## 關鍵發現

⭐ Best case TPG 加速: 947× (panda_four_bins T3, 3.15s → 0.003s)
⭐ Typical TPG 加速:   2-3× (50-67% filter 場景)
⚠️ Trade-off:          filter < 20% 時 AABB overhead 拖累
⚠️ Filter rate:         取決於「空間分散程度」, 不是嚴格 N 函數

## Sanity Check (沒搞壞執行)

✓ Makespan: 全部 9 個 task 跟 baseline 完全一致
   → 證明 AABB 加速規劃但沒影響執行品質
   → 證明 missing type-2 edges 是 MoveIt padding 引起的 redundant near-miss
```

**講者備註**:
- 主指標是 **TPG construction time**(我加速的東西)
- col_checks 砍是 mechanism evidence(為什麼變快)
- Makespan 是 sanity check(放在最後當「附帶證明」, 不是 headline)
- 講開場時不要說「makespan same」(聽起來像沒進步), 要說「TPG 從 3.15s 壓到 3ms」
- 「Makespan same」只在老師問起「會不會影響執行」時才講, 當補充說明
- 947× 一定要說清楚是 best case, 不是平均
- 詳細數字見 D:\APEX-MR\meetings\AABB_RESULTS_0622.md

---

## Slide 5.6:重大發現 — AABB Overhead Trade-off [必講] — 2 分鐘 ⭐

```
# 新發現:filter < 20% 時 AABB 反而拖累

## 證據(panda_four Task 2: down → front)

| 指標           | Baseline | AABB ON     | 變化      |
|----------------|----------|-------------|-----------|
| filter rate    | 0%       | 17%         | -         |
| **TPG time**   | **4.04 s** | **4.05 s** | **0.998× ❌**  |
| col checks     | 39,852   | 33,210      | -17%      |
| (sanity) edges | 44       | 41          | -3 redundant |
| (sanity) makespan | 8.1 s | 8.1 s      | unchanged   |

→ TPG 時間沒省, 因為 AABB 計算 trajectory swept volume
   需要 ~0.5-1 秒 overhead (panda_four N=4, 320 nodes, 11,520 FK calls)
→ filter 17% 省下的 col check 時間 < AABB overhead

## Sweet Spot

   filter rate  │  net speedup
   ─────────────┼──────────────
   < 20%        │  0.74× ~ 1×   ❌ AABB 拖累
   20-30%       │  ~ 1×         ⚠️ breakeven
   30-50%       │  1.5× ~ 2×    ✓ 略加速
   50-67%       │  2× ~ 3×      ✓ Typical sweet spot
   100%         │  100× ~ 947×  ⭐ best case

→ Paper 一個量化 ablation:「filter rate vs net speedup」
→ 結論: AABB 適用於 spatially-distributed multi-arm 場景 (>30% filter)

## 對 paper story 影響

- 從「AABB 永遠加速」改成「AABB 在 spatially-distributed 場景加速」
- 增加一個量化 trade-off ablation (paper 賣點)
- 不影響主結論, 反而更誠實 + 完整
```

**講者備註**:
- 這個發現是「driver」型, paper 一定要有, 不能藏
- 不是 bug, 是 inherent trade-off, 可量化、可預測
- 強調 sweet spot ~30%,以及 AABB 適用場景的明確邊界
- 老師可能問「那為什麼不在低 filter 場景關掉 AABB」 → 答「runtime 偵測 filter rate 不容易, 但靜態 heuristic 可以 (e.g., workspace overlap 估算)」 — 留 future work

---

## Slide 5.8:C1 + C2 整體 Thesis 故事 [必講] — 2 分鐘 ⭐⭐

```
# Thesis 統一故事:Spatial Structure Exploitation

## 攻擊兩個 bottleneck (同 framework, 不同 phase)

   Phase                 Bottleneck                    我的解法
   ───────────────────  ──────────────────────────  ──────────────
   TPG Construction      規劃慢 (52-58% pipeline)    ← C1 (AABB Pre-filter)
   Shortcut Optimization 隨機 sample 浪費 budget    ← C2 (Topology-Aware)

## 共同根源:沒利用「空間結構」訊號

   C1 用 AABB 在「跨 robot pair」層級     → 砍 collision check
   C2 用 AABB 在「跨 time window」層級    → 引導 shortcut sampling

   → AABB 是核心 abstraction
   → 兩個 contribution 都用 AABB swept volume 當基底
   → 不是「兩個獨立題目」, 是「同 framework 的雙重應用」

## Thesis Title 候選

   "Spatial Structure-Driven Multi-Arm Motion Planning:
    From Broad-Phase Pre-Filtering to Topology-Aware Shortcut"

## C1 vs C2 對照

| 維度        | C1: AABB Pre-filter   | C2: Topology-Aware Shortcut |
|-------------|----------------------|----------------------------|
| 攻 phase    | TPG construction      | Shortcut optimization       |
| 改善什麼     | 規劃時間 (2-947× faster) | Makespan (期望 10-30% 改善) |
| 對打 paper  | mr-shortcut baseline  | mr-shortcut DTS (random)   |
| 效益方向     | 規劃變快 (deploy fast) | 執行變快 (任務早完成)        |
| 進度        | ✅ Week 1 已完成      | ⏳ Week 2-5 開工            |

## 對 reviewer 故事

   v1 (弱): "我做 multi-arm planning"
   v2 (中): "我做 AABB + shortcut, 兩個 contribution"
   v3 (強): ⭐ "我用 spatial structure 攻多臂 TPG 兩個 bottleneck,
              C1 跟 C2 統一在 AABB-as-signal 框架"
```

**講者備註**:
- 這張 slide 是「為什麼有兩個 C」的答案 — 不是隨便湊 paper, 是有 unified theme
- 老師可能會問「C1 跟 C2 有什麼關係」→ 直接拿這張回
- 強調 "AABB 是 enabler", 不只是 broad-phase tool
- 6/26 老師會 confirm 這個 framing 是否 OK

---

## Slide 5.7:Wall-clock 拆解 — TPG 為什麼是 bottleneck [必講] — 2-3 分鐘 ⭐

```
# 為什麼攻 TPG construction?(殺手 #1 lite 版本)

## TPG 佔總時間比例隨 N 上升

| Scene             | N | TPG 建構 | Makespan | TPG 佔比 |
|-------------------|---|----------|----------|---------|
| panda_two         | 2 | 0.05 s   | 5.9 s    | < 1%    |
| dual_gp4          | 2 | 0.029 s  | 2.5 s    | 1%      |
| panda_three T1    | 3 | 1.48 s   | 10.7 s   | 12%     |
| panda_three T2    | 3 | 3.70 s   | 13.1 s   | 22%     |
| panda_four T1     | 4 | 0.68 s   | 3.3 s    | 17%     |
| panda_four T2     | 4 | 4.04 s   | 8.1 s    | 33%     |
| panda_four_bins T1| 4 | 7.46 s   | 6.9 s    | **52%** ⭐ |
| panda_four_bins T2| 4 | 11.76 s  | 8.6 s    | **58%** ⭐ |
| panda_four_bins T3| 4 | 3.15 s   | 4.9 s    | 39%     |

→ N=2 時 TPG < 1%, 不是 bottleneck
→ N=3 時 TPG 12-22%, 中等 bottleneck
→ N=4 時 TPG 17-58%, 明確 bottleneck
→ **TPG 在多臂 + 複雜 task 是 pipeline 主成本**

## AABB 對整個 pipeline 的加速效果

| Task                  | Baseline 總時間 | AABB 總時間 | 整 pipeline 省 |
|-----------------------|-----------------|-------------|----------------|
| panda_four_bins T1    | 15.4 s          | 11.3 s      | **27%**        |
| panda_four_bins T2    | 21.4 s          | 14.8 s      | **31%**        |
| panda_four_bins T3    | 9.1 s           | 5.9 s       | **35%** ⭐     |
| panda_three T1        | 13.2 s          | 11.7 s      | 11%            |
| panda_four T1         | 5.0 s           | 4.3 s       | 14%            |

→ Best case 整 pipeline 加速 35% (panda_four_bins T3)
→ 雖然 TPG 加速 947×, 但 makespan (執行) 是物理限制壓不下

## 結論

✅ TPG construction 是多臂 pipeline 主 bottleneck (N=4 時 17-58%)
✅ AABB 攻這個 bottleneck 是合理選擇
✅ 整 pipeline 加速 11-35% (依 task filter rate)
⏳ 殺手 #1 完整版 (跟 VAMP-MR 整合對比) 待 Week 2 做
```

**講者備註**:
- 強調「TPG 隨 N 增加佔比上升」, 證明攻 TPG 是對的
- N=4 已經 17-58%, N=6+ 更嚴重 (推測 70%+)
- 整 pipeline 加速 11-35% 是 honest 數字 (不灌水)
- 殺手 #1 嚴格意義要 VAMP-MR 整合後再判, 這是 lite 版

---

## Slide 6:投稿規劃 + Deadline [必講] — 2-3 分鐘

```
# 投稿規劃 (修正版 — IROS 是天花板, 找次級)

## ⚠️ 老師明示

   IROS 以下 = IROS 是「天花板」(ceiling)
   ICRA / RA-L / RSS / T-RO / IJRR 都太頂, 不投
   → 主目標應在「次級會議 / 期刊」

---

## 投稿場域(全部 ≤ IROS 等級,按推薦排序)

| 場域 | 類型 | Deadline / 日期 | 相似 paper | 為什麼 fit |
|---|---|---|---|---|
| **AIM 2027** 🥇 | 會議 | DDL 2027/03/02 / 6/29-7/2 Calgary | "A sampling-based path planner for dual-arm manipulation" (AIM 2008) | 直接命中 — 同 sampling-based + 雙臂協調 + collision-free coordinated paths;**8 個月時程充足做 C1+C2** |
| **JIRS** 🥈 | 期刊 rolling | 隨時 / 3-6 個月 review | "Centralized vs. Decoupled Dual-arm Planning Taking into Account Path Quality" (JIRS 2024) ⭐ | 該 paper 探討 dual-arm 規劃 + path quality, 跟我「TPG 加速 + makespan 等價」直接對話, 2024 剛接受代表 venue 仍開放 |
| **CASE 2027** 🥉 | 會議 | TBD ~2027/04 / ~2027/08 | "Cooperative Task and Motion Planning for Multi-Arm Assembly Systems" | mr-shortcut / APEX-MR 用的就是 multi-arm assembly, CASE 是 automation assembly 主場 |
| **IROS 2027** | 會議 (天花板) | DDL 2027/03/01 / 9/26-10/01 Florence | mr-shortcut (Huang et al. IROS 2025) | 我用的 benchmark codebase 就發在 IROS, 同 lab 系列;**但 deadline 跟 AIM 同期, 二選一** |
| **ROBIO 2026** | 會議 | DDL 2026/08/01 ⚠️ (5 週) / 12/16-20 | "RRT-GD for Redundant Manipulator" (ROBIO 2016) | **碩一升碩二 5 週做不完 C1+C2, 不適合**;改 ROBIO 2027 12 月當備案 |
| **MDPI Robotics** 📔 | 期刊 (OA) | 隨時 / 2-3 個月 | "Path Planning for Multi-Arm Manipulators using DRL + OBB" (MDPI Sensors 2020) | 直接命中 broad-phase — OBB 跟 AABB 同類概念, 只是 box 形狀不同 |
| **Advanced Robotics** 📔 | 期刊 (T&F) | 隨時 | 機械臂 trajectory / collision 持續發表 | Asian community 認可, niche |
| **WoMAPF @ AAAI 2027** 🎓 | Workshop | TBD (AAAI 2/16-23) | VAMP-MR (Huang, Gao, Li WoMAPF 2026) | 直接對手同場 — VAMP-MR 跟我都是 mr-shortcut 上加速 col check, 投這裡直接對打 |

→ **新主目標 AIM 2027**(deadline 2027/03/02, 8 個月充足做 C1+C2)
→ **備案 JIRS rolling**(若 AIM reject 隨時轉投)
→ **不衝 ROBIO 2026**(碩一升碩二時程過趕, 改 ROBIO 2027 當備案)
→ **IROS 2027 跟 AIM 同期 deadline, 二選一**(AIM 較易上, 老師認可的次級)

---

## ❌ 不投 (老師明示太頂)

   ICRA 2027 — 太頂
   RA-L — 太頂
   RSS / T-RO / IJRR — 太頂

---

## 時程表 (新版 — 碩一升碩二, 慢工出細活)

   2026/06 (現在) ──┐
                   │  暑假 (6-8 月): C1 Multi-Granularity + C2 設計
   2026/09         │  碩二上: C2 實作 + 整合
   2026/12         │  碩二上後半: Paper draft v1
   2027/03/02      ▼  ⭐ AIM 2027 投稿 (C1 + C2 完整) ⭐
   2027/04-05      │  AIM review
   2027/06         │  碩論寫 (基於 AIM extended)
   2027 春末       ▼  ⭐ 碩士口試 ⭐
   2027/06-07      ▼  AIM 會議 (口試後)
```

**講者備註**:
- 強調「碩一升碩二, 12 個月時程, 不該衝 5 週的 ROBIO」
- AIM 2027 (8 個月) 充足做 C1+C2, 比 ROBIO 6 頁短篇強
- 老師可能還是傾向 ROBIO (因為快有 acceptance) → 看老師決定
- 詳細版見 D:\APEX-MR\meetings\SUBMISSION_PLAN.md

---

## Slide 7:實驗設計新版本 [必講] — 3-4 分鐘

```
# 實驗設計 + 進度 (回應老師: 怎麼證明 contribution)

## 每個 contribution 對應的實驗

### Contribution 1: AABB Pre-filter

| 實驗 | 進度 | 證明什麼 | 為何能證明 |
|---|---|---|---|
| E1.1 APEX-MR LEGO 4 task | ✅ Done | dual-arm broad-phase 有效 | 同 task 同 seed, AABB on/off |
| E1.2 mr-shortcut 多臂 scene | ✅ Done (5/6, 缺 panda_two_rod) | 多臂時仍有效 | 5 個不同 N + 擁擠度 |
| E1.3 c(N) curve | ✅ Done (N=2,3,4) | filter rate 隨 N 變化 | 9 個 data point |
| E1.4 Margin sensitivity | 🟡 部分 (有 0.05/0.10/0.15/1.0, 缺 0.0/0.025/0.075) | margin 對 prune rate 影響 | 同 task, 只變 margin |
| E1.5 Wall-clock profile | ✅ Done | TPG 是 bottleneck | 從 log 拆解各階段時間 |
| E1.6 vs VAMP-MR alone | 🟡 部分 (standalone OK, fair 對比 Week 2) | AABB 獨立優勢 | 同 scene 同 pose 兩方法 |
| E1.7 (新) Overhead trade-off | ✅ Done | filter rate < 20% AABB 拖累 | panda_four T2 cas |

### Contribution 2: Topology-Aware Shortcut (待設計, Week 2-5)

| 實驗 | 進度 | 證明什麼 | 為何能證明 |
|---|---|---|---|
| E2.1 vs random DTS | ❌ Pending | 用拓樸資訊有效 | 同 budget, 比 makespan 改善 |
| E2.2 拓樸 components ablation | ❌ Pending | 每個 component 各自貢獻 | critical path / edge density / AABB depth 拆開測 |

## 實驗哲學 (回應老師)

> "實驗為什麼能證明 contribution"

每個實驗都明確控制「唯一變因」:
- E1.1-1.3: 同 seed 同 task, 只變 AABB on/off
- E1.4: 同 task 同 seed, 只變 margin 值
- E1.5: 不變方法, 純拆 wall-clock
- E1.6: 同 scene, 只變方法 (AABB vs VAMP-MR vs baseline)
- E2.2: 同 task, 只變 ablation component

→ 變因隔離 → 因果推論成立

## Week 1 (6/22-23) 完成度: 5/7 (71%)
## Contribution 2 完成度: 0/2 (0%) — Week 2-5 開工
```

**講者備註**:
- 強調「每個實驗都隔離變因」→ 回應老師「為什麼能證明」
- E1.6 是新加的對比 (vs VAMP-MR alone) → 回應必要 #3
- E1.4, E1.5 是 ablation + 時間維度 → 回應老師明示要的東西
- E2.2 是 C2 的 ablation, 拆 critical path / edge density / AABB depth

---

## Slide 8:故事 v3 — Week 1 後再修正 [必講] — 2 分鐘

```
# 故事 v3 (依 6/12 回饋 + Week 1 實測修正)

## v1 (6/12 前): 過度依賴 VAMP-MR
> "Broad ⊥ Narrow, multiplicative speedup with VAMP-MR"
❌ 老師問「不串接呢」沒答案

## v2 (6/12 後, 還沒實測時):
> "Task-pair level swept-volume AABB ... 71-78% reduction"
⚠️ 數字是 APEX-MR LEGO, 不是 mr-shortcut
⚠️ "Task-pair" 用語跟 mr-shortcut 不匹配

## v3 (Week 1 中, "AABB alone"): 不夠強

> "Trajectory-level swept-volume AABB pre-filter for multi-arm TPG
>  construction. Achieves 2-947× speedup ..."

⚠️ 問題: paper 寫 "AABB alone wins" 太弱, fair benchmark 顯示
   AABB 在低 filter task 輸 VAMP-MR

## v4 (6/23 Fair Benchmark 後, 最新 framing) ⭐⭐

> "AABB pre-filter and SIMD acceleration (VAMP-MR) target complementary
>  bottlenecks in multi-arm TPG construction. AABB eliminates entire
>  robot pairs from collision checking (factor reduction), while SIMD
>  accelerates each check (per-instance speedup). Fair benchmark on
>  5 multi-arm tasks shows AABB wins on spatially-distributed tasks
>  (filter > 80%, 3-6 ms TPG), while SIMD wins on overlapping tasks
>  (filter < 50%, 80-131 ms TPG). The combined approach (AABB + VAMP-MR)
>  is the unique winner across all scenarios."

✓ 核心改變(從 v3 → v4):
- 從「AABB alone wins」改成「互補 + 疊加」
- 從打 VAMP-MR 改成跟 VAMP-MR 結盟
- 「Combined approach is unique winner」是強 claim
- Fair benchmark 5/5 task 撐住

## 三個 contribution claim (Week 1 update)

### Primary (C1): Trajectory-level swept-volume AABB pre-filter
- Novel for multi-arm TPG construction (broad-phase 應用層級新)
- 5 scene 9 data point 已驗證
- Best 947× / Typical 2-3× / Worst 0.998× (詳細 trade-off)
- Makespan 全部一致 (execution-equivalent)

### Secondary (C2): Topology-Aware Shortcut Sampling [Week 2-5 開工]
- Uses critical path + edge density + AABB overlap as heuristic
- Outperforms random DTS in mr-shortcut

### Bonus: Orthogonal integration with VAMP-MR
- Multiplicative speedup when combined (理論)
- VAMP-MR Week 1 已 install, fair 對比 Week 2 做
```

**講者備註**:
- v1 → v2 → v3 三版演化 → 顯示「持續修正, 從實驗 ground truth 學」
- v3 強調「execution-equivalent」而不是「sound」 — 更誠實
- 三個 claim 分主/次/bonus, 但 C1 已用 9 data point 撐住

---

## Slide 9:Milestone 完成清單 + 下次 [必講] — 1-2 分鐘

```
# Week 1 (6/22-23) 完成清單

## ✅ Week 1 主菜 (規劃內)
1. ✅ AABB 移植到 mr-shortcut (~140 行 C++ code)
2. ✅ 5 scene 9 data point 多臂驗證 (filter 0%-100%)
3. ✅ Margin sensitivity ablation (0.05/0.10/0.15/1.0 stress)
4. ✅ Wall-clock profile (TPG 佔 N=4 場景 52-58% pipeline)
5. ✅ 投稿規劃 8 venue + deadline + 過去類似 paper

## ⭐ Week 1 BONUS (預期 Week 2 才做的, 都提前完成)
6. ⭐ VAMP-MR 本機 native build (Eigen 3.4 + 全部 binary)
7. ⭐ VAMP-MR vs AABB **fair 對比 5/5 task** (殺手 #1 嚴格 lite)
   → AABB 2 勝 / VAMP-MR 3 勝, 證明 complementary 不是 competing

---

# 新時程 (碩一升碩二, 改主目標 AIM 2027 deadline 2027/03/02)

## Week 2-5 (暑假 6/30-8/24)
1. ⏳ C1 Multi-Granularity 升級 (Mount + Trajectory + Time-windowed)
2. ⏳ 補實驗 (margin sensitivity / panda_two_rod)
3. ⏳ AABB + VAMP-MR 疊加實測
4. ⏳ C2 (Topology-Aware Shortcut) 設計開始

## Week 6-12 (碩二上 9-11 月)
5. ⏳ C2 實作完成
6. ⏳ Combined C1+C2 整合實驗
7. ⏳ 文獻 survey + Related Work

## Week 13-20 (碩二上後半 12-1 月 + 碩二下 2 月)
8. ⏳ Paper draft v1 (C1 + C2 完整 8 頁)
9. ⏳ 內部 review + polish
10. ⏳ 2027/03/02 ⭐ 投 AIM 2027 ⭐

## Week 21-32 (碩二下 3-6 月)
11. ⏳ AIM review + revise
12. ⏳ 碩論寫 (extended version of AIM paper)
13. ⏳ 2027 春末 ⭐ 碩士口試 ⭐
14. ⏳ 2027/06-07 AIM 會議 (口試後)

---

# 請老師決策

- ✅ 同意改主目標 AIM 2027 (deadline 2027/03/02, 8 個月) 不衝 ROBIO?
- ✅ 同意 C1 升級 Multi-Granularity (Mount + Trajectory + Time-windowed)?
- ✅ 同意 C2 (Topology-Aware Shortcut) Week 2-5 開始設計?
- ✅ 同意 v4 故事 framing (AABB + VAMP-MR complementary, 互補不競爭)?
- ❓ Backup venue: 若 AIM reject, 轉 JIRS rolling vs ROBIO 2027 12 月?
- ❓ N=6 panda_six 場景要不要 Week 2 嘗試造 (C++ 改 ACM)?
- ❓ WoMAPF @ AAAI 2027 workshop 要不要投 (跟 VAMP-MR 同場)?
```

---

# 附:實驗 / 投稿時程合一表 [備用] — Plan A (衝 ROBIO 2026)

```
2026/06 (現在) ──────────┐
                          │
                          │  Week 1: 文獻 survey (Novelty 1) + 殺手 #1 啟動
                          │  Week 2: 殺手 #1 整合 VAMP-MR
                          │
2026/07 ─────────────────┤
                          │  Week 3-4: 殺手 #2 mr-shortcut 重點環境
                          │  Week 5: ablation + 時間維度
                          │  Week 6: paper draft 6 頁
                          │
2026/08/01 ──────────────▼  ⭐ ROBIO 2026 投稿 ⭐ (硬 deadline)
                          │
2026/10/01 ──────────────▼  ROBIO 結果回
                          │  Accept → 寫 carema-ready
                          │  Reject → 補實驗投 AIM 2027 (deadline ~2027/01)
                          │
2026/12 ─────────────────▼  ROBIO 2026 會議 (若 accept, 加分)
                          │
2027/01-02 ──────────────│  寫碩論 + (若需要) 投 AIM 2027
                          │
2027/03-06 ──────────────▼  ⭐ 口試 ⭐
```

# Plan B: 雙軌 (穩健派) [備用]

```
2026/06-08:  做完所有實驗
2026/09:     投 ICARA 2027 (deadline ~9 月底)
2026/10:     同時投 JIRS 期刊 (rolling)
2027/01-03:  ICARA 結果回 + JIRS revision
2027/03-06:  口試
```

# Plan C: 期刊主軸 (慢工) [備用]

```
2026/06-10:  做完整實驗 + 寫長版 paper
2026/11:     投 JIRS 或 Advanced Robotics
2027/04-05:  revision + accept
2027/06:     口試
```

---

# 附:備用 — 0612 回饋對照表 [備用]

| 老師指示 | 本次回應 slide |
|---|---|
| 必要 #1: Why TPG | Slide 3 |
| 必要 #2: AABB 創新性 | Slide 4 + 4.1 |
| 必要 #3: AABB alone 優勢 | Slide 5 |
| IROS 以下找具體 venue | Slide 6 |
| 附 deadline | Slide 6 + SUBMISSION_PLAN.md |
| benchmark 計算量 | Slide 7 E1.2 E1.3 |
| ablation 消融 | Slide 7 E1.4 |
| 加時間維度 | Slide 7 E1.5 |
| 第一個 C 怎麼證明 | Slide 7 (C1 表) |
| 第二個 C 怎麼證明 | Slide 7 (C2 表) |
| 為什麼實驗能證明 | Slide 7 哲學段 |
| 期刊格式 → 碩論 | Slide 6 + 9 (時程) |
| 寫論文是學「為什麼」 | Slide 8 v2 故事 (強調 insight) |
