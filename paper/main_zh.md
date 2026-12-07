# 多關節機器人協同運動規劃的結構冗餘過濾器

**英文題目 (投稿用)**: *Structural Redundancy Filtering for Scalable Multi-Articulated-Robot Coordinated Motion Planning*

**作者**: Roy [姓氏], [指導教授姓名]
**單位**: 國立臺灣科技大學 [系所]

---

## 摘要 (Abstract)

在 sampling-based 運動規劃中, **碰撞檢查 (CD) 一直是主要 runtime 成本**. 到了多機器人協同的場景, 這個成本更嚴重 — pairwise 的 robot-robot 檢查隨機器人數量呈**二次方成長**. 這個 bottleneck 在**現代 simulation-heavy 機器人工作流**中特別關鍵, 例如 digital twin 驗證、imitation learning 資料生成、互動式機器人 cell 設計 — 在這些場景, 決定進度的是**規劃吞吐量**而不是實機執行速度.

現有 CD 加速走**兩條路**: 一條是**硬體加速每次 CD 呼叫** (SIMD 平行、GPU 平行、或用 safety certificate 剪枝); 另一條是**特定 planner 內部優化** (例如 APEX-MR 利用 TPG 的時間依賴). 但**broad-phase 這條路** — 系統性判斷哪些 pairwise CD 呼叫在結構上就保證不撞、可以完全跳過 — 在多關節機器人協同的 setting **幾乎沒被系統性研究**.

我們發現 TPG-based 多關節機器人 CD 有**三個結構冗餘**:
- **空間冗餘 (Spatial)**: 兩支手臂整段軌跡掃過的空間不相交, 什麼時候都不可能撞
- **時間冗餘 (Temporal)**: 就算 swept-volume 有重疊, 手臂 AABB 在時間軸上只有短窗口重疊
- **幾何冗餘 (Geometric-hierarchical)**: 就算 arm-level AABB 有重疊, 81 對 link 中大部分還是分離的

據此提出 **3 層漸進式過濾器 (3-Tier Cascade Filter)**, 每層對應一個冗餘, 從粗到細. 過濾器**跟底層 planner 無關**, 不需要修改任何 planner 即可整合.

在 **17 個 environment × 3 種手臂類型 (Panda 7-DoF / Motoman GP4 6-DoF / xArm 7) × 3 個 SOTA planner** 的實驗中, FCL 呼叫最多減少 **78%**, APEX-MR ADG 建構加速 **3.86 倍**, VAMP-MR pooled planning 加速 **+29%**. 特別值得注意的是: VAMP-MR **本身已經用 SIMD 加速每次 CD 呼叫**, 疊加我們的 filter 還能再省 29%, 證明 **algorithmic broad-phase 過濾與 hardware 加速是正交的、可以疊加**.

**關鍵詞**: 運動規劃、碰撞檢查、多機器人系統、多關節機器人、broad-phase 過濾、digital twin

---

## 1. Introduction (簡介)

### 1.1 · 為什麼 CD 是規劃 bottleneck

Sampling-based 運動規劃 (SBMP) [LaValle 2006 教科書; Karaman & Frazzoli 2011 IJRR RRT*] 中, **碰撞檢查 (CD) 是實務上的主要 runtime 成本**. 每個抽樣點需要驗證是否 collision-free, 每條連接軌跡需要離散化後逐點檢查, 絕大部分計算時間就花在這個地方. 這個 CD 成本重要到催生了整條「加速 CD」的研究線 (見 §1.3), 例如 Bialkowski et al. 2016 IJRR 用 safety certificate 避免重複的 CD 呼叫, 就是這條線的代表作 — 他們論文動機直接就是「CD is expensive, worth accelerating」.

<!-- 註 · 補充: SBMP 文獻中有一個 nuanced 討論 · nearest-neighbor search (NN 找最近鄰) 也是 SBMP 的核心操作, 其 asymptotic 複雜度隨樣本數成長. Kleinbort et al. 2016 主張在某些 NN-sensitive setting 下 NN 甚至可比 CD 更貴, 建議走「加速 NN data structure」路線. 這個 debate 我們在 §2 Related Work 誠實界定, 並說明**多手臂協同 setting 不落在 NN-sensitive 那類, CD 依然主導** (§4.6 profiling 直接證明). Intro 不放這段 nuance 以保持論述焦點. -->

到了**多機器人協同的場景** [Solovey et al. 2016 IJRR dRRT 是 MRMP 經典方法], 這個 CD 成本**更為嚴重**. 引 Motes, Morales, Amato 2026 (VAMP 多機器人延伸) 原文:

> *"This cost quickly gets dominated by the robot-robot CCs which scale quadratically with the number of robots, while robot-obstacle CCs scale linearly."*

也就是說, 除了 robot-obstacle 檢查 (隨機器人數量線性成長), 還多了 **robot-robot 檢查** (隨機器人數量**二次方成長**). 用具體例子: 2 支手臂需要檢查 1 對, 4 支需要檢查 6 對, 8 支需要檢查 28 對, 16 支需要檢查 120 對. 數量爆炸.

**在我們的實驗中這個現象直接可見** (詳見 §4.6): 在代表性的 APEX-MR cliff 基準上, FCL mesh-level CD 佔據 ADG 建構 wall-clock 時間**接近 100%** (FCL 累計 21.6 秒跨執行緒 ÷ 平行 5x = 4.4 秒 wall-clock, 幾乎等於整個 ADG 建構時間). 這用**我們自己實驗**直接坐實「多手臂協同 setting 下 CD 是絕對 bottleneck」的主張.

結論: 在現代機器人工作流中, **決定進度的是規劃速度, 不是實機執行速度**.

### 1.2 · 為什麼這個 bottleneck 值得在沒硬體的情況下解決

現代機器人開發**越來越依賴 simulation** — 不是因為實機不重要, 而是因為 workflow 的重心已經前移到規劃階段. 具體有**兩個場景** (原本 3 個, IL 場景合併, interactive 場景砍掉 — 找不到適切文獻不硬撐):

**(i) 大規模 simulation 場景生成 (imitation learning 資料生成)**
現代 policy 訓練需要**數十萬到數百萬次 trajectory rollout**, 每個 rollout 都需要驗證軌跡 collision-free. 例如:
- **RoboTwin** [Mu et al. CVPR 2025] — dual-arm digital twin, 用 AI 生成 3D 場景給 IL 訓練
- **RT-1** [Brohan et al. 2022] — Google DeepMind, 用 130k+ demonstrations 訓練 Robotics Transformer
- **MimicGen** [Mandlekar et al. CoRL 2023] — 從人類示範自動生成大量 IL 資料
- **Mobile ALOHA** [Fu et al. 2024] — 雙臂 mobile manipulation IL 系統

這條線的**共通痛點**: **CD 速度是資料吞吐上限**. 你 CD 慢 10x, IL 訓練資料就少 10x, policy 品質就差.

**(ii) 規劃密集的多機器人協同**
在共享工作空間跑幾十支手臂的協同 solver, 每次規劃迭代都要對所有 pair 做 CD. 例如 APEX-MR 這類 planner 在 LEGO 組裝任務上, 光 ADG 建構就佔 wall-clock 的絕大部分. 這時**每次規劃的 CD 成本**直接決定 planner 能不能 scale 到更大場景.

兩個場景的共通點: **硬體不是 bottleneck, 規劃時 CD 才是**. 這也是為什麼「沒實機驗證」對這條研究線不是缺點 — simulation 本身就是 target.

### 1.3 · 現有加速方法有兩條路, 我們補第三塊

<!-- 修剪後版本 · Intro 只 set up gap, 詳細 review 移到 §2 Related Work -->

現有 CD 加速研究大致分成**兩條正交的路**: (a) **硬體加速每次 CD 呼叫** — 例如 VAMP 用 SIMD [Thomason 2024], Motes 2026 延伸到多機器人拿到 1109 倍加速 [Motes 2026], Pan & Manocha 2012 用 GPU 平行 [Pan & Manocha 2012]; (b) **特定 planner 內部優化** — 例如 APEX-MR 利用 TPG 時間依賴 [APEX-MR 2025]. **兩條路都沒觸及一個根本問題**:

> **哪些 pairwise CD 呼叫在結構上就保證不撞、因此可以完全跳過?**

這條**「broad-phase 過濾」的路**跟前兩條**正交**: 硬體加速讓「每次呼叫」變快, broad-phase 減少「呼叫次數」; framework-specific 改 planner 內部, broad-phase 純外掛不動 planner. Broad-phase CD 作為概念存在已久 (BVH, SAP 等), 但**在 TPG-based 多關節機器人協同這個具體 setting**, 沒人系統性做過.

<!-- 註 · 各路線細節 (SIMD/GPU/certificate/APEX-MR/mr-shortcut/BVH/SAP 等 mechanism、多篇 citation) 移到 §2 Related Work 展開. Intro 只留 set up gap 的 minimum. -->

<!-- 原本 §1.3 (詳細列 SIMD/GPU/certificate/APEX-MR mechanism) + §1.4 (broad-phase gap) 合併成上面這段, 從 ~15 行縮到 ~5 行 -->
<!-- 詳細 review 移到 §2 Related Work: §2.2 硬體加速細部, §2.3 framework-specific 細部, §2.4 broad-phase CD 傳統方法 -->
<!-- 原編號 §1.5 → §1.4, §1.6 → §1.5, §1.7 → §1.6, §1.8 → §1.7 -->

### 1.4 · 核心洞察 · 三個結構冗餘

我們發現 TPG-based 多關節機器人 CD 存在**三個內在的結構性冗餘**:

**冗餘 1 · 空間冗餘 (Spatial Redundancy)**
> 兩支手臂**整段軌跡掃過的空間 (swept-volume)** 若不相交, 則**任何時刻都不可能撞**. 這種手臂 pair 的 CD 呼叫先驗地 100% 浪費.
>
> 靠一次靜態 AABB 檢查 (< 1 μs) 就能判斷, 之後全程 skip.

**冗餘 2 · 時間冗餘 (Temporal Redundancy)**
> 就算 swept-volume 有重疊, **手臂 AABB 在時間軸上的重疊只發生在短窗口**. 實測不到 20% 執行時間才有重疊. 窗口以外的 CD 呼叫也是浪費.
>
> 靠 time-varying AABB 追蹤重疊事件, 只在窗口內呼叫 FCL.

**冗餘 3 · 幾何冗餘 (Geometric-hierarchical Redundancy)**
> 就算 arm-level AABB 有重疊, **拆到 link 級, 81 對 link 中大部分還是分離的**. 通常只有 end-effector 附近幾對 link 真的靠近.
>
> 靠 per-link AABB 追蹤事件, 精準過濾出真正需要 FCL 的 link pair.

**關鍵點**: 這三個冗餘**不是某個 framework 的 bug**, 是**問題本身的性質**. APEX-MR 有、mr-shortcut 有、VAMP-MR 也有. 這正是為什麼我們的方法是 framework-agnostic — 我們 exploit 的是問題結構, 不是 planner 的 quirk.

### 1.5 · 界定範圍 · 多關節機器人

本論文的方法適用範圍是 **multi-articulated-robot 系統**, 也就是**每個 agent 都具有 kinematic chain 的多機器人系統**. 具體包含:
- 固定基座手臂 (fixed-base manipulators, 例如 Panda / xArm)
- Mobile manipulator (移動平台 + 手臂, 例如 Fetch / TIAGo / Stretch)
- 人形機器人 (humanoids)
- 蛇形機器人 (snake robots)
- 多指手 (multi-finger hands)

**不在 scope 內**: 單一 rigid body 機器人 (AGV、drone、四足移動平台). 這些機器人沒有 kinematic chain 可以分解, T3 (幾何冗餘) 對它們不適用. T1/T2 是可以 generalize 但 T3 沒意義.

實驗方面, 我們選擇**多手臂**作為 primary demonstration, 因為多手臂是 multi-articulated-robot 中最 challenging 的 case (高 DoF, link pair 多, coordination 複雜).

### 1.6 · 貢獻 (Contributions)

**貢獻 1 · 首次系統性刻畫並量化 3 個結構冗餘**
在 TPG-based 多關節機器人 CD 的 setting 下, 我們是**首次系統性地**拆出這三個冗餘, 給出定義, 並在 3 個 SOTA planner (APEX-MR / mr-shortcut / VAMP-MR) 上實測量化. 之前沒人這樣拆過.

**貢獻 2 · 3 層漸進式過濾器 (3-Tier Cascade Filter)**
每層對應一個冗餘, 從粗到細:
- **Tier 1**: Static Swept-Volume AABB (對應空間冗餘)
- **Tier 2**: Arm-level Time-varying AABB with event tracking (對應時間冗餘). 概念上借鑑 Kim 1998 的 kinetic data structures, 但**從球體改編為抽樣 AABB, 適合高 DoF 多關節手臂**.
- **Tier 3**: Per-link Time-varying AABB (對應幾何冗餘)

過濾器**不需要修改任何 planner** 即可整合 (framework-agnostic), overhead 相對於它省下的 FCL 呼叫是可忽略的.

**貢獻 3 · 廣泛實驗驗證方法有效且通用**
- **廣度**: 17 個 environment (11 個 APEX-MR LEGO 組裝任務 + 6 個 mr-shortcut 多手臂 setup)
- **多樣性**: 3 種手臂類型 (Panda 7-DoF、Motoman GP4 6-DoF、xArm 7)
- **框架通用**: 3 個 SOTA planner 都能整合
- **結果**:
  - FCL 呼叫減少最多 78%
  - APEX-MR ADG 建構加速 **3.86 倍**
  - VAMP-MR pooled planning 加速 **+29%** (儘管 VAMP-MR 已經用 SIMD 加速)
- **關鍵洞察**: VAMP-MR 那個 +29% 特別重要 — 它證明我們的 **algorithmic filter 與 hardware SIMD 正交, 可以疊加**. 不是替代硬體加速, 是補上硬體加速沒動到的呼叫次數這塊.

### 1.7 · 論文組織

本論文其餘部分安排如下:
- **§2 Related Work** 回顧多機器人協同運動規劃、碰撞檢查加速、kinetic data structures、硬體加速 CD、simulation-heavy 工作流.
- **§3 Method** 呈現 3-Tier Cascade Filter 及其與 TPG-based planner 的整合方式.
- **§4 Experiments** 描述實驗設計與結果.
- **§5 Discussion** 討論方法在 non-arm articulated 系統的 generalization、限制、後續方向.
- **§6 Conclusion** 結論.

---

## 2. Related Work (相關工作)  <!-- 骨架 -->

### 2.1 · 多機器人協同運動規劃
討論 TPG (Ma & Koenig), ADG, APEX-MR, mr-shortcut, VAMP-MR 等 coordinated planning framework. 定位: 這些論文建立協同規劃框架, 但沒處理 broad-phase 過濾這塊.

### 2.2 · Broad-phase 碰撞檢查
BVH, sweep-and-prune (SAP), spatial hashing 等經典方法. GJK/EPA 是 narrow-phase. 定位: broad-phase 在靜態場景 / 單一 agent 廣泛研究, 但**在多關節機器人協同規劃這個 setting 沒有系統性方法**.

### 2.3 · Kinetic Data Structures
Kim, Guibas, Shin 1998 的球體 KDS 是開創論文. 後續 KDS 研究延伸到多種幾何體. 定位: 我們的 T2/T3 借鑑 event-driven 追蹤概念, 但用 **抽樣 AABB 取代解析式球體**, 適合高 DoF 多關節結構.

### 2.4 · 硬體加速碰撞檢查
VAMP (SIMD, ICRA 2024), Motes et al. 多機器人 vector primitives (2026), Pan & Manocha GPU CD (2012), RTX ray-tracing CD 等. 定位: 硬體加速跟我們方法**正交**, 我們 Route C 實驗證明可以疊加.

### 2.5 · Simulation-heavy 機器人工作流
Digital twin (RoboTwin 及後續), sim-to-real, imitation learning 大規模資料生成. 定位: 建立「為什麼快速規劃時 CD 有價值」的動機.

---

## 3. Method (方法)  <!-- 骨架 -->

### 3.1 · 問題設定
- TPG-based 協同規劃的形式化
- ADG 建構過程
- Per-pair FCL 檢查的 budget 定義

### 3.2 · 三個結構冗餘的形式化定義
- 空間冗餘的數學定義
- 時間冗餘的數學定義
- 幾何/階層冗餘的數學定義

### 3.3 · Tier 1 · 靜態 Swept-Volume AABB
- 路徑點抽樣算法
- Capsule margin (0.08 公尺) 的選擇理由
- AABB union 計算
- Static prefilter 邏輯

### 3.4 · Tier 2 · 手臂級 Time-varying AABB
- Kinetic AABB 事件序列
- Sweep 演算法
- Per-pair 事件佇列

### 3.5 · Tier 3 · Per-link Time-varying AABB
- 81 對 link 的分解
- 事件 fan-out
- 與 T2 的級聯關係

### 3.6 · 與現有 planner 的整合
- Framework-agnostic hook 設計
- 不需修改 planner 的證明
- Overhead 分析

---

## 4. Experiments (實驗)  <!-- 骨架 -->

### 4.1 · 實驗設計
- 3 個 framework: APEX-MR, mr-shortcut, VAMP-MR
- 3 種手臂類型: Panda 7-DoF, Motoman GP4 6-DoF, xArm 7
- 17 個 environment 詳細列表
- Baseline = 原始 framework 無 filter

### 4.2 · 量化冗餘 1 · 空間 (T1)
表格 · T1 prune rate 每個 environment 每個 framework:
- mr-shortcut 6 個 env (panda_two 3.3%, ..., panda_four_bins 44.4%)
- APEX-MR LEGO 11 個 task (平均 31%)

### 4.3 · 量化冗餘 2 · 時間 (T2)
- **Activity 級 T2 (APEX-MR LEGO)**: 上界 18, 實測 1.8, 少 10 倍
- **Arm-pair 級 T2 (mr-shortcut)**: 上界 120, 實測 7.7-23.8, 少 5-15 倍

### 4.4 · 量化冗餘 3 · 幾何 (T3)
- **Activity 級 T3 (APEX-MR LEGO)**: 上界 2500, 實測 8, 少 300 倍
- **Arm-pair 級 T3 (mr-shortcut)**: 上界 9700, 實測 1.5-8, 少 1200-6300 倍

### 4.5 · 端到端 wall-clock 加速
- APEX-MR cliff: ADG 建構 3.86 倍加速
- VAMP-MR: pooled planning +29% 加速
- 所有 environment 完整表格

### 4.6 · FCL 成本 breakdown
- FCL 佔 wall-clock 比例 (cliff 幾乎 100%)
- Per-call cost 驗證 (~98 μs)
- 單線程投影計算

---

## 5. Discussion (討論)  <!-- 骨架 -->

### 5.1 · 對 non-arm articulated 系統的 generalization
- Mobile manipulator (Fetch, TIAGo, Stretch): 有 kinematic chain, T1/T2/T3 全適用
- 人形機器人: 多 chain 結構, T3 可能需要調整分解方式
- 蛇形機器人: 高度連續, 適用性待驗證
- 註記: 單一 rigid body 系統 (AGV, drone) 只能用 T1/T2

### 5.2 · 限制 (Limitations)
1. **抽樣式上界**: 使用路徑點抽樣 + capsule margin, 沒推導解析式 bound (例如用 Jacobian 上界). 正確性靠 margin 撐, 不是嚴格證明.
2. **規劃時靜態**: T1 在規劃時算好, T2/T3 每個 activity 才建, 但都不支援執行途中場景變化時即時更新.
3. **只測 pick-and-place 類任務**: LEGO 和 mr-shortcut 都是抓放, 沒測組裝、接觸密集 (contact-rich) 這類手臂高度耦合的任務.

### 5.3 · Future Work (後續方向)
1. **補上解析式上界**: 用 Jacobian 推每個 link 的球體掃描上界, 取代抽樣加膨脹, 給嚴格的正確性證明.
2. **動態化過濾器**: 場景變化時只重算被影響的 AABB, 不重跑整個規劃. 對齊 Kim 1998 KDS 的動態更新精神.
3. **廣泛任務類型**: 組裝、bin-picking、hand-off、contact-rich manipulation 任務驗證.
4. **上實機部署**: xArm 7 雙臂實機驗證 wall-clock 加速.

---

## 6. Conclusion (結論)  <!-- 骨架 -->

一段總結:
- 我們指出 TPG-based 多關節機器人 CD 有三個結構冗餘
- 提出 3-Tier Cascade Filter, framework-agnostic
- 在 17 環境 × 3 手臂類型 × 3 SOTA framework 驗證, FCL 呼叫減 78%, 加速 3.86 倍
- 與硬體加速正交可疊加, VAMP-MR +29%
- 論文的貢獻: **不是「加過濾器減比較」, 是「結構洞察 + 系統設計 + 廣泛實測」**

---

# 使用說明

**這份是你自由編輯的中文 draft**. 建議工作流:

1. **從上到下讀一遍**, 標記:
   - 「這句我不同意」→ 改
   - 「這句太浮誇」→ 改
   - 「這句晶晶體太多」→ 改
   - 「這段順序不對」→ 調

2. **等內容穩定**, 我再:
   - 翻譯回英文, 更新 main.tex
   - 補上正確引用 (Kleinbort, Motes, RoboTwin 等)
   - 補 (ii) IL 和 (iii) interactive design 的 backing (或砍掉)
   - 補 3 個 baseline 的正確 bibkey

3. **重要**: 這份是**內容 draft**, 引用先擺著. 你先確定「要講什麼」, 「怎麼引」是最後 5% 的工作.

---

**已標記需要補的地方**:
- §1.2 (ii) IL 資料生成 — 需要 RT-1/ALOHA/OpenVLA 類文獻
- §1.2 (iii) 互動式 cell 設計 — 需要文獻或砍掉
- §2 Related Work — 全部只有骨架, 需要展開段落
- §3 Method — 全部只有骨架
- §4 Experiments — 骨架 + 需要正式排版表格
- §5 Discussion — 骨架
- §6 Conclusion — 骨架
- Baseline 論文的正確 metadata (APEX-MR / mr-shortcut / VAMP-MR)
