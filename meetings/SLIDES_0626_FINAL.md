# 6/26 Meeting 簡報(對齊 0626 (3).pdf 結構)

> **15 張 slide,跟 PDF 一一對應**
> 每張附講稿(直接讀即可)
> 總時長:約 20 分鐘
> 修訂日期:2026/06/24

---

## Slide 1:封面 — 6/26

```
6/26
```

**講稿** (5 秒):
> 「老師, 6/26 進度報告開始。」

---

## Slide 2:Recap [必講] — 60 秒

```
三大必要問題:
   • TPG 多臂規劃有缺點, 為什麼還要用 TPG?
   • AABB 是很多人在用的, 我這裡的創新性 / 亮眼點在哪?
   • 串接是一回事, 只用我的方法 (不靠 VAMP-MR) 有沒有優勢?

其餘建議:
   • 投稿場域: IROS 以下, 找具體 venue + 附 deadline
   • 實驗: 需要 benchmark 計算量、ablation、加時間維度
   • 實驗設計: 每個 contribution 怎麼證明、為什麼這實驗能證明
```

**講稿** (60 秒):
> 老師上次 6/12 給我三個必要問題,要我回答為什麼用 TPG、AABB 創新在哪、不靠 VAMP-MR 我獨立優勢是什麼。也提到投稿要 IROS 以下、實驗要加 ablation 跟時間維度、每個 contribution 都要對應實驗證明。今天簡報就是逐一回應這三題加上 Week 1 進度。

---

## Slide 3:Q1 — Why TPG?(多臂規劃 3 種常見路線)[必講] — 120 秒

```
多臂規劃文獻常見 3 種路線:

1. Centralized / 集中式 — VAMP-MR 走這條
   方法: 多臂視為 1 個合成 robot, 在 joint composite space (21+ 維) 一起 plan
   • Optimization-based (TrajOpt, CHOMP): N>3 維度爆炸卡死
   • Sampling-based (composite RRT): VAMP-MR 用, 比 opt-based robust
   → 缺點: hard query 高維 narrow passage 仍 fail
   → 實證: panda_three T2 VAMP-MR composite_rrt 30s 解不出

2. Decentralized / 完全分散
   方法: 每臂單獨 plan 直接執行, 沒任何 inter-robot 約束
   → 缺點: 容易 deadlock/collision, 學術 baseline 不實用

3. Hybrid (per-arm plan + coordination layer) ← 我走這條
   方法: Layer 1 per-arm plan + Layer 2 coordination layer

   Layer 1 (per-arm planning):
      RRT / RRTConnect ← APEX-MR LEGO 用
      CBS-MP (search-based) ← mr-shortcut 用
      PRM (roadmap)

   Layer 2 (coordination):
      TPG (我用) — 圖結構, 異步 + 模組化

   → 完備性 > Decentralized, 計算量 < Centralized
   → 我的 AABB 對 Layer 1 agnostic, 加速 Layer 2 TPG construction
```

**講稿** (120 秒):
> 為什麼用 TPG?多臂規劃文獻常見 3 種路線:
>
> **路線 1: Centralized (集中式)** —— **VAMP-MR 走這條**。把多臂視為一個大合成 robot, 在 joint composite space (21+ 維) 一起 plan。
> - Optimization-based 像 TrajOpt / CHOMP / STOMP 那種: N>3 維度爆炸跑不動
> - Sampling-based 像 composite RRT: VAMP-MR 用, 比 optimization 略 robust
>
> 但 Centralized 路線**致命弱點是 hard query**。**實證: panda_three T2 (3 臂 21 DoF narrow passage), VAMP-MR composite_rrt 給 30 秒 budget 都解不出**, 這就是 sampling-based centralized 的失敗證據。
>
> **路線 2: Decentralized (完全分散)** —— 每臂單獨 plan 直接跑, 沒任何 inter-robot 約束。簡單但容易 deadlock 跟 collision, 學術 baseline, 實務不用。
>
> **路線 3: Hybrid (per-arm plan + coordination layer)** —— **我走這條, APEX-MR 跟 mr-shortcut 也都是**。把問題拆兩層:
>   - **Layer 1: per-arm planning** (每臂單獨 plan), 可用 **RRT/RRTConnect** (APEX-MR 用)、**CBS-MP** (mr-shortcut 用, 衝突解 search-based 完備性強)、**PRM** (先建路網)
>   - **Layer 2: coordination layer** —— **TPG** 用 graph 結構表順序約束, 異步 + 模組化
>
> **Hybrid 路線好處**: 完備性 > Decentralized (有協調), 計算量 < Centralized (拆分降維)。**接 CBS-MP 這種 robust Layer 1 planner 後, hard query 也能解** (mr-shortcut panda_three T2 3.4 秒完成, 對比 VAMP-MR 30s 解不出)。
>
> **重點: 我的 AABB 對 Layer 1 完全 agnostic** —— 不挑 single-arm planner, 任何 trajectory 都能用。**AABB 攻的是 Layer 2 TPG construction 的加速**。Slide 9 panda_three T2 對比就是「Centralized (VAMP-MR) vs Hybrid (我) 的 hard query 對決證據」。

---

## Slide 4:Q1 — TPG 的核心優勢 [必講] — 90 秒

```
TPG 的核心優勢

1. 異步執行 (Asynchronous Execution)
   • 每支臂跑自己的步調, 不卡同步
   • type-2 edge 只規約「順序」, 不規約「絕對時間」

2. 後處理彈性 (Post-hoc Refinement)
   • 規劃完還能 shortcut (mr-shortcut / DTS 就靠這個)
   • 適合迭代優化, 不像 joint-space 一次到底

3. 模組化 (Modular)
   • 每支臂用 mature single-arm planner (RRT)
   • 不需要重新發明 multi-arm planner
```

**講稿** (90 秒):
> 接續上一頁,既然 TPG 是 Layer 2 多個選擇之一,**為什麼選 TPG?三個核心優勢**:
>
> **第一,異步執行**。每支臂跑自己的步調,不需要全部同步。技術上是 type-2 edge 只規約「順序」(誰先誰後),不規約「絕對時間」(幾秒到幾秒)。快的臂不卡慢的臂。
>
> **第二,後處理彈性**。規劃完還能 shortcut 優化。mr-shortcut 跟 DTS (Dependency-aware TPG Shortcut) 就是靠這個特性,先快速規劃,再迭代優化 makespan。不像 joint-space 一次規劃到底,改不動。
>
> **第三,模組化**。每支臂用成熟的 single-arm planner (例如 RRT),不需要重新發明 multi-arm planner。模組化也讓 Layer 1 選擇很自由 —— APEX-MR 用 RRT,mr-shortcut 用 CBS-MP,都搭配 TPG。
>
> 這三個優勢加起來,TPG 在多臂 (N≥3) 場景幾乎是必選的 Layer 2 方案。

---

## Slide 5:Q2 — 別人怎麼處理 multi-arm 碰撞檢查 (Prior Work)[必講] — 120 秒

```
別人怎麼處理 collision check (5 個 prior work):

| Paper / System         | 做法                              | 層級 / 加速路線         |
|------------------------|----------------------------------|-----------------------|
| FCL (Pan et al.)/MoveIt | per-config mesh-based             | per-config (無加速)    |
| OctoMap / OBB tree     | 環境建模 (octree, BVH)             | 靜態障礙               |
| Bullet / ODE 物理引擎    | rigid body sim                    | per-timestep          |
| VAMP-MR (sets of spheres) | 球近似 + SIMD vectorize          | per-config (拋棄 broad-phase) |
| APEX-MR                | MoveIt + FCL + 16-thread 平行化    | per-config (thread parallelism) |

→ 沒人在 multi-arm TPG construction 加 broad-phase pruning
→ APEX-MR / VAMP-MR 都識別 quadratic col check bottleneck, 但都走 engineering 加速 (thread / SIMD)
→ 我是 first to add algorithmic broad-phase pruning (AABB) to multi-arm TPG construction
```

**講稿** (120 秒):
> Q2 老師問: AABB 是大家都用的東西, 我創新在哪? 先講別人怎麼處理 multi-arm collision check, 5 個 prior work:
>
> **FCL/MoveIt**: ROS 的 collision library。給定 robot 一個瞬間姿勢, 算它跟環境會不會撞, mesh-based。重點是 per-config 一個瞬間, 沒任何加速。
>
> **OctoMap/OBB tree**: 把工作環境變成 box 階層樹, 給 robot 查詢用。不在 robot 身上, 在環境上。
>
> **Bullet/ODE 物理引擎**: 遊戲跟 Gazebo 用的, per-timestep 模擬。沒有整段軌跡概念。
>
> **VAMP-MR (我的直接 competitor)**: 把 robot 近似成球的集合, SIMD CPU 平行 vectorize collision check。**paper 明確寫「discards traditional broad-phase, opts for rake strategy」** — 也就是 VAMP-MR 刻意拋棄 broad-phase, 走 SIMD 加速 per-check 路線。
>
> **APEX-MR (RSS 2025)**: 同 lab 的 dual-arm LEGO assembly paper。**用 MoveIt 預設的 FCL collision check, 沒有加 AABB, 用 16 threads 平行化加速 col check**。paper 原文寫「collision checking can be parallelized across many CPU threads」。**APEX-MR 跟我一樣識別出 TPG construction 是 quadratic bottleneck**, 但他們走 engineering parallelization, 我走 algorithmic pruning。
>
> 結論: **沒人在 multi-arm TPG construction 加 broad-phase pruning**。APEX-MR 用 thread, VAMP-MR 拋棄 broad-phase 用 SIMD, 兩個都走「加速 per-check」路線。**我是 first to add broad-phase AABB pre-filter to multi-arm TPG construction**, 跟他們完全互補不衝突。下一頁細講我 3 個 novelty。

---

## Slide 6:Q2 — 我的差異(3 個 Novelty Claim)[必講] — 120 秒

```
我的差異(三個 novelty claim)

Novelty 1: Trajectory-Level broad-phase pruning
   別人: per-config mesh / sphere check (FCL, VAMP-MR)
   我:   per-trajectory AABB (整段軌跡掃過的空間 = swept volume)
   → 一個 AABB 包含千個瞬間的資訊
   → 在 TPG construction 階段就先砍掉「不可能撞」的 pair

Novelty 2: First broad-phase pruning for multi-arm TPG construction
   APEX-MR: 識別 quadratic col check bottleneck, 用 16-thread 平行化 (engineering)
   VAMP-MR: 識別同 bottleneck, 用 SIMD per-check (engineering, 明確拋棄 broad-phase)
   我:      引入 broad-phase AABB pre-filter (algorithmic)
   → 完全新方向, 跟 APEX-MR / VAMP-MR 互補, 不是 extension

Novelty 3: Trajectory-level safety 取代 per-config safety
   兩種 safety buffer 在不同層級:
   - FCL padding (per-config 層級): 每個瞬間 mesh 加 1-5cm buffer
   - AABB margin (trajectory 層級, 我用): swept volume box 加 0.05m

   AABB 漏的 edges = FCL per-config 抓到「瞬間近距離但實際沒撞」的 near-miss
   9 個 task makespan 全跟 baseline 一致
   → 證明 per-config near-miss edges 不影響執行
   → trajectory-level safety (margin) 已足夠保證 execution-equivalent TPG
```

**講稿** (120 秒):
> 我的三個 novelty, 一個一個白話講:
>
> **Novelty 1: 從「瞬間姿勢 mesh check」升級到「整段軌跡 AABB」**。FCL、MoveIt 用 mesh per-config, VAMP-MR 用球 per-config, 全部都是「一個瞬間」。我做的是 per-trajectory 整段軌跡 — 用一個 AABB 包住整段軌跡掃過的空間 (swept volume)。**一個 AABB 包含千個瞬間的資訊**, 一次砍掉「整對 robot 軌跡都不可能撞」的 pair, 在 TPG construction 階段就先砍。
>
> **Novelty 2: First broad-phase pruning for multi-arm TPG construction**。這是我最強的 niche claim。
> APEX-MR 跟 mr-shortcut 同 lab, 都識別出 TPG construction 的 quadratic col check bottleneck (跟我看到一樣), 但他們解法不同方向:
>   - APEX-MR 用 **16-thread 平行化** (engineering parallelization)
>   - VAMP-MR 用 **SIMD per-check 加速** (engineering vectorization, 而且 paper 明確寫 "discards traditional broad-phase")
> 兩個都走「加速 per-check」的 engineering 路線。**我是 first to add algorithmic broad-phase pruning (AABB) to multi-arm TPG construction**, 走完全不同方向。可以跟他們互補 (AABB 砍掉的 pair 不用 SIMD/thread 算了), 不是 extension。
>
> **Novelty 3: Trajectory-level safety 取代 per-config safety**。這個 novelty 老實講比較 supporting, 不像 1 跟 2 那麼強, 但有 empirical evidence 撐。
>
> 兩種 safety buffer 在不同層級:
>   - **FCL 的 padding** 在 per-config 層級 (每個瞬間 mesh 加 1-5cm)
>   - **我的 AABB margin** 在 trajectory 層級 (swept volume box 加 0.05m)
>
> AABB 漏掉的 edges 對應 FCL 在 per-config 抓到的「瞬間近距離但實際沒撞」(near-miss with padding)。
>
> 9 個 task makespan 全部跟原版一致, **證明這些 per-config near-miss edges 不影響執行**, **trajectory-level safety (margin) 已經足夠保證 execution-equivalent TPG**。換句話說, 多臂 TPG construction 不需要 per-config padding 精度, trajectory-level margin 就夠用 — 這是相對 prior work 的一個 empirical insight。

---

## Slide 7:實驗 — AABB ON vs OFF (9 task) [必講] — 120 秒

```
AABB ON vs OFF:mr-shortcut multi-arm scene 實測 (5 scene 9 task)

Baseline (OFF): mr-shortcut 原版, FCL 跑全部 collision check, 沒 AABB
AABB (ON):     我加的 AABB pre-filter 開啟, 用 swept volume 砍 pair

| N | Scene                | Filter | TPG 時間 baseline→AABB | Speedup  |
|---|----------------------|--------|------------------------|----------|
| 2 | panda_two            | 0%     | 0.05 → 0.05            | 1×       |
| 2 | dual_gp4             | 100%   | 0.029 → 0.005          | 5.8×     |
| 3 | panda_three (T1)     | 100%   | 1.48 → 0.005           | 296×     |
| 3 | panda_three (T2)     | 33%    | 3.70 → 3.41            | 1.09×    |
| 4 | panda_four_bins T1   | 50%    | 7.46 → 3.39            | 2.2×     |
| 4 | panda_four_bins T2   | 67%    | 11.76 → 5.18           | 2.3×     |
| 4 | panda_four_bins T3   | 100%   | 3.15 → 0.003           | 947× ⭐  |
| 4 | panda_four (T1)      | 100%   | 0.68 → 0.0065          | 104×     |
| 4 | panda_four (T2)      | 17%    | 4.04 → 4.05            | 0.998× ⚠️ |
```

**講稿** (120 秒):
> 先釐清 setup: **mr-shortcut 是 Huang IROS 2025 的 multi-arm benchmark codebase, 我 fork 它然後加上 AABB pre-filter**。所以這頁的 "Baseline (OFF)" 不是別人的對手, 是「我自己關掉 AABB 開關」的 mr-shortcut 原版。兩邊跑同個 codebase, 差別只在 AABB 開不開。
>
> 我在 mr-shortcut 5 個 multi-arm 場景跑了 9 個 task, 完整呈現在這。
>
> **三個關鍵數字**:
>
> 第一, **Best case 加速 947 倍** —— panda_four_bins T3 (4 臂各自在角落動), AABB 把 TPG construction 從 3.15 秒砍到 3 毫秒。原因是 6 個 robot pair 全部空間分離, filter 100%, **AABB 把所有 pair 都砍光, 不需要做任何 collision check**。
>
> 第二, **Typical 加速 2-3 倍** —— 4 臂典型 pick-and-place (panda_four_bins T1, T2), filter 50-67%, TPG 從 7-11 秒砍到 3-5 秒。
>
> 第三, **9 個 task makespan 全部跟 baseline 一致** —— 證明 AABB 不影響執行品質。漏掉的幾個 type-2 edge 是 MoveIt collision padding 引起的多餘約束 (見 Slide 6 Novelty 3)。
>
> **誠實 disclaimer**: panda_four T2 出現 0.998× (略慢 0.2%), filter 只 17%, AABB 算 swept volume 的 overhead 反而拖累。這就是 Slide 13 Multi-Granularity 升級要解的問題 —— Level 3 Time-Window BVH 預期把 17% 拉到 50%+。

---

## Slide 8:實驗發現 — filter < 20% 時 AABB 反而拖累 (panda_four T2 zoom) [必講] — 90 秒

```
panda_four T2 zoom in (filter 17%, 9 task 表唯一的 0.998× outlier):

| 指標              | baseline | AABB on | 變化           |
|-------------------|----------|---------|----------------|
| filter rate       | 0%       | 17%     | -              |
| TPG time          | 4.04 s   | 4.05 s  | **0.998×** ⚠️  |
| col checks        | 39,852   | 33,210  | -17%           |
| (sanity) edges    | 44       | 41      | -3 redundant   |
| (sanity) makespan | 8.1 s    | 8.1 s   | unchanged ✓    |

→ col check 確實砍 17%, makespan 不變 (sanity OK)
→ 但 TPG time 反而略慢: filter 太低時 AABB 算 swept volume 的 overhead > 省下的 col check
→ 這就是 Slide 13 Multi-Granularity Level 1 (Mount distance pre-screen) 要解的
   (緊鄰場景直接 skip AABB 避免倒貼)
→ 把 limitation 變 motivation (誠實 + 有解法)
```

**講稿** (90 秒):
> 上一頁 (Slide 7) 9 task 表有個怪現象: **panda_four T2 是唯一一個 AABB 開了反而比 baseline 慢的 task (0.998×, 略慢 0.2%)**。這頁深入分析這個 outlier 為什麼。
>
> 看數字:
> - **filter rate** 從 0% (baseline) 變 17% (AABB)
> - **col checks** 確實砍 17%, 從 39852 → 33210
> - **(sanity) edges** 少 3 個, 這 3 個是 redundant (MoveIt padding 引起的多餘約束)
> - **(sanity) makespan** 完全不變 (8.1s → 8.1s), 證明 AABB 不影響執行
> - **但 TPG time 反而從 4.04 → 4.05s (0.998×, 略慢 0.2%)**
>
> 為什麼?**filter 太低時 AABB 算 swept volume 的 overhead 大於省下的 col check 時間**。簡單說: 算 AABB 本身花的時間, 比省下的 collision check 時間還多。
>
> 這正是 Slide 13 我會講的 **Multi-Granularity Level 1 (Mount distance pre-screen)** 要解的問題 —— 偵測緊鄰場景直接 skip AABB 避免倒貼。**把 limitation 變 motivation**, 誠實 + 有解法。

---

## Slide 9:實驗 — AABB only vs VAMP-MR only (9 task fair benchmark) [必講] — 150 秒 ⭐

```
AABB only vs VAMP-MR only (同 start/goal pose, measure TPG construction only)

| N | Task                          | Baseline | AABB+mr-shortcut | VAMP-MR | Winner                  |
|---|-------------------------------|----------|------------------|---------|-------------------------|
| 2 | panda_two T1 (filter 0%)      | 164 ms   | 165 ms           | **26 ms** | VAMP-MR (6.3×)         |
| 2 | dual_gp4 T1 (filter 100%)     | 30 ms    | **2.9 ms** ⭐    | 3.94 ms | AABB (1.36×)            |
| 3 | panda_three T1 (filter 100%)  | 1.48 s   | **5 ms** ⭐      | 162 ms  | AABB (32×)              |
| 3 | panda_three T2 (hard query)   | 3.70 s   | 3.41 s           | FAIL ❌ | AABB(註:VAMP planner FAIL) |
| 4 | panda_four_bins T1 (50%)      | 7.46 s   | 3.39 s           | **80 ms**  | VAMP-MR (42×)        |
| 4 | panda_four_bins T2 (67%)      | 11.76 s  | 5.18 s           | **131 ms** | VAMP-MR (40×)        |
| 4 | panda_four_bins T3 (100%)     | 3.15 s   | **3 ms** ⭐      | 83 ms   | AABB (28×)              |
| 4 | panda_four T1 (100%)          | 0.68 s   | **6.5 ms** ⭐    | 18 ms   | AABB (3×)               |
| 4 | panda_four T2 (17%)           | 4.04 s   | 4.05 s           | **78 ms**  | VAMP-MR (52×)        |

Fair benchmark setup:
- 同 start/goal pose, 不同 system 各自規劃 trajectory + TPG
- Measure: TPG construction time only (planning time 不算)
- mr-shortcut/AABB 用 CBS-MP 軌跡, VAMP-MR 用 composite_rrt 軌跡

【AABB alone 單贏 regime 定義】
   Sweet spot: spatially-distributed multi-arm 場景 (filter > 80%)
   現在已單贏 4/9 task: 1.36-32× over VAMP-MR, best 947× over baseline
   對應應用: 倉儲多臂 (Amazon-style), cobot 多人協作, surgical multi-arm
   ↑ 這些是 multi-arm 未來工業趨勢

【Limitation: tightly-coupled regime (filter < 70%)】
   傳統 dual-arm 緊鄰場景 (1980s LEGO-style) AABB alone 拖累
   → 但這正是 Multi-Granularity Level 3 升級要解的 (Slide 13)
   → Level 3 後預期單贏範圍 4/9 → 6-7/9 task
```

**講稿** (150 秒):
> 看完內部 AABB ON/OFF 對比 + 深入 outlier (Slide 7-8), 這頁把 AABB 跟外部對手 VAMP-MR 對打。同 start/goal pose, 9 task fair benchmark。
>
> **Setup 釐清**: 三個系統用不同 planner (mr-shortcut 用 CBS-MP, VAMP-MR 用 composite_rrt), 但都從同 pose 出發, **只 measure TPG construction 時間 (planning time 不算)**。AABB 對 planner agnostic, 所以對比 fair。
>
> **重點 framing: AABB alone 在「spatially-distributed multi-arm」regime 主導, 單贏 1.36-32× over VAMP-MR**。
>
> **單贏 4 場 (AABB sweet spot, filter > 80%)**:
>   - dual_gp4 T1: AABB 2.9ms vs VAMP-MR 3.94ms (1.36×)
>   - panda_three T1: AABB 5ms vs VAMP-MR 162ms (32×)
>   - panda_four_bins T3: AABB 3ms vs VAMP-MR 83ms (28×)
>   - panda_four T1: AABB 6.5ms vs VAMP-MR 18ms (3×)
> 加上 vs baseline 最強加速 **947× (panda_four_bins T3)**。**這個 regime 對應未來工業趨勢: 倉儲多臂 (Amazon)、cobot 多人協作 (UR)、surgical multi-arm (da Vinci 後續)**。
>
> **Limitation 老實揭露 (filter < 70%)**:傳統 tightly-coupled dual-arm 場景 (1980s LEGO-style) AABB alone overhead 拖累 4 場輸 VAMP-MR (panda_two/panda_four_bins T1+T2/panda_four T2)。**但這正是我後面 Slide 13 Multi-Granularity Level 3 (Time-Window BVH) 要解的問題** —— 切 K 段時間窗口, 預期把單贏範圍從 4/9 擴到 6-7/9 task。
>
> **panda_three T2 (第 9 個 task) 老實講**: 這是 hard query, VAMP-MR composite_rrt 30 秒 fail。**嚴格說這是 planner 差異 (CBS-MP vs composite_rrt), 不是 AABB 比較強**。所以我標「VAMP planner FAIL」當註腳, 不算 AABB 勝。但展示 AABB framework 對 Layer 1 planner agnostic, 可選 robust planner 處理 hard query。
>
> **核心訊息: AABB alone 主導一整類重要 multi-arm 場景**。下一頁 Slide 10 細講 AABB 4 個 VAMP-MR 取代不了的獨立優勢。

---

## Slide 10:Q3 — AABB 的「VAMP-MR 取代不了」3 個獨立優勢 [必講] — 120 秒 ⭐

```
AABB vs VAMP-MR 不該比「誰快」, 該看「能不能取代」:

1️⃣ 隨 N scalability (主要優勢)
   • VAMP-MR: SIMD 8-lane 是「硬體常數」, per-check 速度固定
   • AABB:    filter rate 隨 N 上升, pair 數 O(N²) 暴增時槓桿更大
   • N=4 我已 100% filter (panda_four_bins T3); N=6+ 預期主導

2️⃣ 硬體獨立 (Hardware-agnostic)
   • VAMP-MR: 必須有 AVX2 CPU 才有 148× 加速
   • AABB:    純演算法, 任何 CPU / ARM / embedded 都跑
   • 工業 / 嵌入式應用優勢

3️⃣ 結構訊號 (給 C2 用)
   • AABB overlap depth 告訴你「哪對 robot pair 空間重疊深」
   • → 預計貢獻 C2 (Topology-Aware Shortcut) 用這個當 sampling heuristic
   • VAMP-MR 沒這個 signal, 純加速 per-check
```

**講稿** (120 秒):
> 上一頁 fair benchmark 看到 AABB 跟 VAMP-MR 各有勝負, 這頁解釋為什麼 AABB 仍有不可取代的價值 —— **3 個獨立優勢**。
>
> **第一, 隨 N scalability (主要優勢)**。VAMP-MR 用 SIMD 8-lane 加速 per-check, 這是 CPU 硬體限制, 無論 N 多大, per-check 速度都一樣 (硬體常數)。但 robot pair 數量是 O(N²) 暴增 (N=4 有 6 pair, N=6 有 15 pair), VAMP-MR 的常數加速會被稀釋。我的 AABB 是 pair-level filter, **filter rate 隨 N 上升**, N=4 我已有 100% filter case (panda_four_bins T3 砍光 6 個 pair), N=6+ AABB 預期主導範圍更廣。
>
> **第二, 硬體獨立 (Hardware-agnostic)**。VAMP-MR 需要 CPU 支援 AVX2 SIMD 才有 148× 加速。我的 AABB 是純演算法, 任何 CPU 甚至 ARM 嵌入式平台都跑。對工業應用 (deploy 在便宜硬體) 是不可替代的優勢。
>
> **第三, 結構訊號 (給 C2 用)**。AABB 算出來的 overlap depth 是「空間結構訊號」, 告訴 C2 (Topology-Aware Shortcut) 哪對 robot pair 重疊深, C2 用這個當 sampling heuristic 引導 shortcut。**這讓 C1 + C2 統一在 spatial structure 上, AABB 是 C2 的 foundation**。VAMP-MR 是 per-check 黑盒子, 提供不了這個 signal。
>
> 結論: AABB 跟 VAMP-MR 攻不同 bottleneck (broad-phase pair filter vs narrow-phase per-check), 各有不可取代的價值。本 paper 鎖定 AABB standalone novelty + 給 C2 當 foundation, Combined with VAMP-MR 留給 future system paper。

---

## Slide 11:實驗發現 — c(N) 取決於空間分散 (修正 0612 假設) [必講] — 90 秒

```
0612 假設: filter rate 應該隨 N 上升 (pair 數 O(N²) 暴增, 不可能撞的 pair 也增加)
Week 1 實驗: 假設「部分對, 部分要修正」
→ 真正取決於「空間分散程度」, 不是嚴格 N

c(N) curve 實測:
   N=2 panda_two:        0%      ← 緊鄰 (兩臂共享 workspace)
   N=2 dual_gp4:       100%      ← 同 N=2 但分開, filter 天差地遠!
   N=3 panda_three:    33-100%   (因 task 而異, 同 N 不同 task 差很多)
   N=4 panda_four_bins: 50-100%  (因 task 而異)

→ Spatially-distributed 場景: AABB filter 高, 加速大
→ 緊鄰場景: trajectory-level AABB 效果有限 (filter 低)
→ 0612 假設修正: 不是「N ↑ → filter ↑」, 是「空間分散 ↑ → filter ↑」
   (N 還是有正向相關, 但不是 dominant 因素)
→ 後面我提出一個 Multi-Granularity 升級 (Slide 13)
```

**講稿** (90 秒):
> 老師, 6/12 我跟您報告時假設 **filter rate 應該隨 N 上升** —— pair 數 O(N²) 暴增, 不可能撞的 pair 比例應該也增加。Week 1 跑完 9 個 data point 後, **這個假設部分對, 部分要修正**。
>
> 看數據, **同樣 N=2, 結果天差地遠**: panda_two 兩臂緊鄰 filter 是 **0%**, dual_gp4 兩臂分開 filter 是 **100%**。N=3 panda_three 因 task 不同 33-100%, N=4 panda_four_bins 50-100%。
>
> 修正後的 c(N) 觀察: **filter rate 真正取決於「空間分散程度」, 不是嚴格 N**。N 還是有正向相關 (pair 多自然砍得多), 但 dominant 因素是「兩臂 workspace 重疊不重疊」。
>
> 這個發現有兩面:
> **好的一面**: AABB 在 spatially-distributed multi-arm 場景威力大, 對應未來工業趨勢 (倉儲多臂、cobot 多人協作、surgical multi-arm)。
> **誠實揭露**: trajectory-level AABB 在緊鄰 workspace 場景 (傳統 bimanual / LEGO 雙臂) 效果有限。
>
> 這個 limitation 後面 Slide 13 我會提一個 **Multi-Granularity 升級**來解決, 把弱點轉成升級動機。**這也是把 6/12 假設精準化的 contribution: 不只 N, 是 spatial structure**。

---

## Slide 12:實驗發現 — TPG construction 是多臂 pipeline 的 bottleneck [必講] — 90 秒

```
TPG construction 佔 pipeline 比例:
   • N=2: < 1%       (不是 bottleneck)
   • N=3: 12-22%     (中等)
   • N=4: 17-58% ⭐  (明確 bottleneck)

panda_four_bins T2 (typical 4 臂) 整 pipeline 對比:
   • baseline pipeline: 21.4 s
   • AABB 版:           14.8 s (省 31%)

→ TPG 在 N=4 是 pipeline 主成本 → 攻它是對的選擇
```

**講稿** (90 秒):
> 第二個實驗發現: **TPG construction 在多臂時就是 pipeline 主 bottleneck**。我從 9 個 task 的 log 拆解各階段時間。
>
> - **N=2 時 TPG 連 1% 都不到**, 根本不重要
> - **N=3 時 TPG 佔 12-22%**, 中等
> - **N=4 時 TPG 佔 17-58%**, 複雜 task 過半時間都在 TPG construction
>
> 用 panda_four_bins T2 看整 pipeline 影響: baseline 21.4 秒, 加 AABB 之後 14.8 秒, **整體加速 31%**。這數字 honest, 反映用戶看到的整體時間。
>
> **結論**: TPG construction 在多臂 (N≥3) 是 pipeline 主成本, 攻 TPG 是合理選擇。這個發現也驗證了「我為什麼選 TPG construction 作為 C1 攻擊點」 —— 不是隨便挑, 是 wall-clock profile 數據告訴我這是最大瓶頸。

---

## Slide 13:Multi-Granularity 升級計畫 — 用實驗發現的 limitation motivate [必講] — 120 秒 ⭐

```
從「用 AABB」升級到「設計 4 層 篩網 hierarchy」:

Level 1:  Mount 距離篩 — 避免緊鄰場景倒貼 (filter < 20% 直接 skip AABB)
          [解 panda_four T2 (0.998×) 倒貼問題]

Level 2:  Trajectory AABB — 整條軌跡 swept volume box 不重疊 skip [已做]

Level 3:  Time-Window BVH — 切 K 段, 即使整體軌跡重疊, 個別 window 可能分離
          [目的:提升贏過 VAMP-MR 的場景量, 從 4/9 → 6-7/9 task]

Level 4 (精): VAMP-MR per-config — Combined with VAMP-MR [可結合 or future, 等老師決定]

eg. 12 pair → L1 砍 → 8 → L2 砍 → 3 → L3 砍 → 1 → L4 精確 check

→ Coarse-to-fine pruning, 每層處理上一層篩剩下的
→ 從「應用既有工具」變「設計演算法 hierarchy」, novelty 升一級
```

**講稿** (120 秒):
> 前面 Slide 10-12 三個實驗發現都指向同一個解法 —— **Multi-Granularity 多層 pruning hierarchy**。
> Slide 10 發現 filter < 20% AABB 拖累, Slide 11 發現緊鄰場景 filter 低, Slide 12 證明 TPG 攻擊點對。三個 finding 都告訴我 「trajectory-level AABB 不夠細, 要分層」。
>
> 設計 4 層 hierarchy:
>
> **Level 1: Mount 距離篩** — 用機械臂底座距離偵測「緊鄰場景」。filter < 20% 直接 skip AABB, 避免倒貼。1-2 天工程, **直接解 Slide 10 panda_four T2 (0.998×) 拖累問題**。
>
> **Level 2: Trajectory AABB** — Week 1 已做的, 整條軌跡 swept volume box 不重疊就 skip。**現在 AABB alone 單贏 4/9 task** (filter 100% 場景)。
>
> **Level 3: Time-Window BVH** — Week 4-5 新貢獻, 把軌跡切 K 段, 個別 window 算 AABB。即使整體軌跡重疊, 個別 window 仍可能空間分離。**目標把 AABB alone 單贏範圍從 4/9 擴到 6-7/9 task**, 解 Slide 11 緊鄰場景 filter 低問題。這是 paper 最大 novelty contribution。
>
> **Level 4: VAMP-MR per-config** — 剩下的真實 collision check 用 VAMP-MR SIMD 加速。**這層我刻意 hedged ── 寫「可結合 or future」**, 就是等老師決定要不要納入本 paper。如果老師說「本 paper 鎖定 AABB standalone novelty」, Level 4 推 future system paper; 如果老師說「Combined 才強」, 我也可以 Week 2-3 整合。
>
> 整體效果: 12 pair → L1 砍 → 8 → L2 砍 → 3 → L3 砍 → 1, coarse-to-fine pruning, 每層處理上一層篩剩下的。從「應用既有 AABB 工具」升級到「設計 multi-arm 專用 pruning hierarchy」, AABB 從 niche tool 升級為 standalone framework。

---

## Slide 14:C1 + C2 統一 Thesis 故事 [必講] — 90 秒 ⭐

```
我的論文攻兩個 bottleneck:
   C1 (AABB Pre-filter)         → TPG construction  (規劃慢)
   C2 (Topology-Aware Shortcut) → Shortcut          (執行慢)

統一在「Spatial Structure Exploitation」:
   - C1 用 AABB 砍 collision check 數量
   - C2 用 AABB depth + critical path 引導 shortcut sampling
   - AABB 是核心 abstraction, 兩個都用

→ 不是「兩件事拼湊」, 是「同 framework 雙重應用」
```

**講稿** (90 秒):
> 論文有兩個 contribution, **不是隨便湊的**:
> - **C1 (AABB Pre-filter) 攻規劃階段** (TPG construction 慢)
> - **C2 (Topology-Aware Shortcut) 攻執行階段** (隨機 shortcut 浪費)
>
> 兩者**統一在「Spatial Structure Exploitation」這個 theme**:
> - C1 用 AABB 砍 collision check 數量 (broad-phase pruning)
> - C2 用 AABB 重疊深度 + critical path 引導 shortcut sampling (smart sampling)
> - **AABB 是核心 abstraction, 兩個都用**
>
> Thesis 標題候選: **"Spatial Structure-Driven Multi-Arm Motion Planning"**。**不是「兩件事拼湊」, 是「同 framework 雙重應用」**, 這樣 paper 故事一致, reviewer 看到會覺得是 coherent system 不是 incremental hack。
>
> C2 Week 2-5 開始設計, Week 5-8 實作, Week 8-12 跑實驗。

---

## Slide 15:投稿場域(7 個 venue, 全部 ≤ IROS 等級)[必講] — 180 秒

```
| 場域                | 類型      | Deadline / 日期             | 相似 paper (verified)                      | 為什麼 fit                          |
|---------------------|----------|----------------------------|--------------------------------------------|--------------------------------------|
| **AIM 2027** 🥇     | 會議      | DDL 3/02 / 6/29-7/2 Calgary | "A sampling-based path planner for dual-arm manipulation" (AIM 2008) | 該論文 sampling-based + 雙臂協調 framework 概念跟我完全一致 |
| **JIRS** 🥈         | 期刊rolling | 隨時 / 3-6 月 review        | "Centralized vs Decoupled Dual-arm Planning" (JIRS 2024) | path quality 主題跟我「TPG 加速 + makespan 等價」直接對話 |
| **IROS 2027** ⏰    | 會議      | DDL 3/01 / 9/26-10/01       | mr-shortcut (Huang et al. IROS 2025)       | 我的 base codebase 就發在 IROS, 同 lab 系列 |
| **ROBIO 2026** ⚠️   | 會議      | DDL 8/01 / 12/16-20         | "Obstacle Avoidance of Manipulators Based on Improved APF" (Li et al. ROBIO 2019) | ROBIO 接受機械臂避障與規劃, 6 頁短篇格式 |
| **MDPI Sensors**    | 期刊 OA   | 隨時 / 2-3 個月              | "Path Planning Multi-Arm SAC+HER" (Prianto et al. MDPI Sensors 2020) | MDPI Sensors 接受 multi-arm 路徑規劃, 題材對得上 |
| **Advanced Robotics** | 期刊 T&F | 隨時                       | 機械臂 trajectory / collision 持續發表       | Asian community 認可, niche          |
| **WoMAPF @ AAAI 2027** | workshop | TBD                       | VAMP-MR (Huang et al. WoMAPF 2026)         | 直接對手同場, mr-shortcut 上加速 col check |

→ 主目標 AIM 2027 (8 個月準備, 充足做 C1+C2)
→ 備案 JIRS rolling
→ 不衝 ROBIO 2026 (5 週太趕)
→ 不投 ICRA / RA-L / RSS / T-RO / IJRR (老師明示太頂)
→ 主動砍 CASE (主場 industrial automation/scheduling, 我 motion planning algorithm 不 fit, 找不到強相關 paper)

7 venue 架構: conference (AIM/IROS/ROBIO) + journal (JIRS/MDPI/AR) + workshop (WoMAPF)
              tier 1 (IROS) + tier 2 (AIM/JIRS) + tier 3 (ROBIO/MDPI) 三 tier 都涵蓋
```

**講稿** (180 秒):
> 投稿規劃我列了 7 個 venue, 全部符合老師「IROS 以下」指示。每個都附 verified 相似 paper 證 fit 度。
>
> **🥇 主目標 AIM 2027 (IEEE/ASME International Conference on Advanced Intelligent Mechatronics)** —— deadline 2027/03/02, 還有 8 個月準備, Calgary 6/29-7/2 開會。
> 相似 paper: **"A sampling-based path planner for dual-arm manipulation" (AIM 2008)** —— 用 sampling-based 規劃做雙臂協調避撞, 跟我「TPG framework + collision-free coordinated paths」概念完全一致。AIM 從 2008 就接受這類題。
>
> **🥈 備案 JIRS (Journal of Intelligent and Robotic Systems)** —— rolling submission, 3-6 月 review。
> 相似 paper: **"Centralized vs. Decoupled Dual-arm Planning Taking into Account Path Quality" (JIRS 2024)** —— 比較 centralized (joint-space) vs decoupled 兩種 dual-arm 規劃策略對 path quality 影響, 跟我「TPG construction 加速 + makespan 等價」直接對話。2024 剛接受代表 venue 對這類題開放中。
>
> **⏰ 天花板 IROS 2027** —— deadline 3/01, 跟 AIM 同期, 二選一。
> 相似 paper: **mr-shortcut (Huang et al. IROS 2025)** —— 我的 base codebase 就發在 IROS, 直接同 lab 系列, fit 度最高但 acceptance bar 高。
>
> **⚠️ 不衝 ROBIO 2026** —— deadline 8/01, 太趕。我**碩一升碩二**, 5 週做不完 C1+C2 兩個 contribution, 而且 6 頁短篇也塞不下。
> 相似 paper: **"Obstacle Avoidance of Manipulators Based on Improved Artificial Potential Field Method" (Li, Wang, Ou ROBIO 2019)** —— ROBIO 接受機械臂避障與規劃題, 題材寬。
>
> **MDPI Sensors (OA, 2-3 月 review)** ── 相似 paper: **"Path Planning for Multi-Arm Manipulators Using Deep Reinforcement Learning: SAC + HER" (Prianto et al. MDPI Sensors 2020)** —— DRL 做多臂路徑規劃。方法跟我不同 (DRL vs broad-phase) 但題材對得上, 證明 MDPI Sensors 接受 multi-arm path planning 題。
>
> **Advanced Robotics (T&F 期刊)** —— Asian community 認可, niche, 機械臂 trajectory / collision 持續發表。
>
> **WoMAPF @ AAAI 2027 (workshop)** ── 相似 paper: **VAMP-MR (Huang et al. WoMAPF 2026)**, 我的直接 competitor 同場較勁。VAMP-MR 跟我都是 mr-shortcut 上加速 col check, 投這個 workshop 直接對打有 narrative。
>
> **主動砍掉 CASE**: 我本來列 8 venue 包含 CASE, 但仔細看 CASE 主場是 industrial automation + manufacturing scheduling, 我這個 motion planning algorithm 不 fit。CASE 偶爾有 multi-arm assembly paper 但都是 task-level scheduling 或 CAD-informed (例如 Kiyokawa CASE 2024 是 CAD + uncertainty single-arm), 跟我 broad-phase pruning 對不上。**找不到 CASE published 的強相關 paper, 我就主動拿掉, 7 個比硬湊 8 個實在**。如果未來 C2 做完想擴大到 industrial 場景, 再回頭考慮 CASE。
>
> **7 個 venue 結構檢查**: conference (AIM/IROS/ROBIO) + journal (JIRS/MDPI Sensors/Advanced Robotics) + workshop (WoMAPF), 三種類型都涵蓋; tier 1 (IROS) / tier 2 (AIM/JIRS) / tier 3 (ROBIO/MDPI), 三個 tier 都涵蓋。架構完整, 不需要再湊。
>
> **不投**: ICRA / RA-L / RSS / T-RO / IJRR (老師明示太頂)。
>
> 請老師確認: AIM 為主、JIRS 為備案 OK 嗎? panda_six 跟 WoMAPF workshop 要不要試?
>
> **不投**: ICRA / RA-L / RSS / T-RO / IJRR (老師明示太頂)。
>
> 請老師確認: AIM 為主、JIRS 為備案 OK 嗎? 還有 panda_six 跟 WoMAPF workshop 要不要試?

---

# 📋 簡報結構速查表

| Slide | 標題 | 時長 | 狀態 |
|-------|------|------|------|
| 1 | Cover (6/26) | 5s | - |
| 2 | Recap (三必要 + 其餘建議) | 60s | 必講 |
| 3 | Why TPG (Layer 1 + Layer 2) | 120s | 必講 |
| 4 | TPG 核心優勢 (3 個) | 90s | 必講 |
| 5 | AABB Prior Work (5 系統) | 120s | 必講 |
| 6 | 3 個 Novelty Claim | 120s | 必講 ⭐ |
| 7 | AABB ON vs OFF (9 task) | 120s | 必講 |
| 8 | **filter<20% panda_four T2 zoom** | 90s | 必講 |
| 9 | Fair Bench vs VAMP-MR (9 task) | 150s | 必講 ⭐⭐ |
| 10 | AABB 3 個獨立優勢 | 120s | 必講 ⭐ |
| 11 | c(N) 取決於空間分散 | 90s | 必講 |
| 12 | TPG construction 是 bottleneck | 90s | 必講 |
| 13 | **Multi-Granularity 升級 (基於 10-12 motivate)** | 90s | 必講 ⭐ |
| 14 | C1 + C2 統一 Thesis | 90s | 必講 ⭐ |
| 15 | 投稿場域 (8 venue) | 150s | 必講 |

**總時長**: ~22 分鐘
**預留 Q&A**: 5-10 分鐘

---

# 🎤 開場 30 秒(背起來)

> 「老師, 今天簡報分四部分:
> - **Part 1: 三必要回應** (Slide 3-6): Q1 為什麼用 TPG、Q2 AABB 創新在哪
> - **Part 2: 實驗數據 + Q3 回應** (Slide 7-9): vs baseline + vs VAMP-MR + 獨立優勢
> - **Part 3: 實驗發現 + 升級計畫** (Slide 10-13): filter 拖累 / c(N) / TPG bottleneck → Multi-Granularity
> - **Part 4: Thesis 統一 + 投稿** (Slide 14-15): C1+C2 統一架構、AIM 2027 投稿計畫
>
> Week 1 完成的事: AABB 移植到 mr-shortcut + 9 task data + Wall-clock profile + VAMP-MR install + fair benchmark。**最大發現是 AABB alone 在 spatially-distributed multi-arm regime 單贏 4/9 task (1.36-32× over VAMP-MR, best 947× over baseline)**, Multi-Granularity Level 3 計畫擴大單贏範圍到 6-7/9。預計 22 分鐘。」

---

# 🎤 收尾 30 秒(背起來)

> 「總結 Week 1: AABB alone 在 spatially-distributed multi-arm regime **單贏 4/9 task (1.36-32× over VAMP-MR, best 947× over baseline)**, c(N) 隨 spatial 分散度上升, TPG 是 N=4 主 bottleneck, Multi-Granularity 3 層升級計畫 (Level 1 避免倒貼 + Level 3 擴大單贏到 6-7/9 task), C1+C2 統一在 'Spatial Structure Exploitation' (AABB 是 C2 foundation)。
>
> Combined with VAMP-MR 推到 future system paper, 本 paper 鎖定 AABB standalone novelty。
>
> 下週起做 C1 Multi-Granularity Level 1 (Week 2) + Level 3 (Week 4-5) + C2 設計 (Week 5+), 目標投 AIM 2027 (3/02 deadline)。
>
> 請老師確認三件事: (1) AIM 2027 作為主目標 OK 嗎? (2) Multi-Granularity 3 層升級 (不含 Combined) 方向對嗎? (3) C1+C2 統一 thesis 架構 (Spatial Structure Exploitation) 合理嗎?」

---

# 📊 Q&A 預備 (老師可能問)

**Q1: 為什麼 panda_two AABB 0% filter, 你怎麼解?**
> 緊鄰共享 workspace 是 trajectory-level AABB 的弱點。解法是 Multi-Granularity Level 3 Time-Window BVH (Slide 13), 把軌跡切 K 段, 個別 window 仍可能空間分離。預期 filter 0% → 30-50%。

**Q2: panda_three T2 不是 VAMP-MR planner 跑不出來嗎, 算 AABB 贏不會牽強?**
> 老師說得對。我老實在 Slide 8 標「VAMP planner FAIL (註)」, 不算 AABB 勝場。但這個 task 展示 AABB framework 對 Layer 1 planner agnostic, 可接 CBS-MP 完備性強的 planner。

**Q2b: AABB alone 只 4/9 task 贏 VAMP-MR, 是不是太弱?**
> 4 個贏代表「spatially-distributed multi-arm regime」一整類重要場景, 對應未來工業趨勢 (倉儲多臂、cobot、surgical)。**4 個贏的倍數是 1.36-32× over VAMP-MR, 最強 947× over baseline**。輸的 4 個是傳統 tightly-coupled 場景 (1980s LEGO-style), 這正是 Multi-Granularity Level 3 (Slide 13) 要解的, 預期單贏範圍從 4/9 → 6-7/9。
> Combined with VAMP-MR 是 future system paper, 本 paper 鎖定 AABB standalone novelty。

**Q3: 為什麼用 CBS-MP 不是 RRT?**
> 我 inherit mr-shortcut codebase 的選擇。mr-shortcut 用 CBS-MP 因為它做多臂 (N>2), sampling-based RRT 在維度高容易 fail。AABB 是 Layer 1 agnostic, 用什麼 planner 都行。

**Q4: 你的 baseline 是什麼?**
> Baseline = mr-shortcut codebase 原版, 沒 AABB pre-filter, 純 FCL collision check (Slide 7 釐清)。我 fork mr-shortcut 加上 AABB, 兩邊跑同 codebase 差別只在 AABB 開不開。

**Q5: hard query 是什麼?**
> Motion planning 術語, 指「start→goal 直線在 collision」的規劃問題, 通常表示 narrow passage in high-dim configuration space。sampling-based RRT 在 hard query 容易 fail (panda_three T2 21-DoF narrow passage VAMP-MR 30s 解不出), search-based CBS-MP 完備性強解得出。

**Q6: 你的 AABB 跟 APEX-MR 的 AABB 差在哪?**
> APEX-MR: dual-arm only + task-pair AABB + 需要 task 抽象。我: multi-arm (N=2~4+) + trajectory-level AABB + 不需要 task 抽象 (Slide 6 Novelty 2)。我是「APEX-MR 概念的正確 generalize」。

**Q7: filter rate < 20% AABB 拖累, 怎麼辦?**
> 兩步:
> (1) Week 2 做 **Multi-Granularity Level 1 (Mount distance)**, 偵測緊鄰場景直接 skip AABB, 避免倒貼。1-2 天工程, 確保 AABB 不會比 baseline 慢。
> (2) Week 4-5 做 **Level 3 (Time-Window BVH)**, 切 K 段把單贏範圍從 filter > 80% 擴到 filter > 50% (預期單贏 4/9 → 6-7/9 task)。

**Q8: 投 AIM 2027 不衝 IROS 2027 嗎?**
> deadline 同期 (3/02 vs 3/01), 但 IROS 老師說是天花板, AIM 較易上。我以 AIM 為主目標, 若進度超前可考慮升級 IROS。

**Q9: panda_six (N=6) 為什麼不做?**
> VAMP-MR open-source 釋出版本沒包含 panda_six SRDF, 連 VAMP-MR 作者自己的 benchmark example 都沒這個。我自己寫 SRDF 需要 1-2 天額外工作。如果老師覺得需要, Week 2 可以加。

**Q10: 為什麼 makespan 都跟 baseline 一致?**
> AABB 漏的 type-2 edge 是 MoveIt collision padding 引起的多餘 (redundant) 約束 —— 看起來會撞但其實沒撞 (near-miss)。MoveIt 為了安全多算一圈 buffer, AABB 用實際 swept volume 不會包到這層 buffer, 所以漏掉的 edge 本來就沒影響真實執行 (Slide 6 Novelty 3)。
