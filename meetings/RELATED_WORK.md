# 相關研究 — 各篇 paper 與我研究的關係

**目的**: 為 paper related work 段落 + Slide 3.6 的論述基礎。
**更新日期**: 2026-06-09
**圖例**: ✓ = venue 已確認

---

# 🎤 Slide 3.6 口頭講解版(報告時念這個)

## 簡短表(Slide 3.6 顯示)

| 場域 | 論文 | 為什麼像 |
|---|---|---|
| RA-L | Solis 2021 | MAPF 轉連續 multi-robot |
| IROS | mr-shortcut 2025 | 我的直接前作 |
| ICRA | VAMP 2024 / cuRobo 2023 | 碰撞檢查加速 |
| RSS | APEX-MR 2025 | 我研究的 base paper |
| T-RO | Hartmann 2023 | 完整多臂 framework |
| AAAI | BTPG 2024 | TPG 拓樸改進 |
| ICAPS | Shaoul 2024 | 多臂 planning 加速 |
| WoMAPF | VAMP-MR 2026 | 同 lab,暖身 |

## 報告時逐個延伸講(口頭版)

**RA-L — Solis 2021**
> 「Solis 把 MAPF 的 CBS 改造成連續 multi-robot motion planning,
>  跟我『把 MAPF 演算法 paradigm 搬到 manipulation』的方向一樣。
>  RA-L 接受這類 8 頁 algorithmic improvement,rolling 投稿。」

**IROS — mr-shortcut 2025**
> 「mr-shortcut 是我整個 framework + benchmark 的來源,同 lab Jiaoyang Li 出的。
>  我用他們的 6 個多臂環境,reviewer pool 對這方向已認可。」

**ICRA — VAMP 2024 / cuRobo 2023**
> 「ICRA 已收兩篇碰撞檢查加速 prior work:VAMP 用 CPU SIMD,
>  cuRobo 用 NVIDIA GPU。我的 AABB broad-phase 是 algorithmic 維度,
>  跟它們正交。一個 venue 兩篇 prior work,證據強。」

**RSS — APEX-MR 2025**
> 「APEX-MR 就是我的 base paper,reviewer 對 TPG-based multi-arm assembly
>  已熟悉。RSS 門檻較高,適合完整版 C1+C2+多臂 scalability 都跑完再衝。」

**T-RO — Hartmann 2023**
> 「Hartmann 在 T-RO 發過多臂 long-horizon rearrangement 完整 framework。
>  T-RO 適合長文 + 完整方法論,適合畢業前 1 年累積完整實驗後最終投。」

**AAAI — BTPG 2024**
> 「BTPG 在 AAAI 改進 TPG 的 passing order 結構,跟我 C2 改 sampling
>  策略同維度。AAAI 接收 MAPF 系 paper,但廣 AI 競爭大。」

**ICAPS — Shaoul 2024**
> 「Shaoul 在 ICAPS 把 search-based multi-robot manipulation 用 experience
>  reuse 加速,跟我 algorithmic acceleration 路線對話。ICAPS 是 planning
>  領域 home venue,小眾但深。」

**WoMAPF — VAMP-MR 2026**
> 「VAMP-MR 同 lab 同 framework 就在這 workshop。
>  我 C1 早期 result 可暖身投,接受率友善。」

---

## 我研究的兩個 contribution(基準)

```
C1: Task-Level AABB Pre-filter
    - 在 TPG construction 之前用空間 bounding box 篩掉
      不可能碰撞的 task pair
    - 屬於 broad-phase filtering
    - Algorithmic 層級(不改 collision check 實作)

C2: TPG-Topology-Aware Shortcut Sampling
    - 用 critical path / Type-2 edge density / AABB overlap
      引導 shortcut sampling 該選哪段
    - 對打 random sampling(DTS)
    - Algorithmic 層級
```

---

# Group 1:同 lab,直接 lineage(CMU Jiaoyang Li 系列)

## 1. APEX-MR ✓

**Citation**:
> Huang, P.; Liu, R.; Liu, S.; Aggarwal, S.; Liu, C.; Li, J. 2025.
> "APEX-MR: Multi-Robot Asynchronous Planning and Execution for Cooperative Assembly."
> *Robotics: Science and Systems (RSS) 2025*. arxiv 2503.15836.

**核心 idea**:
- 雙臂 LEGO assembly 任務
- 提出多模式 TPG(含 pose / skill nodes,支援 attached objects 動態變化)
- 整合 task assignment + motion planning + 安全異步執行
- 開源 code:github.com/intelligent-control-lab/APEX-MR

**跟我研究的關係**: **這是我的 base paper**

- 我把 AABB pre-filter 插進 APEX-MR 的 `adg.cpp::findCollisionDeps()`
- 我用他們的 4 個 LEGO 任務(cliff/stairs/bridge/rss)當實驗 benchmark
- 我的論述定位:**APEX-MR 在 TPG construction 階段缺乏空間預篩(P1 瓶頸),
  AABB pre-filter 是補強**

---

## 2. mr-shortcut ✓

**Citation**:
> Huang, P.; Shaoul, Y.; Li, J. 2025.
> "Benchmarking Shortcutting Techniques for Multi-Robot Arm Motion Planning."
> *IROS 2025*. arxiv 2508.05027.

**核心 idea**:
- 多臂 trajectory shortcutting 方法的綜合 benchmark
- 提出 6 個多臂環境(dual_gp4 ~ panda_four_bins,2-4 臂)
- 比較 composite / prioritized / path / TPG / forward+backward loop 等 shortcut 策略
- 提出 RR (Round Robin) 跟 DTS (Dynamic Thompson Sampling) 兩個 multi-strategy 方法
- 開源 code + dataset:github.com/philip-huang/mr-shortcut

**跟我研究的關係**: **C2 的直接競爭對手**

- 他們證明 DTS / RR 是 SOTA shortcut method(makespan 改善 ~25%)
- 但都是 **random sampling 為核心**(只是有 memory)
- 我的 C2(Topology-aware sampling)直接對打 DTS
- 我的 paper claim:「用 TPG 拓樸資訊引導 sampling 比 random 更好」
- 我會用他們的 6 環境當 benchmark,直接 plug AABB 進去測 c(N)

---

## 3. VAMP-MR ✓

**Citation**:
> Huang, P.; Gao, C.; Li, J. 2026.
> "VAMP-MR: Vector-Accelerated Motion Planning and Execution for Multi-Robot-Arms."
> *AAAI 2026 Workshop on Multi-Agent Path Finding (WoMAPF)*. project page: vamp-mr.github.io/vamp-mr

**核心 idea**:
- 把 robot mesh 簡化成 spherized 球串
- 用 CPU SIMD (AVX2) 一次 batch 計算 8 個 robot config 的 FK + CC
- "Rake" strategy: 一次掃 8 個 config 同 batch 驗證 motion edge
- 整個 pipeline(planning + shortcut + TPG construction)加速 10-148×
- 在 LEGO 任務 RSS 上 TPG 建構 43s → 5.3s(8×)

**跟我研究的關係**: **scoop risk 已評估,正交可疊加**

- 他們做 **narrow-phase implementation 加速**(每次 CC 變快 100×)
- 我做 **broad-phase algorithmic 加速**(跳過不必算的 task pair)
- Algorithm 1 對每對 robot 都跑精確 INTERCC,沒有 task-pair broad-phase
- → 我的 AABB 補上這個 gap,跟 VAMP-MR 可疊加(multiplicative speedup)
- 我的 paper claim:「Algorithmic broad-phase + Implementation narrow-phase
  可串接,在 multi-arm scalability 上比單獨任一個都好」

---

# Group 2:Narrow-phase Collision Check 加速(同 problem,不同手段)

## 4. VAMP(單臂版)✓

**Citation**:
> Thomason, W.; Kingston, Z.; Kavraki, L. E. 2024.
> "Motions in Microseconds via Vectorized Sampling-Based Planning."
> *ICRA 2024*.

**核心 idea**:
- 單臂 motion planning 用 CPU SIMD 加速
- Spherized robot + 自製 compiler 產生 FK 程式碼
- 替換掉 FCL 的精確 mesh-mesh 碰撞檢查
- 達成 millisecond-level single-arm motion planning

**跟我研究的關係**: **VAMP-MR 的前作,跟我互補軸**

- 我在 paper 引用為「single-arm 版 SIMD CC 加速的代表」
- VAMP-MR 把 VAMP 擴展到多臂
- 我的 AABB 在 broad-phase 層級,跟 VAMP family 不衝突

---

## 5. cuRobo ✓

**Citation**:
> Sundaralingam, B.; Hari, S. K. S.; Fishman, A.; Garrett, C.; Van Wyk, K.;
> Blukis, V.; Millane, A.; Oleynikova, H.; Handa, A.; Ramos, F.; Ratliff, N.;
> Fox, D. 2023.
> "cuRobo: Parallelized Collision-Free Robot Motion Generation."
> *ICRA 2023*. (NVIDIA Robotics)

**核心 idea**:
- NVIDIA GPU CUDA 加速整套 motion planning pipeline
- IK / planner / shortcut / collision check 全部 GPU 並行
- 一次平行算 10,000+ robot config
- 比 FCL / MoveIt 快 100-1000×

**跟我研究的關係**: **NVIDIA 的 narrow-phase GPU 路線,跟我正交**

- 同樣是 **narrow-phase implementation 加速**(跟 VAMP-MR 同 family)
- 只是用 GPU 不是 CPU SIMD
- 我的 AABB 跟 cuRobo 也正交可疊加
- 我的 paper claim:「我的 broad-phase filter 跟 GPU/SIMD-based narrow-phase
  正交,可以掛在任一 backend 上(VAMP-MR / cuRobo / FCL)」

---

# Group 3:TPG 演算法改進(跟我 C2 同維度)

## 6. BTPG ✓

**Citation**:
> Su, Y.; Veerapaneni, R.; Li, J. 2024.
> "Bidirectional Temporal Plan Graph: Enabling Switchable Passing Orders
> for More Efficient Multi-Agent Path Finding Plan Execution."
> *AAAI 2024*. arxiv 2401.00315.

**核心 idea**:
- MAPF 領域,讓 TPG 在執行階段可以「動態切換通過順序」
- 用兩個 anytime 演算法構造 BTPG(naïve + optimized)
- 實測 reduce 不必要等待 8-20%

**跟我研究的關係**: **TPG 演算法改進的範例**(雖然在 MAPF 領域)

- 跟我的 C2 同維度:**「TPG 不是 static,可以加 topology-aware 改進」**
- BTPG 改善「執行階段的等待」,我改善「shortcut 階段的 sampling 策略」
- Paper 引用為「TPG topology-level algorithmic improvement 的先例」

---

# Group 4:多臂 Assembly / MRMP(背景文獻)

## 7. Hartmann et al. ✓

**Citation**:
> Hartmann, V. N.; Orthey, A.; Driess, D.; Oguz, O. S.; Toussaint, M. 2023.
> "Long-Horizon Multi-Robot Rearrangement Planning for Construction Assembly."
> *IEEE Transactions on Robotics (T-RO) 2023*.

**核心 idea**:
- 多臂 rearrangement planning(類似 assembly)
- 長 horizon 任務分解 + motion planning
- 強調多臂協作 + 長任務序列的整體 framework

**跟我研究的關係**: **同場景的完整 framework paper(寫 paper related work 用)**

- 他們做完整的 multi-arm assembly 系統(類似 APEX-MR 角度)
- 但不專注 TPG / collision check 加速
- 我 paper 引用為「多臂 assembly framework 的代表性 prior work」
- 不直接是我對打對手(他們做完整系統,我做加速)

---

## 8. Shaoul et al. ICAPS 2024 ✓

**Citation**:
> Shaoul, Y.; Mishani, I.; Likhachev, M.; Li, J. 2024.
> "Accelerating Search-Based Planning for Multi-Robot Manipulation by
> Leveraging Online-Generated Experiences."
> *ICAPS 2024*.

**核心 idea**:
- Search-based MRMP(CBS family)
- 用 online-generated experience(類似 learning from rollouts)加速
- 把過去 search 經驗存起來,新 query 時 reuse

**跟我研究的關係**: **algorithmic 加速但不同手段**

- 他們用 experience reuse,我用 spatial pre-filter
- 兩個都是「加速 multi-arm planning」但 algorithm 不一樣
- Paper 引用為「algorithmic acceleration of MRMP 的另一條路線」
- 可以放在「related approaches」對比

---

# 整體研究地圖(我的位置)

```
                  Algorithmic                Implementation
                  (改演算法)                 (改實作 / 硬體)
                  
  MAPF            BTPG (AAAI 2024)            (略)
  (mobile,        Shaoul ICAPS 2024
   discrete)      
                  ───────────────────────────────────────────
                  
  Manipulation    ★ 我的 C1 (AABB) ★           VAMP-MR (WoMAPF 2026)
  (robot arm,     ★ 我的 C2 (Topology-aware    VAMP (ICRA 2024)
   continuous)       Shortcut Sampling) ★      cuRobo (ICRA 2023)
                  
                  Hartmann (T-RO 2023, complete framework)
                  APEX-MR (RSS 2025, base paper)
                  mr-shortcut (IROS 2025, shortcut benchmark)
```

→ **我的 niche**:Manipulation 領域的 algorithmic broad-phase filter +
  topology-aware shortcut sampling

→ **沒被佔的位置**:Manipulation × Algorithmic 是 sparse 的,VAMP / VAMP-MR
  都在 Implementation 那欄。Hartmann / APEX-MR / mr-shortcut 是 framework /
  benchmark,不是 algorithmic micro-optimization。

---

# Paper Related Work 寫作模板

```
Recent works have addressed multi-arm motion planning efficiency from
two distinct directions: (i) implementation-level acceleration of
collision checking, and (ii) algorithmic improvements to the planning
pipeline.

On the implementation side, Thomason et al. [VAMP, ICRA 2024] proposed
SIMD-vectorized collision checking for single-arm motion planning,
achieving microsecond-level validation. Sundaralingam et al.
[cuRobo, ICRA 2023] take a parallel approach using NVIDIA GPU CUDA.
These ideas were extended to multi-arm settings by Huang et al.
[VAMP-MR, WoMAPF 2026], who introduced spherized robot geometry and
CPU SIMD batching to achieve up to 100× speedup on collision checking.

On the algorithmic side, the MAPF community has explored TPG-level
improvements. Su et al. [BTPG, AAAI 2024] proposed switchable passing
orders to reduce unnecessary waiting. Shaoul et al. [ICAPS 2024]
accelerated search-based multi-robot manipulation via online experience
reuse. However, these methods either operate in discrete grid domains
or focus on algorithmic dimensions distinct from broad-phase filtering.

Multi-arm manipulation specifically has been studied by Hartmann et al.
[T-RO 2023] (long-horizon rearrangement framework) and Huang et al.
[APEX-MR, RSS 2025] (asynchronous TPG-based assembly). For shortcutting,
Huang et al. [mr-shortcut, IROS 2025] benchmarked existing techniques
and demonstrated that random sampling (with multi-armed bandit selection)
remains the SOTA approach.

In this work, we extend algorithmic optimization to continuous robot-arm
trajectories through two contributions:
- C1: spatial broad-phase AABB pre-filtering at task-pair level
- C2: topology-aware shortcut sampling that exploits TPG structure
Both are orthogonal to implementation-level acceleration and can be
composed with VAMP-MR-style narrow-phase backends for multiplicative
speedup.
```

---

# 用法

1. **寫 paper related work** → 上面 template 直接改
2. **Slide 3.6 給老師看** → 用每篇的「跟我研究的關係」一句話
3. **Reviewer 質疑 prior art** → 翻這份文件找具體 paper + 引用
4. **發現新 paper** → 加進來,標 ✓
