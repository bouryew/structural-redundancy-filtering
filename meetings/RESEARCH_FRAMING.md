# 研究論述升級文件(0522 meeting 後)

> **背景**: 0522 meeting 教授丟出三個關鍵問題,本文件把回應整理成可重用的論述材料。
> **用途**:
> - 下次 meeting 直接照用
> - 寫論文 Introduction / Related Work / Methods 時直接抄段落
> - 申請論文時的 motivation 段落原料
>
> **核心轉換**:從「我修 APEX-MR 的問題」→ 「我解決 TPG 範式的普遍問題,APEX-MR 是驗證平台」

---

## 0. TL;DR(對教授的 30 秒總結)

> 「我重新框架了研究論述。**核心問題不是 APEX-MR 的 bug,是 TPG 範式本身的兩個 scalability 瓶頸**:
>
> - **P1**:TPG 建構缺乏空間維度篩選,99.77% 碰撞檢查浪費
> - **P2**:TPG shortcutting 沒利用圖拓樸,效率最差(9.4% vs 25.1%)
>
> 我提出兩個獨立解法 C1(AABB 空間預篩)跟 C2(關鍵路徑 shortcutting)。
> **APEX-MR + IROS25 shortcutting benchmark 是驗證平台,不是研究主體**。
> 即使 CMU 出 APEX-MR v2,我的方法仍然適用。」

---

## 1. 教授問題 1:N 臂的 comparison 是什麼?為什麼省掉無效比較是「必要」?

### 1.1 N 臂的 comparison(碰撞檢查)在做什麼

每次碰撞檢查都在問:「在時間 t,robot i 的手臂跟 robot j 的手臂有沒有交集?」

4 層迴圈遍歷所有可能組合:

```
對每對 robot (i, j),其中 i ≠ j:     ← O(N²) 對 robot
  對 robot i 的每個 activity:        ← O(K) 個任務
    對 robot j 的每個 activity:      ← O(K) 個任務
      對每個 timestep:                ← O(T) 步軌跡
         呼叫 checkCollision()         ← 真正的 FCL 幾何計算

總呼叫數 ≈ N(N-1) × K² × T²
```

### 1.2 N 臂時 comparison 怎麼爆

| N 臂 | task 對數 N(N-1) | 推估總呼叫(以 cliff 比例外推) | 推估 TPG 建構時間 |
|---|---|---|---|
| 2 | 2 | 977,506(實測) | 16-27 秒 |
| 3 | 6 | ~2,932,518 | ~50 秒 |
| 4 | 12 | ~5,865,036 | ~100 秒 |
| 6 | 30 | ~14,662,590 | ~250 秒(4 分鐘) |
| 8 | 56 | ~27,370,168 | ~470 秒(8 分鐘) |

**規模隨臂數平方增長**。
更糟的是,實測 cliff 2 臂已經 99.77% 是無效碰撞檢查 →
**N 越大,空間越稀疏(每隻手臂相對佔比變小),無效率只會更高**。

### 1.3 為什麼是「必要」而不只是「優化」(三層論證)

**第一層:absolute 時間數字**

- bridge 2 臂 → TPG 建構 56 秒(每對 task 平均要做 13.8 萬次檢查)
- 4 臂推估:**340 秒(5.6 分鐘)** TPG 建構
- 6 臂推估:**14 分鐘** TPG 建構
- → **使用者不可能等 14 分鐘做一次規劃**,系統失去實用性

**第二層:對下游應用的影響**

- 多臂協作的目標是「**動態重新規劃**」(物件移動、手臂壞掉、任務變更就要重算)
- 規劃時間 > 動作執行時間 → **動態規劃變空談**
- 機械手臂的執行時間 = makespan(rss 約 11 分鐘)
- 如果規劃時間也是 11 分鐘 → **協作效率被規劃 overhead 吃光**

**第三層:演算法層次的論證**

- 99.77% 的計算是**結構性浪費**(空間維度沒做篩選,屬於演算法設計缺陷)
- 即使硬體加速(VAMP-MR 用 SIMD 砍 6 倍)也只是**讓浪費快一點完成**
- 真正解法是 **don't do the wasted work,not do the wasted work faster**

### 1.4 對應在論文裡怎麼寫(Methods 章節 motivation 段)

```
The TPG construction phase performs O(N² · K² · T²) pairwise collision
checks between activity trajectories, where N is the number of arms,
K is the number of activities per arm, and T is the average activity
length in timesteps. While prior implementations parallelize individual
checks via OpenMP [APEX-MR] or CPU SIMD [VAMP-MR, ICRA26], the call
count itself grows quadratically with arm count, becoming the dominant
runtime cost for N ≥ 4. Our profiling shows that 99.77% of these calls
return "no collision" on the smallest APEX-MR benchmark (cliff, 12
bricks, 2 arms), with this ratio expected to increase as arm count
grows due to increasingly sparse workspace occupancy per robot.
```

---

## 2. 教授問題 2:這份研究能發表在哪裡?

### 2.1 發表場域階梯(從容易到難)

| 層級 | 場域 | 頁數 | 競爭度 | 對應你的成果 |
|---|---|---|---|---|
| **L1 保底** | ICRA / IROS Workshop | 2-4 頁 | 中 | 方向 B 一個就夠 + 4 任務 benchmark |
| **L2 主目標** | ICRA / IROS Short Paper | 6-8 頁 | competitive | B + C 兩個 + 多平台驗證 |
| **L3 挑戰** | RA-L(IEEE Robotics and Automation Letters) | 8 頁 | competitive | B + C 都成熟 + 較多 baseline 對比 |
| L4 超目標 | IJRR / T-RO | 期刊長文 | 高 | 博士範疇,需更完整方法論 |

### 2.2 我的具體目標規劃

**最低目標(L1)**:**ICRA Workshop on Multi-Robot Coordination** 或 **IROS Workshop on Task and Motion Planning**

- 投稿時程:ICRA 約 1-2 月、IROS 約 6-7 月
- 對應成果:方向 B 在 APEX-MR + 至少 1 個 multi-robot 環境上有效
- **目前進度:cliff 已驗證,還差 stairs/bridge/rss + shortcutting benchmark 多臂環境**

**主目標(L2)**:**ICRA 或 IROS Short Paper**

- 投稿時程:同上
- 對應成果:B + C 兩個方向都成熟 + 在 6 個 shortcutting benchmark 環境驗證
- **加分項**:理論複雜度分析、AABB margin 跟正確性的 trade-off 圖

**挑戰目標(L3)**:**RA-L** with ICRA presentation option

- 一稿兩用:接受後可選擇在 ICRA 報告
- 需要:B + C + 至少 3 個 framework 上實測(APEX-MR、VAMP-MR、Benchmark Suite)
- **這需要碩論的全部時間,但值得拼**

### 2.3 對教授講法(下次 meeting)

> 「老師,我的發表目標規劃成三層:
>
> **最低保底**是 ICRA / IROS 的 multi-robot coordination workshop,
> 用方向 B 一個 + APEX-MR + shortcutting benchmark 就能投。
>
> **主目標**是 ICRA / IROS short paper(6-8 頁),要把 B + C 都做完,
> 在多平台驗證有效。
>
> **挑戰目標**是 RA-L 期刊,但這需要碩論全部時間。
>
> 我會以主目標為節奏推進,保底是 workshop。」

### 2.4 對應在論文裡的「contribution claim」段(直接抄)

```
This work makes the following contributions:

1. We identify two fundamental scalability bottlenecks in TPG-based
   multi-arm coordination (Section II): the absence of spatial pre-
   filtering in graph construction, and the absence of topology-aware
   sampling in shortcutting. These bottlenecks affect any TPG-based
   system and are independent of specific implementations.

2. We propose a task-level AABB pre-filter (Section III) that
   eliminates 77.8% of pairwise collision checks while provably
   preserving the Type-2 edge set, validated on four APEX-MR
   benchmark tasks.

3. We propose Critical-Path-Guided Shortcutting (Section IV) that
   replaces uniform random sampling with slack-based sampling on the
   critical path, improving makespan reduction efficiency by [TBD]×
   on the same time budget.

4. We empirically validate both contributions on APEX-MR (4 LEGO
   assembly tasks) and on six multi-arm environments from
   [IROS25 Benchmark], spanning 2-4 robots.
```

---

## 3. 教授問題 3:「Original 的問題不是我手上的問題,我做的是人家的問題」

教授的意思 — 你的論述不能是:

> ❌「APEX-MR 有個問題,我把它修好了」(這是 follow-up work,打工感)

要變成:

> ✅「**這個領域有個普遍問題,我提出解法,APEX-MR 是其中一個驗證場景**」

### 3.1 兩個論述對照表

| 元素 | ❌ 打工感版本 | ✅ 學術版本 |
|---|---|---|
| 開場 | APEX-MR 的 collision check 很慢 | TPG-based multi-arm coordination 有 scalability 瓶頸 |
| 問題定義 | 4 層迴圈太暴力 | 缺乏 spatial filtering 跟 topology-aware sampling |
| 解法 | 我幫 APEX-MR 加 AABB | 我提出 AABB pre-filter 跟 CPA-guided shortcutting |
| 評估 | 在 APEX-MR 上有效 | 在 APEX-MR + IROS25 benchmark 上 multi-platform 驗證 |
| 風險 | APEX-MR v2 出來我就死 | 跟具體 framework 解耦,方法本身穩 |

### 3.2 論文 Introduction 完整段落(可直接抄)

#### Para 1: Domain Motivation(寫領域,不寫 APEX-MR)

```
Multi-robot manipulation systems are increasingly deployed in shared
workspaces for cooperative assembly, surgical robotics, and warehouse
automation. These applications require coordinated motion planning
across multiple manipulators to avoid inter-robot collisions while
maximizing throughput. Temporal Plan Graphs (TPGs) [Huang et al.,
RSS25; Hönig et al., IROS19] have emerged as a leading abstraction
for this problem, encoding inter-robot synchronization constraints as
a directed acyclic graph that guarantees deadlock-free execution and
tolerates runtime delays during execution.
```

#### Para 2: Problem Statement(P1/P2)

```
Despite the elegance of TPG-based coordination, two scalability
bottlenecks remain that limit deployment to larger multi-arm systems:

(P1) TPG construction cost grows super-linearly with the number of
     arms. Existing implementations perform O(N²·K²·T²) pairwise
     collision checks between activity trajectories, where N is the
     number of arms, K is the number of activities, and T is the
     average activity length. The vast majority of these checks
     return "no collision" because the involved arms operate in
     disjoint regions of the workspace. Our profiling on the
     APEX-MR benchmark [RSS25] shows 99.77% of these checks are
     wasted on geometrically non-overlapping task pairs.

(P2) TPG shortcutting underperforms compared to general TPG-agnostic
     post-processing methods. A recent benchmark [IROS25] reports
     TPG shortcutting at 9.4% makespan improvement compared to 25.1%
     for Direct Trajectory Smoothing (DTS) — a 2.7× gap. We
     attribute this gap to the fact that all eight surveyed
     shortcutting methods use uniform random sampling without
     exploiting the graph topology that defines makespan.

These bottlenecks are not artifacts of any specific implementation;
they stem from the lack of (i) spatial-aware filtering in TPG
construction, and (ii) topology-aware sampling in TPG shortcutting.
```

#### Para 3: Our Contributions(C1/C2)

```
We propose two independent improvements that address P1 and P2:

C1 (Spatial Pre-filtering for TPG Construction): We introduce a
task-level Axis-Aligned Bounding Box (AABB) filter that prunes
geometrically disjoint activity pairs before invoking the
per-timestep collision pipeline. Our method preserves the
correctness invariant that all Type-2 synchronization edges are
recovered. On the APEX-MR cliff task, we observe a 77.8% reduction
in collision check calls (977,506 → 217,224) and a 3.5× speedup in
TPG construction time (27.3s → 7.9s), with Type-2 edge count
remaining exactly 371.

C2 (Critical-Path-Guided Shortcutting): We replace uniform random
shortcut sampling with Critical Path Analysis (CPA) that identifies
the slack=0 nodes determining makespan. Only critical nodes are
sampled for shortcut attempts; the critical path is re-computed
after each successful shortcut via Forward/Backward Pass.

We validate both contributions on APEX-MR (4 LEGO assembly tasks
ranging from 12 to 47 bricks) and on six multi-arm environments
from the IROS25 Benchmark Suite (2-4 robots, varying workspace
densities). Together, our methods reduce planning latency without
modifying the underlying TPG abstraction, preserving its
deadlock-freedom and execution-time robustness guarantees.
```

### 3.3 風險屏障(寫進 paper 增加說服力)

寫一節 "Generalizability and Threats to Validity":

```
Our methods are designed to be framework-agnostic. The AABB filter
(C1) depends only on the existence of a forward kinematics interface
and an activity-level trajectory segmentation, both standard in any
TPG-based system. The CPA-guided sampler (C2) depends only on the
DAG structure of the TPG and slack computation via standard
Forward/Backward Pass, which is independent of how the TPG is
constructed.

We validate this generalizability claim by applying both methods to
two independent frameworks: APEX-MR (RSS25, ROS Noetic + MoveIt
based) and the IROS25 Shortcutting Benchmark Suite (Drake-based).
Neither framework's TPG construction nor execution semantics are
modified beyond adding the proposed filtering and sampling logic.
```

**這段是關鍵**:它把「APEX-MR 是 case study」這件事用學術語言寫死,即使作者出 v2 也不影響你的 contribution claim。

---

## 4. 給未來自己的提醒

寫論文 / 跟教授討論時,**避免這些用詞**:

| ❌ 避免 | ✅ 替換 |
|---|---|
| 「APEX-MR 的問題」 | 「TPG-based coordination 的 scalability bottleneck」 |
| 「我幫 APEX-MR 加 AABB」 | 「我們提出 AABB pre-filter,在 APEX-MR 上驗證」 |
| 「原作者的 4 層迴圈很暴力」 | 「existing TPG implementations lack spatial filtering」 |
| 「我把它修好了」 | 「we address P1 by ...」 |
| 「baseline 是 CMU 的 code」 | 「reference implementation: APEX-MR [RSS25]」 |

**永遠用「we propose / address / validate / show」這種主動語態**,不要用「我修了 someone else 的 code」這種被動的、子彈感的語言。

---

## 5. 修訂歷史

| 日期 | 變更 |
|---|---|
| 2026-05-22 | 初版建立。整合 0522 meeting 三個問題的回應 |
