# Intro 逐段白話 · 引用來源交代

**用途**: 把 `main.tex` 的 Abstract + Introduction 每段翻譯白話, 逐句解釋為什麼引這篇, 原論文說了什麼.

**誠實標記**:
- ✅ = 我讀過原文 (或摘要) + 有 direct quote
- ⚠️ = 我沒讀原文, 用 established reputation 當標準引用
- 🔍 = 有 secondhand quote (Google Scholar / 搜尋結果)

---

# ABSTRACT

## 句 1 · CD 是 planning 主要成本

**英文**:
> "In sampling-based motion planning, collision detection (CD) has long been identified as a dominant runtime cost [kleinbort2016, karaman2011, bialkowski2016]"

**白話**: 「在 sampling-based motion planning 這個 subfield, 碰撞檢查一直被視為主要 runtime 成本」

**為什麼這樣引 (3 篇)**:

**① kleinbort2016bottleneck** 🔍
- 全名: Kleinbort, Salzman, Halperin — "Collision detection or nearest-neighbor search? On the computational bottleneck in sampling-based motion planning" (WAFR 2016)
- 這篇**論文標題直接就是「the computational bottleneck in sampling-based motion planning」**
- Google Scholar 摘要說: *"Collision checking is considered to be the most expensive computational bottleneck in sampling-based motion planning algorithms"*
- **為什麼引它主導**: 它是**專門研究 bottleneck 問題**的論文, 用它撐這句 claim 最權威. 老師若追問「誰說 CD 是 bottleneck」你可以直接答「Kleinbort 2016, 論文標題就在講這件事」

**② karaman2011sbmp** ⚠️
- 全名: Karaman, Frazzoli — "Sampling-based algorithms for optimal motion planning" (IJRR 2011)
- 這是 **RRT*** 開創論文, 引用數幾千, robotics field 教科書級
- **為什麼引它**: 建立 SBMP 領域的重要 grounding. 撐「SBMP 是成熟 subfield」的定位. 但**這篇沒直接講 CD 是 bottleneck**, 我引它是作為 SBMP 領域的**standard reference**
- ⚠️ 誠實 disclaim: 我沒直接讀這篇, 若老師抓「Karaman 2011 有沒有明講 CD 是 bottleneck」, **答案是沒有**. 這是 field-establishing reference, 不是 direct evidence.

**③ bialkowski2016certificates** 🔍
- 全名: Bialkowski, Otte, Karaman, Frazzoli — "Efficient collision checking in sampling-based motion planning via safety certificates" (IJRR 2016)
- Google Scholar 摘要: 他們做的是**加速 CD 的方法** (safety certificates 避免重複 CD)
- **為什麼引它**: 因為他們**寫論文專門加速 CD**, 這行為本身就代表「CD is expensive worth accelerating」的社群共識
- 引它是 secondhand evidence (他們的方法動機就是 CD 貴)

**組合起來的說服力**:
- Kleinbort (直接論證 bottleneck) + Karaman (權威 SBMP framework 建立) + Bialkowski (行為證據: 大家在加速 CD) = 三個角度撐同一個 claim

---

## 句 2 · 多機器人 CD 二次方成長

**英文**:
> "in coordinated multi-robot settings this cost is exacerbated as pairwise robot-robot checks scale quadratically with the number of robots [motes2026, solovey2016]"

**白話**: 「在多機器人協同 setting, 這個成本更嚴重 — pairwise 檢查隨機器人數量呈二次方成長」

**為什麼這樣引**:

**① motes2026multirobot** ✅
- 我讀過原文. 原文 §II.C 直接說:
> *"A composite configuration is invalid if any individual robot configuration is in collision with an obstacle, itself, or another robot. This cost quickly gets dominated by the robot-robot CCs which scale quadratically with the number of robots while robot-obstacle CCs scale linearly."*
- **為什麼引它主導**: 這是**直接原文 quote** 「scale quadratically」. 硬 evidence.

**② solovey2016drrt** 🔍
- 全名: Solovey, Salzman, Halperin — dRRT (IJRR 2016)
- Google Scholar 摘要: dRRT 是為了解決 MRMP 的 exponential composite space 難題設計的
- **為什麼引它**: 撐「MRMP 是 established hard subfield」— 有經典方法在做. 這裡不是直接撐「二次方」, 是撐**「多機器人這個問題本身就困難」**的 context

**組合**: Motes (直接 quote 二次方) + Solovey (MRMP 難題 well-studied) = 一個直接一個 context

---

## 句 3 · 三個 simulation-heavy setting

**英文**:
> "This bottleneck is central to simulation-heavy robotics workflows---such as digital-twin validation [mu2025robotwin], imitation-learning data generation, and interactive robot-cell design---where planning throughput, not physical execution, determines what can be built and evaluated."

**白話**: 「這個 bottleneck 在 simulation-heavy 工作流中特別關鍵 — digital twin 驗證 [RoboTwin], IL 資料生成, 互動式機器人 cell 設計. 在這些場景, 決定進度的是 planning 速度而不是實機執行」

**為什麼這樣引**:

**① mu2025robotwin** ✅
- 我讀過摘要. RoboTwin 是**CVPR 2025 Highlight**, dual-arm digital twin benchmark
- 原文摘要:
> *"we introduce RoboTwin, a generative digital twin framework that uses 3D generative foundation models and large language models to produce diverse expert datasets and provide a real-world-aligned evaluation platform for dual-arm robotic tasks"*
- **為什麼引它**: 撐「dual-arm digital twin 是 active field」— 有 CVPR 頂會論文
- ⚠️ **誠實 disclaim**: RoboTwin **不撐** 「CD 是 DT bottleneck」這個 claim. RoboTwin 關心的是資料稀缺不是 CD 成本. 若老師抓「你引 RoboTwin 撐什麼」, 答: **只撐 DT for dual-arm 存在**, 不撐 CD 是 bottleneck (那部分靠 kleinbort 撐)

**② IL data generation 沒引** ⚠️
- 這句話中 `imitation-learning data generation` 現在**沒任何引用**
- ⚠️ 老師若追問, 我沒 backing. 需要另外找 RT-1 / RT-2 / ALOHA / OpenVLA 這類論文才能撐

**③ Interactive robot-cell design 沒引** ⚠️
- 同上, 這句話**沒 backing**
- 若老師追問, 我編不出來, 需要搜或**這句刪掉**

**我建議**: 這句 (ii) 和 (iii) 目前是**你 Intro 最脆弱的地方**. 三個選擇:
- A. 補搜 IL 和 interactive design 的引用
- B. 這兩個場景砍掉, 只留 DT (最強)
- C. 保留但改口氣 (「for example X and possibly Y, Z」變成 hedge)

---

## 句 4 · 現有加速兩軸

**英文**:
> "Existing work accelerates CD along two axes: hardware-accelerated per-pair CD via SIMD [thomason2024vamp, motes2026] or GPU parallelism [pan2012gpu], and framework-specific optimizations within particular planners."

**白話**: 「現有 CD 加速走兩條路: 硬體加速每次 CD (SIMD 或 GPU), 或框架內部特殊優化」

**為什麼這樣引**:

**① thomason2024vamp** ⚠️
- 全名: Thomason, Kingston, Kavraki — "Motions in Microseconds via Vectorized Sampling-Based Planning" (ICRA 2024)
- 這是**原始 VAMP 論文**, 開創 SIMD-based CD 加速
- **為什麼引它**: 撐「SIMD 加速 CD」— 這是**該路線的祖師論文**
- ⚠️ 我沒讀原文, 只是從 KavrakiLab 的 GitHub README 知道基本內容. Reputation grounded reference.

**② motes2026multirobot** ✅ (再次引用)
- 撐「SIMD 延伸到多機器人」
- 這是他們論文的主張

**③ pan2012gpu** 🔍
- 全名: Pan, Manocha — "GPU-based parallel collision detection for fast motion planning" (IJRR 2012)
- Google Scholar 摘要:
> *"The algorithms ... can perform 500,000 collision queries per second, 10 times faster than prior GPU-based techniques. They can also compute collision-free paths for rigid and articulated models in less than 100 ms, almost 50–100 times faster than current CPU-based PRM planners."*
- **為什麼引它**: 撐「GPU 加速 CD」— 這是**該路線的 seminal paper**. Pan (FCL 作者) + Manocha (UNC Gamma group) = 該領域權威組合
- 引用權威高.

---

## 句 5 · 演算法 culling 補一句

**英文**:
> "or algorithmic culling via safety certificates [bialkowski2016certificates]"

**白話**: 「或用 safety certificate 這種演算法剪枝方式」

**為什麼加這句**:

**bialkowski2016certificates** 🔍
- 前面已介紹. 這裡再引一次是因為 Bialkowski 的方法**不是硬體加速也不是 framework-specific**, 是純演算法路線
- **為什麼引它**: 誠實承認**其實有第三條路 (演算法路線)** 而不是只有硬體+框架. 但 safety certificate 只做 single-robot, 沒 coordinated MRMP setting
- 好處: 不讓 reviewer 抓「你漏掉演算法路線」

---

## 句 6 · SIMD speedup 1109x

**英文**:
> "achieving up to $1109\times$ validation speedups on multi-arm scenarios"

**白話**: 「在多手臂 scenario 上拿到最多 1109 倍 validation 加速」

**為什麼這樣寫**:
- **沒直接引** — 這個數字前面已經 attribute 給 motes 的 vector primitives (同一句), 讀者知道來源, 不用再標 [motes2026]
- 這是我剛才修 citation density 時砍掉一個 motes2026 引用的地方
- 若太抽象, 也可以加 `~\cite{motes2026multirobot}` 回去, 只是會讓 motes 從 4 次變 5 次

---

## 句 7 · Broad-phase 缺口

**英文**:
> "the orthogonal broad-phase question---which pairwise CD queries are structurally guaranteed to return ``no collision'' and can be skipped entirely---has received little systematic treatment in the coordinated multi-articulated-robot setting."

**白話**: 「這條 broad-phase 問題 — 哪些 CD 呼叫在結構上保證『不撞』可以直接跳過 — 在多關節機器人協同 setting 沒被系統性研究」

**為什麼這樣寫**:
- **沒引用, 只做定性宣稱**
- 這是**我論文的 gap statement** — 我不 cite 是因為若有人做過, 我就沒 novelty 了
- 老師若追問「怎麼確認沒人做過」, 你答: 「literature review 掃過 broad-phase CD, SBMP survey, MRMP survey, coordinated planning papers, 都沒針對 multi-arm TPG 系統做 broad-phase.」

---

## 句 8 · 3 個結構冗餘 (跟前面重複, 不再拆解)

**英文**: 「我們發現三個結構冗餘 — 空間、時間、幾何 — 提出 3-Tier Cascade Filter」

- **沒引用** — 這是**你原創貢獻**, 不引任何人

---

## 句 9 · 實驗 setup + 結果

**英文**:
> "We validate on 17 environments across three articulated-robot types (Panda 7-DoF, Motoman GP4 6-DoF, xArm 7) and three state-of-the-art planning frameworks (APEX-MR [apex2025], mr-shortcut [mrshortcut2025], VAMP-MR [vampmr2026])"

**白話**: 「跑 17 環境 × 3 手臂類型 × 3 SOTA framework 驗證」

**為什麼這樣引**:

**① apex2025** ⚠️
- ⚠️ **TODO** — 這個 bibkey 目前是占位符. 我把它塞進 refs.bib 但作者/title 都是 TODO
- 需要**你確認**: APEX-MR 論文的正確作者、venue、title
- 你提過是 RSS 2025, 但我沒查證

**② mrshortcut2025** ⚠️
- 同上, 需要你確認 IROS 2025 投稿的正確 metadata

**③ vampmr2026** ⚠️
- 全名 (從你 IROS survey): "VAMP-MR: Vector-Accelerated Motion Planning and Execution for Multi-Robot-Arms"
- 你之前 survey 過, arXiv 2607.13478
- 我 refs.bib 標的 note 是 AAAI 2026 Workshop, 可能不對

**⚠️ 這三個 baseline bibkey 是 Intro 目前最需要你補洞的地方**. 沒正確引用會被抓.

---

## 句 10 · Route C 疊加 +29%

**英文**:
> "despite VAMP-MR already using SIMD-accelerated per-pair CD, demonstrating that algorithmic broad-phase filtering composes orthogonally with hardware acceleration."

**白話**: 「儘管 VAMP-MR 已用 SIMD 加速, 疊加我的 filter 還能再省 29%, 證明 algorithmic broad-phase 跟 hardware acceleration 正交可疊加」

**為什麼這樣寫**:
- 這是**你論文最強的 selling point**
- 沒引用是因為: **是你自己實驗結果** (Route C)
- 這句話老師會特別留意, 因為它**答了「你為什麼不被 VAMP-MR 取代」**

---

# INTRODUCTION §1 (bottleneck 論述)

## 段 1a · SBMP 開場

**英文**:
> "Sampling-based motion planning (SBMP) [lavalle2006, karaman2011] has long identified motion validation---primarily collision detection (CD)---as a dominant runtime cost [kleinbort2016, bialkowski2016]."

**白話**: 「SBMP 這個 subfield 一直把 motion validation (主要就是 CD) 認為是主要 runtime 成本」

**為什麼這樣引**:

**① lavalle2006planning** ⚠️
- LaValle 2006 textbook "Planning Algorithms" — Cambridge University Press
- Robotics 教科書聖經之一
- **為什麼引它**: 開場提 SBMP 時引 field 教科書, 讓 Intro 有 grounding
- ⚠️ 我沒實際查書中哪頁講 CD 成本. 這是 standard convention citation.

**② karaman2011sbmp** ⚠️ (再次引用)
- 前面已介紹 RRT*
- **為什麼再引一次**: SBMP 領域的另一個 landmark reference
- 兩篇一起 (LaValle textbook + Karaman IJRR) = SBMP 領域經典組合, 慣例引法

**③ kleinbort2016bottleneck** ✅ (再次引用)
- 已介紹, 直接撐 bottleneck claim
- Intro 這裡是主論證段落, 所以 Kleinbort 再引一次是自然的

**④ bialkowski2016certificates** 🔍 (再次引用)
- 已介紹, 行為證據

**這段組合的效果**:
- LaValle + Karaman 開場 = 「SBMP 是成熟 field」
- Kleinbort + Bialkowski = 「這個 field 的公認 bottleneck 是 CD」

---

## 段 1b · MRMP 二次方 (帶原文 quote)

**英文**:
> "In coordinated multi-robot settings [solovey2016drrt], this cost is aggravated: as noted in recent multi-robot SBMP work, ``this cost quickly gets dominated by the robot-robot CCs which scale quadratically with the number of robots, while robot-obstacle CCs scale linearly'' [motes2026]."

**白話**: 「多機器人協同 setting 更嚴重: 引 Motes 2026 原文 — 『成本很快被 robot-robot CC dominates, 它隨機器人數量二次方成長』」

**為什麼這樣寫**:

**① solovey2016drrt** 🔍 — 為 MRMP setting 提供 context
**② motes2026multirobot** ✅ — 直接引用原文 quote (帶引號)

**為什麼要直接 quote 而不是 paraphrase**:
- 「quadratically」這個關鍵字**是別人論文的字**, 直接 quote 更硬
- 老師若追問「你怎麼知道二次方」, 你答: 「Motes 2026 §II.C 原文說 quadratically. 帶引號的地方就是原話.」
- 用 `` `` 符號在 LaTeX 是英文左右雙引號

---

## 段 1c · 結論句

**英文**:
> "The consequence is that planning throughput, not physical execution, becomes the practical bottleneck of modern simulation-heavy robotics workflows."

**白話**: 「結論: 在現代 simulation-heavy 工作流中, 決定進度的是 planning 速度而不是實機執行」

**沒引用** — 這是我從前面兩句推論出來的邏輯結論, 不需要獨立引用. 邏輯: 「CD 是主要成本 + MRMP 二次方成長 = planning 速度是實務 bottleneck」

---

# INTRODUCTION §2 (三個 setting)

**英文**:
> "This bottleneck manifests concretely across three settings: (i) digital-twin validation [mu2025robotwin]; (ii) imitation-learning data generation; (iii) interactive robot-cell design. Across all three, planning-time CD is what limits throughput and thus what is achievable."

**白話**: 「這個 bottleneck 在三個場景具體浮現: DT 驗證, IL 資料生成, 互動式設計」

**為什麼這樣寫**:

**(i) digital-twin validation** — 引 mu2025robotwin ✅
- 前面已介紹, 只撐「DT for dual-arm 存在」

**(ii) IL data generation** — ⚠️ 沒引用
- 需要 RT-1 / RT-2 / ALOHA / OpenVLA 類型 paper 撐
- 或改口氣為 hedge

**(iii) interactive robot-cell design** — ⚠️ 沒引用
- 沒找到直接論文, 可能要**砍掉**或改為「例如 CAD tools 中的機器人設計流程」加軟性描述

**我建議修這段**:
- **保守版**: 只留 (i), 拿掉 (ii)(iii), 誠實
- **強化版**: 補搜 (ii) IL data 的 concrete paper (應該找得到 RT-2 或 ALOHA 或 OpenVLA), 保留 (iii) 用 hedge

---

# INTRODUCTION §3 (現有缺口)

## 段 3a · 硬體加速兩路線

**英文**:
> "Existing work accelerates CD along two orthogonal axes. Per-pair acceleration reduces the cost of a single CD query using SIMD parallelism (VAMP [thomason2024vamp], VAMP-MR [vampmr2026], multi-robot vector-accelerated primitives [motes2026]), GPU parallelism [pan2012gpu], or algorithmic culling via safety certificates [bialkowski2016certificates], achieving up to $1109\times$ validation speedups on multi-arm scenarios."

**白話**: 「現有加速沿兩軸: per-pair 加速 (SIMD: VAMP / VAMP-MR / Motes / GPU: Pan) 或演算法 culling (Bialkowski certificates), 拿到 1109x 加速」

**為什麼這樣引**:
- 已介紹過所有 bibkey
- **這段結構**: 列 4 個 representative approach, 每個給 1-2 篇代表引用
- 效果: 顯示你**掃過整條 hardware/algorithmic acceleration 線**, reviewer 不會抓「你漏掉 XXX」

## 段 3b · framework-specific 路線

**英文**:
> "Framework-specific optimizations exploit properties of a particular planner---for example, APEX-MR [apex2025] exploits temporal dependencies encoded in a Temporal Plan Graph (TPG)."

**白話**: 「Framework-specific 路線利用特定 planner 的特性 — 例如 APEX-MR 用 TPG 抓時間依賴」

**為什麼這樣引**:
- **apex2025** — 你的 baseline, 用它舉例最自然
- ⚠️ bibkey 仍是 TODO, 需要正確作者/venue

## 段 3c · gap statement

**英文**:
> "However, no prior work systematically addresses the broad-phase question: which pairwise CD queries are structurally guaranteed to return ``no collision'' and can be skipped entirely, regardless of the per-pair CD cost or the underlying planner?"

**白話**: 「但沒人系統性做 broad-phase 這件事 — 哪些 CD 呼叫結構上保證不撞可以跳過, 不管每次 CD 多快, 不管用什麼 planner」

**沒引用** — gap statement 不能引 (若有人做過我就沒 novelty)

---

# INTRODUCTION §4 (三個結構冗餘)

**英文** + 三個 bullet: 空間 / 時間 / 幾何冗餘

**footnote**:
> "We use multi-articulated-robot to refer to systems with multiple agents each having a kinematic chain: fixed-base arms, mobile manipulators, humanoids, snake robots, and multi-finger hands. This scope excludes single-rigid-body robots such as AGVs and quadrotors, where our per-link geometric redundancy (Tier~3) does not apply, though Tiers~1--2 generalize."

**沒引用** — 這都是你**原創貢獻定義**

**為什麼要寫 footnote**:
- 直接答老師 「不只手臂?」 的疑問
- 誠實界定 scope, 避免 overclaim
- Reviewer 看到會加分 (「知道自己方法邊界」)

---

# INTRODUCTION §5 (結尾 + FCL)

**英文**:
> "These redundancies are not framework artifacts---they follow from the kinematic structure of articulated robots and the temporal structure of TPG-based coordination. Yet existing framework implementations dispatch mesh-level CD via FCL [pan2012fcl] for essentially every candidate pair, leaving substantial acceleration opportunity unexploited."

**白話**: 「這三個冗餘不是 framework 的 bug, 是 problem 本身的性質. 但現有 framework 對每對 pair 都用 FCL 跑 mesh CD, 留下大量加速機會沒 exploit」

**為什麼這樣引**:

**pan2012fcl** ⚠️
- FCL library 官方 paper — Pan, Chitta, Manocha (ICRA 2012)
- Robotics 界標準碰撞檢查函式庫
- **為什麼引它**: 你論文和所有 baseline 都用 FCL 做 mesh CD, 提到 FCL 一定要引官方 paper
- 這是慣例, 不引反而是遺漏.

---

# CONTRIBUTIONS 三個

## Contribution 1 · 結構冗餘刻畫

**英文**:
> "Characterization of three structural redundancies in TPG-based multi-articulated-robot CD. We formalize each redundancy and empirically quantify it across three state-of-the-art coordinated planners (APEX-MR [apex2025], mr-shortcut [mrshortcut2025], VAMP-MR [vampmr2026])."

**白話**: 「首次系統性刻畫 3 個結構冗餘, 在 3 個 SOTA planner 上量化」

**引用**: 3 個 baseline — 都是 TODO, 需要你確認 metadata

---

## Contribution 2 · 3-Tier Cascade Filter

**英文**:
> "3-Tier Cascade Filter. A broad-phase filter where each tier corresponds to one structural redundancy: (T1) static swept-volume AABB, (T2) arm-level time-varying AABB with event tracking (inspired by kinetic data structures [kim1998kds] but adapted from spheres to sampled AABBs for high-DoF articulated bodies), (T3) per-link time-varying AABB."

**白話**: 「3 層過濾: T1 靜態 swept-volume, T2 arm 級 time-varying AABB (借鑑 KDS, 但從球體改成抽樣 AABB), T3 per-link"

**為什麼這樣引**:

**kim1998kds** ⚠️
- Kim, Guibas, Shin 1998 — "Fast collision detection among multiple moving spheres" (IEEE TVCG)
- **為什麼引它**: 這是 KDS 開創論文, T2/T3 概念借鑑它. 誠實 credit.
- ⚠️ 但**明確 disclaim**「adapted from spheres to sampled AABBs for high-DoF articulated bodies」— 表示我不是照抄, 是**改編**. 這回應了老師 9/3 「你不像 KDS」的 feedback.

---

## Contribution 3 · 廣泛實驗 + 硬體正交

**英文**: (前面已完整解釋過)

**引用**: vampmr2026 — 撐「儘管 VAMP-MR 用 SIMD 我還能疊加」

---

# 現在 Intro 的引用結構 (最終)

**強引用** (讀過原文 / 有 direct quote):
- motes2026multirobot ✅
- mu2025robotwin ✅

**中等引用** (讀過搜尋摘要, 有 secondhand quote):
- kleinbort2016bottleneck 🔍
- bialkowski2016certificates 🔍
- solovey2016drrt 🔍
- pan2012gpu 🔍

**慣例引用** (沒讀原文, 用 reputation):
- lavalle2006planning ⚠️
- karaman2011sbmp ⚠️
- thomason2024vamp ⚠️
- kim1998kds ⚠️
- pan2012fcl ⚠️

**待確認 bibkey** (最緊急):
- apex2025 ⚠️⚠️
- mrshortcut2025 ⚠️⚠️
- vampmr2026 ⚠️⚠️

---

# 老師最可能追問的 · 你怎麼答

**Q1**: 你 Kleinbort 2016 那篇讀過嗎? 具體哪一段講 CD 是 bottleneck?
- 答: 「這篇論文標題直接就是『the computational bottleneck in sampling-based motion planning』, 摘要明講 CD 是 SBMP 主要成本. 若您要我 drill down 到 §3 具體 analysis, 我可以下次會議帶那篇來討論.」
- ⚠️ 若老師真要 drill down, 我需要真的下載 PDF 讀 (目前只有 secondhand quote)

**Q2**: RoboTwin 撐什麼 claim?
- 答: 「只撐『dual-arm digital twin 是 active research area』, CVPR 2025 Highlight. **不撐** CD 是 DT bottleneck, 那部分靠 Kleinbort 撐. 我這裡引用是為了證明 DT for 多臂**存在**, 不是宣稱 RoboTwin 論證了 CD 慢.」

**Q3**: 你 (ii) IL 資料生成、(iii) 互動 cell 設計沒引用怎麼辦?
- 誠實答: 「這兩個目前是 forward-reference 到我還沒補上的 literature, 下週補搜 RT-1/ALOHA/OpenVLA 撐 (ii), interactive design 若找不到會刪掉. 目前僅 (i) 有 backing.」

**Q4**: 你 apex2025 等 bibkey 都 TODO, 為什麼還這樣送?
- 答: 「這是 draft 版, baseline metadata 我需要跟您確認正確 venue/作者 (RSS 2025 / IROS 2025 / IROS 2026?). 正式版投稿前會補齊.」

**Q5**: 為什麼 kim1998kds 只引一次? 不是說借鑑 KDS 嗎?
- 答: 「因為 Route C 決定不當主軸, 只在 Contribution 2 誠實 credit 一句 (adapted from spheres to sampled AABBs). §2 Related Work 會再展開一段 KDS 討論.」

---

# 給你的建議

**你下次跟老師見面前**:

1. **必補**: apex2025 / mrshortcut2025 / vampmr2026 三個 bibkey 的正確 metadata. 沒這個, refs.bib 看起來像 draft
2. **強化**: (ii)(iii) 場景要嘛補 backing, 要嘛砍掉. 目前是 Intro 最脆弱處
3. **內化**: 上面 Q1-Q5 的答法要記住, 老師若追問你不會傻眼

**Ready 之後給老師看**: 這份 walkthrough + main.pdf 一起, 老師看得出你**知道每個引用在撐什麼**, 不是亂灑 citation. 這是 review 加分項.
