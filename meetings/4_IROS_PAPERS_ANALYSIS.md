# 4 篇 IROS 論文深度分析 (2026-08-06)

**框架**: 原本狀態 → 這篇改了什麼 → 最終結果 → 損失了什麼 → 優化了什麼

---

## 📄 論文 1: Learning Goal-Directed Object Pushing (IROS 2025)

**arXiv**: 2403.17667 · **作者**: Dengler, Del Aguila Ferrandis, Moura, Vijayakumar, Bennewitz (Bonn + Edinburgh)

### 原本狀態 (Before)

- **MPC-based**: 追隨離線計算好的軌跡, 但無法處理大擾動 (需要離線重算)
- **RL 在自由空間 pushing**: 前作 Del Aguila Ferrandis [12] 只做無障礙推物
- **Dengler [9]**: 唯一有做「有障礙 pushing」的 model-free RL, 但**需要預先算好的全局路徑指引**, 且只考慮目標位置 (不考慮朝向)
- **RRT-based (Pasricha [10])**: 產生的動作不平滑, 無法精確控制物體 pose, 對非抓取式 pushing scale 很差
- **預先算 corridor (Krivic [19])**: 容易困在 local minima, 產生震盪行為

### 這篇改了什麼 (Changed)

1. **拿掉「預先算好的全局路徑」依賴** — RL agent 自由探索, 可能找到更聰明的路徑 (例如繞開稠密障礙)
2. **加 location-based attention (從 Vision Transformer 借來的想法)** — 對 occupancy grid map 做輕量注意力, 只 focus 在相關的空間特徵
3. **同時考慮位置 + 朝向** — 前人只做 2D 位置
4. **Categorical exploration** — 處理接觸切換的多模態動態
5. **LSTM policy network** — 捕捉時間 dynamics (摩擦、慣性)

### 最終結果 (Result)

**2000 個隨機 episode 平均**:

| 場景 | 我方 (Location-Attention) | CNN baseline |
|---|--:|--:|
| Training | **97.1%** 成功率 | 88.5% |
| Circular | **95.6%** | 84.7% |
| Cross-Shape | **94.1%** | 84.5% |
| T-Shape | **93.5%** | 85.3% |
| L-Shape | **90.2%** | 83.8% |
| Dynamic | **84.3%** | 73.5% |
| **Dual Obstacles (最難)** | 48.1% ⚠️ | **57.9%** (輸給 CNN) |
| Dual fine-tuned | **91.2%** | 61.1% |

**碰撞率也普遍較低** (2-4%, 只有 Dual 高到 50%)。

### 損失了什麼 (Lost)

- **Dual Obstacles 場景 (最難) 沒有 fine-tune 時, 反而輸給 CNN** (48.1% vs 57.9%)
- 需要更高計算成本處理 occupancy grid 高維表徵
- 訓練時 grid layout 固定 (不改變), 需要 hardware 動態更新才能處理動態物體
- **baseline Dengler [9] 沒了全局指引就完全不收斂** — 只是這篇解決了這個問題

### 優化了什麼 (Optimized)

- **+7-30% 成功率** 改進 vs CNN 特徵萃取
- **不需要預先計算全局路徑**
- 同時處理目標**位置 + 朝向**
- 對動態障礙物 robust
- 真實 KUKA iiwa 手臂實測成功

---

## 📄 論文 2: B4P — Simultaneous Grasp and Motion Planning (IROS 2025)

**arXiv**: 2504.04598 · **作者**: Leebron, Ren, Chen, Hang (Rice University)

### 原本狀態 (Before)

- **傳統 pick-and-place**: 依序做 grasp planning → placement planning → motion planning
- **這種解耦造成 sub-optimality**: 選錯 grasp 可能讓後續 motion 走不通 (尤其在狹窄通道)
- **Bidirectional RRT (Shared/Individual)** 在少 thread 或狹窄場景**完全解不出來**
- 現有工作要嘛只做 grasp planning, 要嘛只做 motion planning, **沒人統合三者同時解**

### 這篇改了什麼 (Changed)

1. **統一 framework 同時解 grasp + placement + motion**
2. **Bidirectional Forests**: 
   - "pick forest" 從**可行 grasp region 出發**
   - "place forest" 從**可行 placement region 出發**
   - 兩森林同時往中間長, 找配對連接
3. **Path Repair** 機制 — 修補未完成路徑
4. **並行化** (thread 越多加速越強, 甚至超線性)
5. **模組化** — 可搭任何 grasp / placement planner

### 最終結果 (Result)

**Time (秒) / Success rate — 30 threads, 3 個任務對比**:

| Task | Shared 基線 | Individual 基線 | **B4P (Ours)** |
|---|---|---|---|
| **2D Maze** (120s budget) | 0/10 fail | 4/10, 63.16s | **10/10, 5.42 ± 2.79s** |
| **Stick-on-Shelf** (180s) | 0/10 fail | 5/10, 26.2s | **10/10, 0.124 ± 0.034s** ⭐ |
| **Grocery-Shelf** (120s) | 0/10 fail | 2/10, 103s | **10/10, 2.03 ± 1.45s** |

- **少 thread (1-4)**: baseline 全 fail, B4P 也部分 fail 但已比 baseline 好
- **多 thread (16-30)**: B4P **超線性加速** (30 threads 快 > 30 倍)

### 損失了什麼 (Lost)

- **1 thread B4P 也常 fail** (Stick-on-Shelf 例外), 需多 thread 才穩
- **並行化的實作複雜度** — 需要 multi-threading 支援
- **Grocery-Shelf 的加速比 Stick-on-Shelf 差**, 因為有效 grasp 選項多 (bidirectional 效益減少)
- 記憶體多佔 (多顆 tree 同時建立)

### 優化了什麼 (Optimized)

- **10/10 成功率 vs baseline 的 0-5/10**
- **秒級解 vs baseline 的分鐘級 (Stick-on-Shelf 0.124s vs 26s)**
- **超線性 threads 加速** (30 threads > 30 倍)
- **首度統合 grasp + motion + placement**
- **可插拔 modular** — 任何 grasp/placement planner 都能整合

---

## 📄 論文 3: Neural MP — A Generalist Neural Motion Planner (IROS 2025 Best Student Paper)

**arXiv**: 2409.05864 · **作者**: Dalal, Yang, Mendonca, Khaky, Salakhutdinov, Pathak (CMU)

### 原本狀態 (Before)

- **每個新問題都從零開始 planning** (sampling-based RRT/PRM, search A*, trajectory optimization)
- **複雜場景要花好幾分鐘** — 人類卻能秒級 reactive 避障
- **前 SOTA neural MP (MπNets)**: 訓練 3.27M 軌跡, 但**場景多樣性差** (單一大障礙、原始物件、間距寬鬆)
- **無法利用過去經驗** — 每次都白算一次

### 這篇改了什麼 (Changed)

1. **超大規模程序化場景生成 (1M 場景)** — 多個大障礙、複雜 mesh (Objaverse 資料集)、緊密排列
2. **蒸餾 (Distillation)** — 用 SOTA 傳統 MP (AIT*) 生成 expert demo, 訓練 reactive 神經網路
3. **GMM 輸出** — 處理多模態 action 分佈
4. **Test-time optimization** — 用線性模型預測未來狀態, 選 100 條軌跡中最安全的
5. **Sequence modeling** (LSTM) — 捕捉時序 dynamics

### 最終結果 (Result)

**真實世界 64 個任務, 4 種環境**:
- **+23% 成功率** vs sampling-based (AIT*)
- **+17% 成功率** vs optimization-based (Curobo)
- **+79% 成功率** vs learning-based (MπNets)
- **Planning time 2 秒** vs 傳統方法幾分鐘

**MπNets benchmark 模擬 5400 test problems**:
- MπNets: 58.09% 平均
- **Neural MP (Global expert): 83.70%**
- **Neural MP (Hybrid expert): 90.13%**

**真實世界 (Bins/Shelf/Articulated)**: **95.83%** 成功率
**任務越難, 我方領先幅度越大**

### 損失了什麼 (Lost)

- **需要極大 sim compute** 生成 1M 場景
- **對 point-cloud 品質敏感**
- Base policy 有時會撞 → 一定要 test-time optimization 修正
- **沒 Objaverse mesh** 只用 cuboid, 真實世界成功率掉到 43.75% (vs 有 Objaverse 81.25%)
- **In-hand 物件 out-of-distribution** (sword, board game) base policy 大量碰撞, 靠優化步驟救回來

### 優化了什麼 (Optimized)

- **+20% 平均成功率**
- **速度 orders of magnitude 快** (秒 vs 分鐘)
- **Zero-shot 泛化** 到新場景、新物件、in-hand 物件
- **Closed-loop reactive** 規劃 (可處理動態障礙)
- **只需 4 個 RGB camera** 部署到真實機器人
- **靠 novelty 拿 IROS 2025 Best Student Paper**, 不是靠純速度

---

## 📄 論文 4: Harmonic Mobile Manipulation (IROS 2024 Best Paper on Mobile Manip)

**arXiv**: 2312.06639 · **作者**: Yang, Kim, Hendrix, Kembhavi, Wang, Ehsani (UCSD + Allen Institute)

### 原本狀態 (Before)

- **傳統做法**: 把 navigation 跟 manipulation 拆成兩個獨立模組
- **高層 LLM 或 motion planner** 拆解行為 → 依序執行
- **無法處理需要同時動的任務** (例如開門 — 手要抓門把, 腳要退開)
- **物理限制**: Stretch robot 只有 3-DOF 手臂, 清桌子要靠手 + base 同時動才夠得到
- **效率差** — 循序執行, 一個做完才動下一個

### 這篇改了什麼 (Changed)

1. **End-to-end learning** — navigation + manipulation **共同優化**, 不再拆
2. **ProcTHOR 700 houses 訓練** — 光照真實模擬
3. **擴充 ProcTHOR 加了新任務** — 開門、清桌 (原本沒這些)
4. **只用 RGB + arm proprioception** (不需要 depth camera)
5. **Zero-shot Sim2Real** — 訓練完直接部署到真實公寓, 完全不 fine-tune

### 最終結果 (Result)

**任務成功率 (%)**:

| Task | Two-Stage 基線 | ReLMoGen 基線 | **HarmonicMM (Ours)** |
|---|--:|--:|--:|
| Cleaning Table | 0.0% | 25.1% | (higher) |
| **Opening Door (Push)** | 0.0% | 51.7% | **80.0%** |
| **Opening Door (Pull)** | 0.0% | 40.7% | **51.2%** |
| Opening Fridge | 0.0% | 0.0% | ~47% avg |

- **平均 +17.6% 絕對成功率改進**
- **真實公寓** (未見過, 無 fine-tune): 47% 平均成功率
- **Opening Door (Push) 在未見過的房子**: 80%

### 損失了什麼 (Lost)

- **沒 proprioception 就慘**: Opening Door (Pull) 從 51.2% → 5.2%
- **需要 700 houses 大量模擬訓練資源**
- **Opening Fridge 和 Pull 較難** (空間會越開越窄)
- **Two-Stage 基線 0%** 是不公平比較 (但作者是要證明「拆開做根本 fail」)

### 優化了什麼 (Optimized)

- **+17.6% 平均絕對改進**
- **能做「同時動」的任務** (拆開做的方法完全 fail)
- **Zero-shot Sim2Real** 到未見過公寓
- **只用便宜 RGB camera**
- **新的 benchmark for the field**
- **拿 IROS 2024 Best Paper Mobile Manip** (3645 篇裡選出來)

---

## 🎯 4 篇的**共同 pattern** — 對你論文的啟示

| 面向 | 4 篇論文的做法 |
|---|---|
| **報 delta 方式** | Learning MP 靠 **success rate 改進 %**, B4P 靠 **success/time 對比表**, Harmonic 靠**絕對 %**, Neural MP 靠**成功率 X-Y%** |
| **對比基線** | 都跟**多個 baseline 比** (至少 2-3 個), 不只跟一個 SOTA |
| **實驗規模** | Neural MP 64 tasks × 4 environments, B4P 3 tasks × 30 threads, Harmonic 4 tasks, Learning MP 8+ 場景 |
| **主動 disclaim** | 都**主動承認限制** (需大計算、對 point cloud 敏感、需 proprioception 等) |
| **實體實驗** | 4 篇都有真實機器人實測 (KUKA, Franka, Stretch, 甚至真實公寓) |
| **不靠純速度贏** | Neural MP + Harmonic MM 都是 Best Paper 級, **都不是靠速度贏, 是靠 novelty + coverage** |

## 🎯 對你 IROS 2027 論文的建議

1. **表格 style 學 B4P** — 明確列 baseline vs ours 的 time/success rate, 每個 configuration 都列
2. **主動 disclaim 學 Neural MP** — 「我方對 X 敏感」、「無 Y 就會 fail」的誠實態度反而是加分
3. **講 story 學 Harmonic** — 「這個問題傳統做法根本 fail」 (你的: VAMP 對 fish_high infeasible, APEX baseline timeout on big_chair)
4. **報 delta 學 Neural MP** — 用「vs 3 種不同類型 baseline」的方式 (VAMP 硬體 · APEX-MR baseline · APEX + KDS)
5. **實體實驗學所有 4 篇** — 至少要有一個真實機器人測試, 別純模擬
