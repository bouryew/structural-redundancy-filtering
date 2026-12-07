# 碩論方向現況 (2026-08-06)

**接續版**: 這份取代 `THESIS_DIRECTION_REVIEW.md` (2026-05 版) 跟 `STATUS.md` (2026-06 版), 反映到 8/5 老師 meeting 為止的當前進度。

**用途**:
- 跟別人講「你在做什麼」的權威版本
- 論文寫作參考
- 每次 meeting 前先讀

---

## 🎯 TL;DR (30 秒對外自我介紹)

> 「我研究**多機械手臂 motion planning 加速**。多手臂協作時, TPG (Temporal Plan Graph) 建構要做大量 pairwise 碰撞檢查, **99% 是浪費的**。
>
> 我提出 **Kinetic Data Structure (KDS) 三層 broad-phase filter** — 用時間 + 空間結構把不可能碰撞的 pair 早期過濾掉。**純演算法**, 不靠硬體加速。
>
> 對 SOTA 的 SIMD 硬體加速 (VAMP-MR, IROS 2026), 我**追近 81% gap**; 更重要的是**把我的 filter 加進 VAMP-MR 讓它自己更快 +29%** — 證明**演算法級 broad-phase 是 hardware-agnostic 的通用貢獻**。
>
> 目標明年春天 (2027 Q1) 口試, **論文投次級會議 (ICARA / AIM / CASE 2027) 主投 + 期刊 (JIRS) 備案**, IROS 2027 只當**天花板參考**不投 (老師明示太頂)。」

---

## 📖 Executive Summary (1 分鐘)

**問題**: 多手臂 (multi-arm) 協作 motion planning 的 TPG (Temporal Plan Graph) 範式, TPG 建構階段做 O(N² · K² · T²) 次 pairwise 碰撞檢查, 實測 **99.77% 回傳「無碰撞」**, 完全可以被 broad-phase filter 早期過濾掉 (但現有做法都直接進 FCL 精算)。

**現有做法都在優化 per-check narrow-phase**:
- **VAMP-MR (IROS 2026)** — CPU SIMD 一次算 8 configuration, 碰撞驗證加速 148× (multi-arm 直接對手)
- **VAMP (ICRA 2024)** — 單臂 SIMD 前身, 500×
- **cuRobo (NVIDIA)** — GPU 平行, 60-145× vs OMPL

**我的 baseline platform**: **APEX-MR (RSS 2025)** — LEGO 雙臂 assembly framework, MoveIt + FCL + 16-thread OpenMP, 主 contribution 是 asynchronous scheduling (+48% vs sequential), **本身沒做 broad-phase filter**。

**沒人做 broad-phase filter** — 在 pipeline 最前面就把「時空上不可能碰」的 pair 過濾掉, 減少進到 FCL narrow-phase 的呼叫次數。

**我的解法**: **KDS 三層 broad-phase filter**
- **Tier 1**: static swept-volume AABB (整段軌跡 bounding box 聯集) — 空間預過濾, 不是真 KDS
- **Tier 2 ⭐**: arm-level kinetic AABB(t) event queue (Kim 1998 KDS 精神, 主力)
- **Tier 3**: per-link kinetic AABB(t) event queue (81 對 link, 細粒度)

**驗證平台**: APEX-MR (雙 GP4 手臂 LEGO 組裝, 11 個 task)
- **3.86× wall-clock 加速** (10 tasks 平均, big_chair 排除因 baseline timeout)
- **追近 VAMP-MR SIMD SOTA 81% gap** — APEX 原版比 VAMP 慢 12.5×, 加 KDS 只慢 3.17× (9 tasks pooled)
- **Route C: +29% pooled speedup** — 把 KDS 加進 VAMP-MR, 8 scenes 490ms → 379ms
- **Coverage 100% vs 82%** — APEX+KDS 解 11/11, VAMP 只 9/11 (需 --optimize-poses)。**真 fail 2 個**: fish_high (ILP INFEASIBLE 各種 flag 都失敗) + faucet (RRT goal state 撞, 非 timeout)

---

## 🧬 問題定位 (P1 + refined thinking)

### P1: TPG 建構缺乏 broad-phase filter
- 4 層迴圈: O(N²) 對 robot × O(K²) 對 task × O(T²) 對 timestep
- APEX-MR 在雙臂 LEGO 上實測: **99.77% 碰撞檢查回傳「無碰撞」**
- N 從 2 → 4: collision check 從 9.7K → 527K (**54× 暴增**)
- **硬體加速只讓浪費快一點做完**, 治標不治本

### 我拒絕做的 P2 (原本規劃, 已 drop)
- 原本 `THESIS_DIRECTION_REVIEW.md` 提「TPG shortcut sampling 沒用拓樸資訊」
- 這個方向**沒動手做**, 因為:
  - KDS 3-Tier + Phase 2 + Route C 就吃滿一年時程
  - mr-shortcut (Huang IROS 2025) 已在做 shortcut 相關 benchmark
  - **主軸聚焦 broad-phase filter 比較有 novelty**

---

## 🎁 3 個 Contribution (實際做完的)

### C1: **Phase 1 KDS 3-Tier Cascade** — 主 contribution ⭐

**演化史**: 原本規劃是簡單 AABB pre-filter, 後來擴展成**3 層 hybrid**, 對應 Kim 1998 KDS 定義:

| Tier | 是什麼 | 對應 KDS 定義 |
|---|---|---|
| **T1** | Static swept-volume AABB (整段軌跡 bounding box union) | ❌ 不是真 KDS (無 event), 是 static prefilter |
| **T2 ⭐** | Kinetic AABB(t) event queue (arm 級, 時間變化) | ✅ 真 KDS, 主力 |
| **T3** | Per-link kinetic AABB(t) event queue (9 link × 9 link = 81 pair) | ✅ 真 KDS, 更細 |

**性能**:
- APEX-MR 11 個 LEGO task, wall-clock **3.86× 加速**
- FCL 呼叫縮減 **平均 73.8%** (最高 big_chair 88.5%)
- **big_chair 從 timeout (>15 分) 變 3.7 分** — 質變

**Ablation**:
- T2 是主力 (**2.82× 平均**)
- T1 便宜, 早期擋掉 32% pair
- T3 對大 task (>800 type-2 edges) 賺, 小 task 賠 → 論文說「T3 應自適應開關」

---

### C2: **Phase 2 Distance-KDS (Lipschitz bound)** — 額外 axis

**做法**: 用 Lipschitz bound 做**攤銷式 event skip** — 距離下界如果還很遠, 直接跳過 K 個 waypoint 不 check。

**性能** (3 seeds, 10 tasks, big_chair 排除):
- 額外 **+17% 加速**, 疊在 Phase 1 上
- **加乘: 3.86× × 1.17× = 4.52× 總加速**
- 最強 R 兩倍 (6.8s → 3.4s)

---

### C3: **Route C — Framework-agnostic 疊加 SOTA** ⭐ 核心差異化

**核心 idea**: 把 KDS filter 加進 VAMP-MR 的 `tpg.cpp`, 讓 SIMD SOTA 自己更快。

**性能** (9 arm-motion scenes, 只算 TPG 建構時間):
- 合計 490 ms → 379 ms
- **+29% pooled speedup**
- 最強 dual_gp4 4.44×

**論文論述**: 「我不是 VAMP-MR 的競爭者, 我是它的升級者」
- **證明 KDS 是 framework-agnostic** — 不像 SIMD 綁 CPU 架構
- 演算法級改進**可疊加**在硬體加速之上

---

### C4 (bonus): **Coverage 論述** — 100% vs 82%

- APEX + KDS: 11/11 LEGO tasks 全解
- VAMP-MR: 9/11 (加 `--optimize-poses` flag), 2 個真 fail:
  - **fish_high**: ILP INFEASIBLE (各種 flag 組合都失敗)
  - **faucet**: RRT goal state 在碰撞中 (goal collision, 不是 timeout)
- **多解 2 個 task 是 KDS scaling 的貢獻** (big_chair 是最好例子)

---

## 📊 現況數字 (4 個 killer number)

```
┌─────────────────────────────────────────────────────────┐
│ 1. Phase 1 內部: 3.86× 加速 (11 LEGO tasks, APEX-MR)   │
│ 2. 追近 SOTA: 從 12.4× 慢 → 3.17× 慢 (81% gap closure) │
│ 3. Route C: KDS + VAMP-MR = +29% (framework-agnostic)  │
│ 4. Coverage: 100% (11/11) vs VAMP 82% (9/11)           │
└─────────────────────────────────────────────────────────┘
```

**組合速率**: Phase 1 (3.86×) × Phase 2 (1.17×) = **總 4.52×** internal speedup

---

## 🏛️ 競爭者地圖 (更新, 2026-08 版)

### 直接對決 (同 domain, 同 venue)

| 論文 | Venue | 幹嘛 | 我 vs 它 |
|---|---|---|---|
| **VAMP-MR** (Huang) | IROS 2026 | CPU SIMD 硬體加速 148× | **我 3.17× 慢, 但 Route C 讓它 +29%** |
| **APEX-MR** (Huang, Liu et al) | RSS 2025 | 異步 framework (+48% vs sequential) | **我的 base**, build on top |
| **mr-shortcut** (Huang) | IROS 2025 | 多臂 shortcut benchmark | 我用它做 shortcut baseline, 沒直接對決 |

### 同技術路線但不同對象

| 論文 | Venue | 技術類似點 | 差異化 |
|---|---|---|---|
| **CAPT** (Ramsey, Kingston, Thomason, Kavraki) | RSS 2024 | Point cloud collision + SIMD, 10× | 他做 point cloud, 我做 arm kinetic AABB |
| **USQ** (Zhang et al) | WAFR 2024 | Quad-tree spatial filter, 2.8-11.8× | 他 2D mobile robot, 我 3D 手臂 |
| **iDb-RRT** (Ortiz-Haro et al) | IROS 2024 | RRT + primitives + trajopt 迭代, 10× | 他 kinodynamic (Acrobot/quadrotor), 我 arm broad-phase |
| **BITKOMO** (Kamat, Ortiz-Haro et al) | IROS 2022 | BIT* + KOMO 混合 (雙 7-DoF Panda) | 他 optimal MP hybrid, 我 broad-phase filter |

### Learning-based (不同 axis)

| 論文 | Venue | 技術 | 差異化 |
|---|---|---|---|
| **Neural MP** (Dalal, Pathak et al) — Best Student | IROS 2025 | 學習型 generalist policy, +23-79% 成功率 | **他不比速度, 靠 novelty** |
| **Harmonic MM** (Yang, Wang, Ehsani et al) — Best Paper | IROS 2024 | End-to-end RL 邊走邊操作, +17.6% 成功率 | 不同任務 (mobile manipulation) |
| **DLR Speeding Up MP** (Tenhumberg, Bäuml) | IROS 2022 | NN 猜初值 + CHOMP, 19-DoF humanoid 200ms | 用 learning 加速 OMP |

### 硬體加速

| 論文 | 硬體 | Speedup | 差異化 |
|---|---|---|---|
| **VAMP** (Thomason, Kingston, Kavraki) 單臂 | CPU SIMD, ICRA 2024 | 500× | 我純演算法, 不動硬體 |
| **cuRobo** (Sundaralingam et al, NVIDIA) | GPU CUDA | 60-145× vs OMPL | 我 CPU 演算法, framework-agnostic |

---

## 🎨 論文 story 定位 (要 frame 對)

### ✅ 對外 (期刊 / 會議 / 老師) 這樣講:

> 「Multi-arm TPG-based motion planning 有個結構性瓶頸: **99.77% 碰撞檢查回傳無碰撞** (cliff task 實測), 完全可以被 broad-phase filter 早期過濾。現有做法都優化 per-check narrow-phase (SIMD, GPU), 沒人做 broad-phase filter。
>
> 我提出 **KDS 精神的 3-Tier broad-phase filter for multi-arm TPG collision detection** — 據我所知是首度把 Kim 1998 KDS 套用到 multi-arm broad-phase 這個 domain。
>
> 三個正交貢獻:
> 1. **純演算法加速** (3.86× internal, 追近 SIMD SOTA 81% gap)
> 2. **Framework-agnostic 疊加** (Route C: 加進 VAMP-MR 讓 SOTA 自己 +29%)
> 3. **覆蓋率提升** (100% vs 82%, 因為 KDS scaling 讓 big_chair 從 timeout 變可行)
>
> 這是**與硬體加速正交的貢獻軸**, 可疊加 (Route C 證明), 且**建立在 Kim 1998 KDS 理論根基上** (§3 有完整對照與 disclaim)。」

### ❌ 別這樣講 (被貶低):

> 「我幫 APEX-MR 加了 AABB, 快了 3.86 倍」 (打工感, 沒有 story)

---

## 📅 時程 (2026-08 → 2027 投稿次級會議 + 期刊備案)

**目標**: **次級會議主投 + 期刊備案** · 口試 2027 Q1
**IROS 2027 只當天花板參考** (老師 6/12 + 8/5 明示 IROS 太頂, 主投 IROS 以下)

### 候選 venue

**主投會議** (3 選 1, 待跟老師 confirm):
- **ICARA 2027** (deadline 約 2026/9-10, 會議 2027/2 巴黎) — 最早 accept, 口試前拿到
- **AIM 2027** (deadline 2027/3/2, 會議 2027/6-7 Calgary) — 較知名, 但口試後才會議
- **CASE 2027** (deadline 約 2027/2-3 TBD, 會議 2027/8) — Automation focus

**期刊備案** (rolling, 隨時投):
- **JIRS** (Journal of Intelligent & Robotic Systems, Springer, IF 2.8) — 老師 6/18 說 OK
- **Advanced Robotics** (T&F, IF 1.6) — 另一 option

**不投** (老師明示太頂): IROS, ICRA, RA-L, RSS, T-RO, IJRR

---

### 建議時程 (Option A: ICARA 主投 + JIRS 備案)

```
2026-08-06 → 完成 (今天) — Phase A: KDS mapping 論述 ✅
  · Slide 5 頁, MD 詳解, 講稿都有了

2026-08-07 → 2026-08-13 (1 週) — Event count 實測 (回應 feedback #1)
  · 加 log counter 記錄實際 event 數
  · 證明 << O(N²·K) 上界

2026-08-14 → 2026-09-20 (5 週) — Phase B: Dynamic replan POC (回應 feedback #3)
  · 簡化 2-arm × 3-task benchmark
  · 手動製造 event 連鎖 case
  · 展示 sequential vs dynamic 節省

2026-09-21 → 2026-10-15 (~4 週) — 論文寫作 §1-§6
  · 若 ICARA deadline 是 2026/9-10, 這段要壓縮或提前
  · §3 KDS mapping (from Phase A)
  · §4.8 Dynamic replan POC (from Phase B)

2026-10 到 2026-11 — 投 ICARA 2027 (依 actual deadline)

2026-11 → 2027-02 — 等 ICARA 通知
  · 若 accept → 準備 2/2027 開會 → 口試前有 acceptance!
  · 若 reject → 立刻轉投 JIRS (期刊備案)

2027 Q1 — 口試 (最好情況: 已有 ICARA acceptance)

2027 之後 — JIRS revision cycle (若走備案路徑)
```

### 時程壓力**大幅減輕**

比 IROS 2027 (硬 deadline 3/1) 時程輕鬆很多:
- Phase B 有 5 週充分時間
- 論文寫作可以更慢 (期刊反正 rolling)
- 有 fallback: 會議被拒可以轉期刊, 不會 miss year

---

### 過關機率 (自估, 針對次級會議)

- **現狀不動投 ICARA**: 60-70% (次級接受率高)
- **加 Phase A (已完成)**: 75-80%
- **加 Phase A + B**: **85-90%** ⭐ 推薦投入
- **JIRS 備案**: 90%+ (期刊分量夠, review 較 friendly)

---

## 🚧 未解決問題 (老師 8/5 feedback 對應)

| # | 老師 feedback | 我的計畫 |
|---|---|---|
| 1 | Event 數不會像 O(N²·K) 那麼多 | 加 counter 實測 (Aug 20-26) |
| 2 | 整理跟 KDS 的實際關聯 | Phase A KDS mapping (Aug 6-19) |
| 3 | 不要等 task 完成再做下一動, 試連續 | Phase B dynamic replan POC (Aug 27-Sep 30) |
| 4 | 先看 IROS 2027 相關論文改進程度 (**當天花板參考**, 不投) | ✅ 已 survey 8 篇 IROS + 建 pptx v9 |
| 5 | 整理需要提供哪些內容 | 融進 Phase A KDS mapping section |

---

## 🎬 對應 paper structure

```
Title (擬): KDS-3T: Kinetic Data Structure 3-Tier Cascade for
             Broad-Phase Collision Filtering in Multi-Arm Motion Planning

Abstract: 3.86× internal speedup · 81% gap closure · +29% Route C · 100% vs 82% coverage

§1 Introduction:
  · Multi-arm TPG scalability bottleneck (99% waste)
  · Contribution axes: 3 orthogonal to hardware acceleration
  · Positioning vs VAMP-MR (Route C: I'm upgrading, not competing)

§2 Related Work:
  · Hardware acceleration: VAMP / VAMP-MR / cuRobo / CAPT
  · Data structure filters: USQ, iDb-RRT
  · Learning-based: Neural MP, Harmonic MM
  · Optimal MP: BITKOMO

§3 KDS Mapping (from Phase A):
  · Kim 1998 KDS definition
  · Our T1/T2/T3 vs KDS elements
  · Sampled vs analytical event detection

§4 Method:
  · §4.1 3-Tier Cascade (T1 static, T2 kinetic, T3 per-link)
  · §4.2 Phase 2 Distance-KDS (Lipschitz bound)
  · §4.3 Route C: framework-agnostic integration into VAMP-MR
  · §4.4 Dynamic replan POC (from Phase B)

§5 Experiments:
  · 11 LEGO tasks × 3.86× wall-clock
  · Ablation T1/T2/T3
  · Route C on 9 VAMP scenes
  · Coverage 100% vs 82%
  · Sensitivity (capsule radius)
  · Event count 統計 (from Aug 20-26)

§6 Discussion:
  · Framework-agnostic contribution
  · Limitations (sampled vs analytical)
  · Future: full dynamic replan (Phase C, out of scope for 本次投稿)
```

---

## 📚 我要別人記住我的**一句話**

> **「我做的是**演算法級 broad-phase collision filter for multi-arm motion planning, **可以疊加在任何 SIMD/GPU 硬體加速之上**, 純軟體達到 3.86× internal 加速 + 追近 SIMD SOTA 81% + 讓 SOTA 自己 +29%。」

**這句話涵蓋**:
- **What**: broad-phase filter
- **Domain**: multi-arm motion planning
- **Novelty**: framework-agnostic 疊加
- **Result**: 3 個具體數字
- **Positioning**: 不跟 SIMD 打, 疊加它

---

## 🗒️ 版本歷史

| 日期 | 版本 | 主要變更 |
|---|---|---|
| 2026-05-22 | THESIS_DIRECTION_REVIEW.md v1 | 原 C1 + C2 規劃 |
| 2026-06-09 | STATUS.md v1 | C1 已實作, C2 待設計 |
| 2026-08-06 v1 | THESIS_DIRECTION_2026_08.md | KDS 3-Tier + Phase 2 + Route C + Coverage |
| **2026-08-06 v2** | 本檔 (updated) | **Target 校正: IROS 只當天花板參考, 主投 ICARA/AIM/CASE 次級會議 + JIRS 期刊備案** |
| **2026-08-06 v3** | 本檔 (checked) | **Executive Summary + 競爭者地圖數字/作者名校正, 「首個」claim 軟化為「據我所知首度套用」** |
