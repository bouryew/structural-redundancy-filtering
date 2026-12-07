# 3 篇 IROS 論文補充分析 (2026-08-06)

**接續 4_IROS_PAPERS_ANALYSIS.md, 補這 3 篇** (iDb-RRT, DLR, BITKOMO)
**框架**: 原本狀態 → 這篇改了什麼 → 最終結果 → 損失了什麼 → 優化了什麼

---

## 📄 論文 5: iDb-RRT — Sampling-based Kinodynamic MP (IROS 2024)

**arXiv**: 2403.10745 · **作者**: Ortiz-Haro, Hönig, Hartmann, Toussaint, Righetti (NYU, TU Berlin, ETH Zurich)

### 原本狀態 (Before)

- **RRT** (Rapidly-exploring Random Trees) 對「純幾何規劃」很有效 (只考慮 joint config, 兩點用直線連)
- **但加了 dynamics 就變超難** — 因為要:
  - **解 two-point boundary value problem** (兩端狀態指定, 計算貴, 通常沒解析解要用非線性最佳化)
  - **或者**傳播隨機 control input (但這對非線性系統例如四旋翼機根本沒用, 隨機亂輸入直接讓系統不穩定)
- **RRT-Connect (bidirectional)** 在 kinodynamic 情境**根本沒法做**
- 前一版 **iDb-A*** (作者前作): 收斂到最佳解好, 但**初解太慢**, 特別在大環境
- 傳統做法: 純幾何 RRT 找路徑 + trajectory optimization (TO) 修 dynamics → **guess 若不含 dynamics 資訊, TO 常 fail**

### 這篇改了什麼 (Changed)

**核心概念**: 把「motion primitives (短軌跡)」+ 「允許 discontinuity 的 RRT 搜尋」+ 「trajectory optimization 修 discontinuity」三個東西合起來:

1. **RRT 節點連接不需精確**, 允許有小的 discontinuity (**db-RRT** — discontinuity-bounded RRT)
2. 搜尋完後用 trajectory optimization **把 discontinuity 修掉**
3. **迭代**: 若失敗就增加 motion primitives 數量、縮小 discontinuity bound
4. 支援 **forward 和 bidirectional** 兩種模式 (iDb-RRT-F / iDb-RRT-C)

### 最終結果 (Result)

**Benchmark**: 30 個問題 × 8 個不同 dynamical systems (Acrobot, Unicycle, Car+Trailer, Quadrotor v0/v1, Planar rotor, etc.)

**成功率**:
- iDb-RRT-F 跟 iDb-RRT-C **幾乎所有問題 100% 成功率** (只 2 個問題掉到 80-90%)
- **iDb-RRT-C 是 19 個問題中最快的** (F 是 6 個)
- Kino-RRT (OMPL 版): fail 11/30 問題
- Geo-RRT-TO: 只解 18/30 問題成功率 > 50%
- iDb-A*: 也 100% 成功 (除了一個), **但初解時間都被 iDb-RRT-C 完敗**

**具體時間** (中位):
- Acrobot Swing up: iDb-RRT-C **0.25 s** vs Geo-RRT-TO 0.82 s
- Car with trailer Park: iDb-RRT-C **0.05 s** vs iDb-A* 0.11 s
- 論文 abstract: **up to 10× faster** 尤其在**長軌跡或狹窄通道**

### 損失了什麼 (Lost)

- 需要**預先準備 motion primitives library** (至少 200 個初始 primitives)
- **cost (路徑最佳性)** 比 iDb-A* 略差 — RRT 隨機性導致
- 對 agile system (飛機) 需要 0.5-4s 才能算 14 秒軌跡, 若要更快要 discretization 從 0.01s 改到 0.05s (再快 5×, 但精度降低)
- **參數要 tune**: initial primitives 數、discontinuity bound δ

### 優化了什麼 (Optimized)

- **10× faster** 尤其複雜場景
- **從 kinodynamic RRT 100% 收斂率不到 63% → iDb-RRT 100%**
- **支援 bidirectional** (前所未有於 kinodynamic RRT)
- 覆蓋 8 個不同 dynamical systems (通用性強)
- **Anytime + probabilistically complete**

---

## 📄 論文 6: Speeding Up MP through Deep Learning (IROS 2022, DLR)

**arXiv**: 2311.08345 · **作者**: Tenhumberg, Burschka, Bäuml (DLR + TUM)

### 原本狀態 (Before)

- 高 DOF 機器人 (人形 19-DOF) motion planning 在複雜障礙環境非常慢
- **兩大主流**:
  - **Sampling-based (SMP)**: RRT 等, 保證找到解, 但搜尋空間隨 DOF 指數爆炸 → **vanilla SMP 不 scale**
  - **Optimization-based (OMP)**: CHOMP, STOMP, TrajOpt 等, 收斂快, 但**只到 local minimum, 強烈依賴初值**, 非凸問題常 fail
- **多起始點 (multi-start)** 是 OMP 標配, 但**大幅拖慢速度**
- **前人嘗試「用 experience 加速 OMP」**:
  - Jetchev & Toussaint: 存軌跡 database 查最近的當初值 (但只對固定環境有效)
  - Merkt et al.: 改進 database, 測 humanoid (但只小幅變動環境)
  - Ichter et al., Strudel et al.: 用神經網路 (PointNet), 但**大部分只在 2D 或固定環境測**
- **問題**: 之前的「neural motion planning」**不能 scale 到複雜 3D + 未見環境**

### 這篇改了什麼 (Changed)

1. **引入 Basis Point Set (BPS)** — 從電腦視覺借的**環境緊湊表示法**, 讓神經網路能有效訓練並泛化到多種 3D 世界
2. **精心設計的訓練 scheme** (elaborate training scheme)
3. **神經網路預測 OMP 的初值** (educated initial guess), 而不是 random multi-start
4. **CHOMP 加 substeps** — 明確計算 swept volume 保證兩個 waypoint 間不會漏 collision
5. **自製新的 dataset** — 用 simplex noise 生成隨機 3D 世界, 用 OMP 產生最佳解訓練

### 最終結果 (Result)

- **DLR humanoid Agile Justin 19-DOF**, 挑戰性障礙環境
- **200 ms 找到可行軌跡** (1 個 CPU core)
- **成功率 100%** (訓練環境內)
- 神經網路猜的初值配合 OMP, **大幅擊敗 random multi-starts**
- 首次成功用**整合 3D 感測器的高解析世界模型**做真實世界實驗
- **測試在未見環境, 泛化性強** (不像前人只限固定環境)

### 損失了什麼 (Lost)

- **需要大量訓練資料** — 要跑 OMP 生成 optimal path 當 ground truth (資料生成成本高)
- **神經網路本身不保證找到解** — 只是給初值, 最終還是靠 OMP 收斂
- **BPS 表示法有 encoding 誤差** — 高分辨率場景要更多 basis points
- **只針對「相同機器人」** — 若換機器人幾何要重訓練
- CHOMP substep 計算增加了 per-iteration 成本 (換來準確 swept volume)

### 優化了什麼 (Optimized)

- **19-DOF humanoid 200 ms 完成規劃**, 1 個 CPU core, 非常實用
- **100% 成功率**, 遠超之前 neural MP 工作 (那些只在 2D 或固定環境有效)
- **泛化到 unseen 3D 環境**
- **實時 sensor-integrated 真實實驗**成功
- 為 reactive planning + 高階任務 (多步 sub-tasks) 打開大門

---

## 📄 論文 7: BITKOMO — Combining Sampling and Optimization (IROS 2022)

**arXiv**: 2203.01751 · **作者**: Kamat, Ortiz-Haro, Toussaint, Pokorny, Orthey (TU Berlin, KTH, BITS Pilani)

### 原本狀態 (Before)

- **Sampling-based (BIT*, RRT*, FMT*)** — 保證漸近最佳, 但**收斂很慢** (新更好的解只在 sample 到附近時才出現), 且產生**不平滑的軌跡需要 post-processing**
- **Trajectory optimization (KOMO, CHOMP, STOMP, TrajOpt)** — 用梯度和二階資訊, **收斂快到 local optimum**, 但:
  - **不保證找到解** (可能收斂到 infeasible 或 local min)
  - **強烈依賴初值品質**
  - 在多障礙 / 狹窄通道容易 fail
- **兩者結合**: 通常做法是**先 sampling 後 optimization** (post-processing), 但這樣**沒真正解決 sampling 收斂慢的問題**

### 這篇改了什麼 (Changed)

1. **BITKOMO** — **BIT* 和 KOMO 深度整合**, 邊 sample 邊 optimize
   - BIT* iteratively 生成非最佳初始路徑
   - **KOMO 立即 optimize 該路徑** → 快速收斂到 local minimum
   - 最佳化後的 cost **回饋給 BIT*** 做更 informed 的下一輪 search
2. **Relaxed Edge Collision Checking** — 新 collision check 方式:
   - 傳統 BIT* 對每個 edge 要**完整 collision-free** 才加入 tree
   - 新方法**允許 partial collision 的 edge 留在 tree**, 因為 KOMO 之後會**把 invalid path 推出 collision**
   - **level-wise checking**: 先 check 中點 (level 1), 再 quarter 點 (level 2), 逐次細化, 直到 collision 或達到精度
3. **保留 BIT* 的 asymptotic optimality guarantee** (不犧牲)

### 最終結果 (Result)

**Benchmark**: 6 個機器人場景 (2D Disc, Kuka from shelf, Kuka into box, Two Fixed Pandas, Two Mobile Pandas, One Mobile Panda)

**主要 findings** (aggregate plot Fig. 1):
- **BITKOMO 收斂比 BIT* 快很多** (時間軸上更早達到低 cost)
- **BITKOMO 成功率跟 BIT* 相近** (~90-100% 依場景)
- **KOMO 自己**: **超過一半的場景 fail** (fail rate > 50%)
- BITKOMO **succeeds when KOMO fails**
- 特別在**狹窄通道**、**high-dimensional (雙 7-DoF Panda)**、**大障礙**場景表現好

### 損失了什麼 (Lost)

- **不是純速度贏 KOMO** — 在 KOMO 能收斂的簡單場景, KOMO 直接跑最快
- **實作複雜**: 要整合 BIT* + KOMO + relaxed edge checking 三個模組
- Relaxed edge 引入額外參數 (level, cmax cost bound) 要 tune
- **每個 edge 更新後 KOMO optimize 也有 overhead**
- 目前只測 6 個場景, 有限 domain

### 優化了什麼 (Optimized)

- **收斂速度大贏 BIT*** (Fig. 1 aggregate plot)
- **KOMO fail 的場景 BITKOMO 也能解**
- **保留 asymptotic optimality guarantee**
- **雙 7-DoF Panda 高維空間 + 狹窄通道**都能解 (實用性強)
- **anytime** 特性

---

## 🎯 這 3 篇的**共同主題**

| 面向 | iDb-RRT | DLR | BITKOMO |
|---|---|---|---|
| **對象** | kinodynamic (Acrobot, Quadrotor 等) | 19-DOF humanoid | 手臂 (雙 7-DoF Panda) |
| **核心 idea** | RRT + motion primitives + TO 迭代 | 神經網路預測 OMP 初值 | BIT* + KOMO + relaxed edge |
| **主要 delta** | **10× faster**, 100% 成功率 | **200ms / 19-DOF**, 100% 成功率 | **KOMO fail 也能解** + BIT* 更快收斂 |
| **對比 baseline** | OMPL Kino-RRT, Geo-RRT-TO, iDb-A* | random multi-start OMP, prior neural MP | BIT*, KOMO 單獨 |
| **實體實驗** | 純模擬 (但 30 problems × 8 systems 很多) | **有** (DLR Agile Justin) | 純模擬 6 場景 |
| **主要限制** | 需 primitives library, cost 略差於 iDb-A* | 需大量訓練資料 | 實作複雜, 只測 6 場景 |

---

## 🎯 對 Roy 論文的**進一步啟示**

### 1. **迭代 / 混合式 是 IROS 常見套路**
- iDb-RRT: RRT + TO 迭代
- BITKOMO: BIT* + KOMO 混合
- **你的 KDS**: T1 (static) + T2 (kinetic) + T3 (per-link) **三層混合**, 精神類似, 論文可強調「hybrid layered approach」

### 2. **主動處理「baseline fail 的場景」是加分項**
- BITKOMO: 「KOMO fail 也能解」是主賣點之一
- iDb-RRT: 「Kino-RRT fail 11/30, 我 100%」
- **你的**: 「big_chair APEX baseline timeout, 加 KDS 3.7 min 完成」— **這個 killer example 你已經有了, 論文要突出**

### 3. **多場景 / 多系統 benchmark 增加說服力**
- iDb-RRT: 30 problems × 8 dynamical systems
- BITKOMO: 6 場景
- Neural MP: 64 real-world tasks × 4 environments
- **你的**: 11 LEGO tasks (單一 domain 但夠深) — **論文可考慮加 1-2 個非 LEGO domain 增加通用性**

### 4. **真實硬體實驗是差異化**
- DLR Agile Justin, Neural MP Franka, Harmonic MM 真實公寓, B4P + iDb-RRT + BITKOMO 純模擬
- **你的**: 你有雙 GP4 setup, **一定要有真實硬體 demo**, 這是 IROS 加分關鍵

### 5. **論文標題公式 (看這 8 篇歸納)**
```
[方法名]: [核心技巧] for [目標問題] with [關鍵特色]
```
例:
- iDb-RRT: **iDb-RRT: Sampling-based Kinodynamic MP with Motion Primitives and Trajectory Optimization**
- BITKOMO: **BITKOMO: Combining Sampling and Optimization for Fast Convergence in Optimal MP**
- B4P: **B4P: Simultaneous Grasp and Motion Planning for Object Placement via Parallelized Bidirectional Forests**

**你可以叫**: **KDS-3T: Kinetic Data Structure 3-Tier Cascade for Broad-Phase Collision Filtering in Multi-Arm Motion Planning**
