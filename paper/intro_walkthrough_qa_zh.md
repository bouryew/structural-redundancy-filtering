# Introduction 逐段白話翻譯 + 對應問題

**目的**: 逐段對照現在 main.tex 的英文 Introduction, 白話翻譯每段, 標記**這段在答什麼問題**、**哪裡還有洞**.

---

## 段 1 · CD 是 planning bottleneck

### 英文原文
> "In sampling-based motion planning (SBMP)~\cite{lavalle2006planning,karaman2011sbmp}, collision detection (CD) is widely regarded as a dominant practical runtime cost, motivating an active line of research on CD acceleration~\cite{bialkowski2016certificates}. In coordinated multi-robot settings~\cite{solovey2016drrt}, this cost is further aggravated: as noted in recent multi-robot SBMP work, ``this cost quickly gets dominated by the robot-robot CCs which scale quadratically with the number of robots, while robot-obstacle CCs scale linearly''~\cite{motes2026multirobot}. Our own profiling on the APEX-MR cliff benchmark (Section~\ref{sec:experiments}) directly confirms this: FCL mesh-level CD accounts for essentially $100\%$ of ADG-construction wall-clock time. The consequence is that planning throughput, not physical execution, becomes the practical bottleneck of modern simulation-heavy robotics workflows."

### 白話翻譯
「在 sampling-based motion planning 領域 (LaValle 教科書 / Karaman 2011 經典), 碰撞檢查 (CD) 一直被公認是**實務上的主要 runtime 成本**, 這也是為什麼有很多論文 (例如 Bialkowski 2016 safety certificate) 專門研究**加速 CD**. 到了**多機器人協同 setting** (Solovey 2016 dRRT 是這個 field 的經典), 這個成本更嚴重. 引 Motes et al. 2026 原文:『成本很快被 robot-robot CC dominates, 它隨機器人數量二次方成長, robot-obstacle 只線性成長』. **我們自己的實驗 (§4 profiling)** 也直接證實: 在 APEX-MR cliff 這個 benchmark 上, FCL mesh 級碰撞檢查佔了整個 ADG 建構 wall-clock 幾乎 100%. 所以: 在現代 simulation-heavy 機器人工作流中, **planning 速度才是實務 bottleneck, 不是實機執行速度**」

### 這段在答什麼問題
- **Q1**: 為什麼你關心 CD? → **CD 是 SBMP field 公認的 bottleneck**
- **Q2**: 你的 setting 有什麼特別? → **多機器人二次方成長**
- **Q3**: 你怎麼知道 CD 真的是 bottleneck? → **我們自己實驗直接證實 (§4)**
- **Q4 · 老師 9/22 核心 concern**: 沒硬體正當性? → **planning 速度才是 bottleneck, 不是實機執行**

### 還有洞的地方
- ⚠️ **LaValle / Karaman** 我沒讀原文, 慣例引用
- ⚠️ **Bialkowski** 只有搜尋摘要, 沒讀全文
- ⚠️ 「Kleinbort NN debate」我沒在 Intro 提, 若 reviewer 讀過會抓, §2 有補救

---

## 段 2 · 三個 simulation-heavy 場景

### 英文原文
> "This bottleneck manifests concretely across three settings: (i) \emph{digital-twin validation}, where systems such as RoboTwin~\cite{mu2025robotwin} generate diverse dual-arm scenarios that must be repeatedly validated in simulation before deployment; (ii) \emph{imitation-learning data generation}, which requires large-scale trajectory rollouts, each verified for collision-freeness; (iii) \emph{interactive robot-cell design}, where designers iteratively evaluate coordinated multi-arm and mobile-manipulator layouts and require near-real-time CD feedback. Across all three, planning-time CD is what limits throughput and thus what is achievable."

### 白話翻譯
「這個 bottleneck 在三個具體場景浮現: (i) **Digital twin 驗證** — 像 RoboTwin (CVPR 2025) 這種系統, 產生多樣的 dual-arm 場景, 佈署前要在 simulation 反覆驗證; (ii) **Imitation learning 資料生成** — 需要大量 trajectory rollouts, 每個都要驗證 collision-free; (iii) **互動式機器人 cell 設計** — 設計師迭代評估多手臂/mobile manipulator 佈局, 需要近即時的 CD 回饋. 三個場景**都是 planning 時 CD 限制吞吐量**, 也就決定了能做出什麼、驗證什麼」

### 這段在答什麼問題
- **Q5 · 老師想聽的**: 沒硬體場景到底是什麼? → **三個具體場景 (DT / IL / interactive)**
- **Q6**: 為什麼這些場景值得投資? → **planning 速度決定 what is achievable**

### 還有洞的地方 (🔴 高危)
- ⚠️ **RoboTwin 主軸其實是 IL data generation, 不完全是 "digital twin validation"** — Reviewer 若讀 RoboTwin 會抓 misrepresentation
- ⚠️ **(ii) IL data generation 沒 citation** — 光敘述, reviewer 會問「哪篇 paper 說 IL 需要 collision-free rollouts?」
- ⚠️ **(iii) interactive robot-cell design 沒 citation** — 完全編的, reviewer 會問「哪家 CAD tool? 哪篇 paper?」

### 老師可能追問
- **「(ii) IL 你講的是誰的 paper?」** → 目前答不出來, 需要補 RT-1/ALOHA/OpenVLA
- **「(iii) interactive design 你講的是 Autodesk 還是誰?」** → 目前答不出來
- **「RoboTwin 真的做 DT validation 嗎? 我看它是做 data 生成」** → 承認, 改口氣或換 citation

---

## 段 3 · 現有方法兩條路 + 我補 broad-phase 缺口

### 英文原文
> "Existing CD acceleration falls into two orthogonal categories: (a) \emph{per-pair} acceleration via hardware parallelism (SIMD~\cite{thomason2024vamp,motes2026multirobot}, GPU~\cite{pan2012gpu}), achieving up to $1109\times$ validation speedups on multi-arm scenarios~\cite{motes2026multirobot}; and (b) \emph{framework-specific} optimizations tailored to individual planners---e.g., APEX-MR~\cite{apex2025} exploits temporal dependencies encoded in a Temporal Plan Graph (TPG). Neither category addresses the orthogonal \emph{broad-phase} question: which pairwise CD queries are structurally guaranteed to return ``no collision'' and can be skipped entirely, regardless of the per-pair CD cost or the underlying planner? While classical broad-phase methods (BVH, sweep-and-prune, spatial hashing) are well established in single-object CD, no prior work systematically addresses this question in the setting of TPG-based coordinated multi-articulated-robot planning. (We defer a detailed comparison of hardware-acceleration, framework-specific optimization, and prior broad-phase techniques to Section~\ref{sec:related}.)"

### 白話翻譯
「現有 CD 加速分兩類 (兩軸正交): (a) **每次 CD 呼叫加速** — 靠硬體平行 (SIMD: VAMP / Motes 2026; GPU: Pan & Manocha 2012), 在多手臂 setting 最高拿到 1109 倍加速; (b) **特定 planner 內部優化** — 例如 APEX-MR 利用 TPG 的時間依賴. **兩條路都沒回答 broad-phase 這個根本問題**: 哪些 pairwise CD 呼叫在結構上就保證不撞, 可以完全跳過, 不管每次 CD 多快、不管用什麼 planner? 傳統 broad-phase 方法 (BVH / SAP / spatial hashing) 在單物體 CD 早就成熟, 但**在 TPG-based 多關節機器人協同 setting**, 沒人系統性做過. (硬體加速、framework-specific 優化、傳統 broad-phase 技術的細部對比, 我們 defer 到 §2 Related Work)」

### 這段在答什麼問題
- **Q7**: 別人已經做了什麼? → **兩條路 (hardware / framework-specific)**
- **Q8**: 為什麼你的東西沒被涵蓋? → **broad-phase 這個 dimension 沒人系統性做**
- **Q9**: Broad-phase 不是老東西嗎? → **傳統方法確實成熟, 但沒人在 TPG-based multi-arm setting 系統性研究**

### 還有洞的地方
- ⚠️ **APEX-MR bibkey 是 TODO** — reviewer 一看 refs.bib 全是 TODO 直接抓
- 論述本身還算完整, 但 Related Work 展開後才會真的說服 reviewer

---

## 段 4 · 三個結構冗餘 (核心洞察)

### 英文原文
> "We observe that TPG-based coordinated planning for \emph{multi-articulated robots}\footnote{We use \emph{multi-articulated-robot} to refer to systems with multiple agents each having a kinematic chain: fixed-base arms, mobile manipulators, humanoids, snake robots, and multi-finger hands. This scope excludes single-rigid-body robots such as AGVs and quadrotors, where our per-link geometric redundancy (Tier~3) does not apply, though Tiers~1--2 generalize.} exhibits three inherent \emph{structural redundancies}:
> \begin{enumerate}
>     \item \textbf{Spatial redundancy.} Two arms whose entire trajectory swept-volumes are disjoint can never collide; their pairwise CD queries are provably wasted.
>     \item \textbf{Temporal redundancy.} Even when swept-volumes overlap, the time-varying axis-aligned bounding boxes (AABBs) of the two arms overlap only in short windows; CD queries outside these windows are wasted.
>     \item \textbf{Geometric-hierarchical redundancy.} Even when arm-level AABBs overlap, the $9 \times 9 = 81$ pairs of individual links mostly remain spatially separated; per-link decomposition further prunes.
> \end{enumerate}"

### 白話翻譯
「我們發現, **TPG-based 多關節機器人協同規劃** (footnote: multi-articulated-robot 特指有 kinematic chain 的多 agent 系統, 包含手臂 / mobile manipulator / humanoid / snake / multi-finger hand. 不含 AGV / quadrotor 這種單一 rigid body — 對它們, Tier 3 不適用, Tier 1/2 仍可 generalize) 有**三個內在的結構冗餘**:

1. **空間冗餘**: 兩支手臂整段軌跡掃過的空間若不相交, 就永遠不可能撞; 這種 pairwise CD 呼叫**先驗地就是浪費**.
2. **時間冗餘**: 就算 swept-volume 有重疊, 兩支手臂的 time-varying AABB 只在短窗口重疊; 窗口外的 CD 呼叫都是浪費.
3. **幾何/階層冗餘**: 就算 arm-level AABB 重疊, 81 對 link 中大部分仍然分離; per-link 分解可以進一步 prune」

### 這段在答什麼問題
- **Q10**: 你到底發現什麼? → **三個結構冗餘**
- **Q11 · 老師 9/22 concern**: 為什麼你這個不只 arm? → **footnote 明確界定 scope, 包含 humanoid/mobile mani, 排除 AGV**
- **Q12**: 每個冗餘怎麼判斷? → **一句話 intuition (三個 bullet)**

### 還有洞的地方 (🔴 高危)
- ⚠️⚠️ **「$9 \times 9 = 81$」這個數字可能錯**. Panda 7-DoF URDF 通常是 8 links (base + 7 joint), 若你程式碼實際 loop 64 對 link 而不是 81 對, **這個是硬錯誤**, 送出去被 reviewer 抓等於自打嘴
- **必須現在確認** (見文末 R7)

### 老師可能追問
- **「Tier 3 的 81 對怎麼算?」** → 若真是 81 就 OK, 若是 64 就要改
- **「為什麼是這 3 個冗餘, 不是 2 個或 4 個?」** → 目前 Intro 沒 preemptively 答, 需要 §3 展開

---

## 段 5 · 三冗餘不是 framework artifact (承先啟後)

### 英文原文
> "These redundancies are not framework artifacts---they follow from the kinematic structure of articulated robots and the temporal structure of TPG-based coordination. Yet existing framework implementations dispatch mesh-level CD via FCL~\cite{pan2012fcl} for essentially every candidate pair, leaving substantial acceleration opportunity unexploited."

### 白話翻譯
「**這三個冗餘不是某個 framework 的 quirk**, 是**問題本身的性質** — 來自多關節機器人的 kinematic 結構, 加上 TPG-based 協同的時間結構. 但**現有 framework 對每對 candidate pair 都直接用 FCL (Pan et al. 2012) 跑 mesh 級 CD**, 留下大量加速機會沒被 exploit」

### 這段在答什麼問題
- **Q13**: 為什麼你的方法 framework-agnostic? → **因為冗餘是 problem property, 不是 framework quirk**
- **Q14**: 現有 framework 為什麼沒發現? → **他們每對都直接 dispatch FCL, 沒 broad-phase 過濾**

### 還有洞的地方
- 承接段, 沒硬 backing 需求
- FCL 引用 pan2012fcl 是標準用法, 沒問題

---

## 段 6 · 三個 Contributions (First / Second / Third)

### 英文原文
> "In summary, we make three contributions.
> \textbf{First}, we identify and empirically quantify three structural redundancies in TPG-based multi-articulated-robot CD---spatial, temporal, and geometric-hierarchical---across three state-of-the-art coordinated planners (APEX-MR~\cite{apex2025}, mr-shortcut~\cite{mrshortcut2025}, VAMP-MR~\cite{vampmr2026}).
> \textbf{Second}, we propose the \emph{3-Tier Cascade Filter}, a framework-agnostic broad-phase filter with three tiers, each exploiting one redundancy, adapted from kinetic data structures~\cite{kim1998kds} (spheres $\rightarrow$ sampled AABBs for high-DoF articulated bodies), requiring no planner modification.
> \textbf{Third}, we validate the filter on 17 environments (11 APEX-MR LEGO assembly tasks, 6 mr-shortcut multi-arm setups) and three articulated-robot types (Panda 7-DoF, Motoman GP4 6-DoF, xArm 7), reducing FCL calls by up to 78\% and achieving $3.86\times$ ADG-construction speedup on APEX-MR and $+29\%$ pooled planning speedup on VAMP-MR---despite VAMP-MR already using SIMD-accelerated per-pair CD, demonstrating orthogonality with hardware acceleration."

### 白話翻譯
「總的來說, 我們有三個貢獻:

**第一**, 我們**識別並實證量化** TPG-based 多關節機器人 CD 的**三個結構冗餘** (空間 / 時間 / 幾何階層), 在**三個 SOTA 協同 planner** (APEX-MR, mr-shortcut, VAMP-MR) 上驗證.

**第二**, 我們提出 **3-Tier Cascade Filter** — 一個 framework-agnostic 的 broad-phase 過濾器, 三層各 exploit 一個冗餘, **借鑑 KDS (Kim 1998) 但把球體改成抽樣 AABB 適合高 DoF 多關節**, **不需改任何 planner**.

**第三**, 我們在 **17 環境 × 3 手臂類型 (Panda 7-DoF / GP4 6-DoF / xArm 7)** 上驗證, FCL 呼叫減 78%, APEX-MR 加速 3.86 倍, VAMP-MR pooled planning 加速 +29% — **儘管 VAMP-MR 已經用 SIMD 加速每次 CD**, 證明我們**跟硬體加速正交**」

### 這段在答什麼問題
- **Q15**: 你到底做了什麼? → **三個具體 deliverable**
- **Q16**: 為什麼有 novelty? → **第一次系統性刻畫 + 通用架構 + 廣泛實測**
- **Q17 · 老師 9/22 直接關心**: 跟 VAMP-MR 差別在哪? → **正交, 疊加還 +29%**
- **Q18**: 你敢說 framework-agnostic? → **在 3 個 SOTA planner 都驗證了**

### 還有洞的地方 (🔴 中高危)
- ⚠️⚠️ **apex2025 / mrshortcut2025 / vampmr2026 三個 bibkey 都是 TODO** — reviewer 一定抓
- ⚠️ **$3.86\times$ 只有 cliff 一個 task 嗎?** — reviewer 會問「11 個 LEGO task 為什麼只報 cliff?」
- ⚠️ **+29% pooled 怎麼 pool?** — 定義不清 reviewer 會問
- ⚠️ **kim1998kds 只提一句「adapted」** — reviewer 可能問「你到底 borrow 什麼、改了什麼」, §2 才有機會展開

### 老師可能追問
- **「Contribution 1 說『首次系統性』, 你確定沒人做過?」** → 需要 §2 Related Work backing
- **「Contribution 2 說 framework-agnostic, 那 mr-shortcut 你怎麼接的?」** → §3 Integration 要交代
- **「Contribution 3 的 +29% 是好是壞?」** → 需要跟 VAMP-MR 純 SIMD 對比 curve

---

## 段 7 · 論文組織

### 英文原文
> "The remainder of the paper is organized as follows.
> Section~\ref{sec:related} reviews related work in coordinated motion planning, collision detection, and kinetic data structures.
> Section~\ref{sec:method} presents the 3-Tier Cascade Filter and its integration with TPG-based planners.
> Section~\ref{sec:experiments} presents the experimental setup and results.
> Section~\ref{sec:discussion} discusses generalization to non-arm articulated systems, limitations, and future work.
> Section~\ref{sec:conclusion} concludes."

### 白話翻譯
「本論文其餘部分安排如下: §2 回顧協同運動規劃、碰撞檢查、KDS 等相關工作. §3 呈現 3-Tier Cascade Filter 及其跟 TPG-based planner 的整合方式. §4 呈現實驗設計與結果. §5 討論對 non-arm 多關節系統的 generalization、限制、後續方向. §6 結論.」

### 這段在答什麼問題
- **Q19**: 我要往下讀什麼? → **paper roadmap**
- 標準句型, 沒 backing 需求

---

# 🎯 Summary · Intro 目前答了 19 個問題, 但有 4 大洞

## 已答清單 (Intro 現在的 backing)
| # | 問題 | 段落 | 強度 |
|---|---|---|---|
| Q1 | CD 是 SBMP 主要成本? | §1 | ✅ 硬 (3 重 backing) |
| Q2 | 多機器人 CD 二次方? | §1 | ✅ 硬 (Motes quote) |
| Q3 | 你怎麼知道 CD 真的 dominate? | §1 | ✅ 硬 (自己實驗 §4) |
| Q4 | 沒硬體正當性? | §1 | ✅ 硬 (planning throughput 論點) |
| Q5 | 沒硬體場景到底是什麼? | §2 | ⚠️ 中 (只 (i) 有引用) |
| Q6 | 為什麼這些場景值得做? | §2 | ✅ 硬 |
| Q7 | 別人做了什麼? | §3 | ✅ 硬 (兩條路) |
| Q8 | 為什麼你的沒被涵蓋? | §3 | ✅ 硬 (broad-phase gap) |
| Q9 | Broad-phase 不是老東西嗎? | §3 | ✅ 硬 (界定 setting 差異) |
| Q10 | 你發現什麼? | §4 | ✅ 硬 (3 冗餘) |
| Q11 | 為什麼不只 arm? | §4 footnote | ✅ 硬 (scope 界定) |
| Q12 | 每個冗餘怎麼判斷? | §4 bullet | ✅ 硬 |
| Q13 | 為什麼 framework-agnostic? | §5 | ✅ 硬 (problem property) |
| Q14 | 現有 framework 為什麼沒發現? | §5 | ✅ 硬 |
| Q15 | 你到底做什麼? | §6 | ✅ 硬 (3 contributions) |
| Q16 | 為什麼有 novelty? | §6 | ✅ 硬 |
| Q17 | 跟 VAMP-MR 差別? | §6 | ✅ 硬 (+29% 正交) |
| Q18 | 敢說 framework-agnostic? | §6 | ✅ 硬 (3 planner) |
| Q19 | 怎麼讀下去? | §7 | ✅ 標準 roadmap |

## 4 大洞 · reviewer 一定會抓

### 🔴🔴 洞 A · $9 \times 9 = 81$ 可能算錯
- 段 4 明講 "$9 \times 9 = 81$ pairs of individual links"
- Panda 7-DoF 通常 8 links, 兩 arm 是 $8 \times 8 = 64$ 對
- **你要確認你程式碼實際 loop 幾個 pair**

### 🔴🔴 洞 B · 3 個 baseline bibkey 是 TODO
- refs.bib 裡 apex2025 / mrshortcut2025 / vampmr2026 都標 TODO
- Reviewer 一看直接抓 draft

### 🔴 洞 C · (ii)(iii) 無 backing
- 段 2 的 IL data generation 和 interactive design 光敘述沒引用
- 老師會質疑 motivation credibility

### 🔴 洞 D · RoboTwin 撐 "DT validation" 不完全對
- RoboTwin 主軸是 dual-arm IL data, 不是 DT validation
- Reviewer 讀過會抓 misrepresentation

---

## 建議下一個動作

1. **確認 R7 · Link 數** (30 秒) — 你查一下你程式碼實際迴圈幾對
2. **確認 R3 · Baseline metadata** — APEX-MR / mr-shortcut / VAMP-MR 的正確 venue / 作者
3. **處理 R1 · (ii)(iii) 沒 backing** — 決定砍 or 補
4. **處理 R2 · RoboTwin 改口氣或換 citation**

這 4 個處理完, Intro 送給老師就沒硬傷.
