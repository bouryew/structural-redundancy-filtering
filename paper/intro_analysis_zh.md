# Introduction 內容分析 · 已回答 vs 待補洞

**基於**: `main.tex` 當前的 Introduction 段落
**用途**: 給你看 Intro 現在**答了哪些問題** + **哪些問題 reviewer 會抓**

---

## ✅ 已經回答的問題 (Intro 當前 backing)

### Q1 · 為什麼 CD 是 planning 主要成本?
**回答方式**: 混合 secondhand + own experiment
- 用 Bialkowski 2016 的**行為證據** (他們寫論文加速 CD, 代表社群公認 CD 貴)
- 用 Motes 2026 的**直接 quote**「robot-robot CC scales quadratically dominates」
- **用自己實驗 forward-reference** (§4 profiling: FCL 佔 ADG wall-clock ≈ 100%)
- **強度**: ✅ 硬. 三重 backing.

### Q2 · 多機器人為什麼更嚴重?
**回答**: 引 Motes 2026 原文 quote「quadratic scaling」+ Solovey 2016 (MRMP established hard field)
- **強度**: ✅ 硬. Direct quote.

### Q3 · 沒硬體正當性 (老師 9/22 核心 concern)?
**回答**: 三個 simulation-heavy 場景
- (i) digital-twin validation — 引 RoboTwin
- (ii) imitation-learning data generation — **無引用**
- (iii) interactive robot-cell design — **無引用**
- **結論**: "planning throughput, not physical execution, determines what can be built"
- **強度**: ⚠️ 中. (i) 有引用但 RoboTwin 主軸不完全對, (ii)(iii) 沒 backing.

### Q4 · 現有方法為什麼不夠?
**回答**: 兩條路 + 都不做 broad-phase
- (a) hardware: VAMP / Motes / GPU
- (b) framework-specific: APEX-MR TPG
- 一句話帶 BVH / SAP / spatial hashing 的 gap
- Defer 細部對比到 §2
- **強度**: ✅ 硬. 分類清楚.

### Q5 · Broad-phase 缺口是什麼?
**回答**: 明確定義「which pairwise CD queries are structurally guaranteed to return no collision and can be skipped entirely」
- **強度**: ✅ 硬. 這是 gap statement.

### Q6 · 三個結構冗餘是什麼?
**回答**: enumerate 三個 (spatial / temporal / geometric-hierarchical) 各附短定義
- **強度**: ✅ 硬. 你原創定義.

### Q7 · 為什麼是 "multi-articulated-robot" 不是 multi-arm 或 multi-robot?
**回答**: Footnote 明確界定 scope
- Include: 手臂 / mobile manipulator / humanoid / snake / multi-finger hand
- Exclude: 單一 rigid body (AGV / drone) — T3 不適用
- **強度**: ✅ 硬. 誠實界定, 回應老師「不只手臂?」challenge.

### Q8 · 我的三個貢獻是什麼?
**回答**: prose 段落 (First/Second/Third 粗體)
- Contribution 1: 刻畫 + 量化 3 冗餘 (across 3 SOTA planner)
- Contribution 2: 3-Tier Cascade Filter (KDS-adapted, framework-agnostic)
- Contribution 3: 廣泛驗證 + hardware 正交 (VAMP-MR +29%)
- **強度**: ✅ 硬. 清楚 punchy.

---

## ⚠️ 沒回答的問題 · Reviewer 會抓 (優先度排序)

### 🔴 高優先度 (若不處理會被拒稿或 major revision)

#### R1 · IL 資料生成 + interactive design 完全沒 backing
- Intro §2 這段:「(ii) imitation-learning data generation, ... (iii) interactive robot-cell design」都是**光敘述無 citation**
- Reviewer 會問「你怎麼知道 IL 需要 collision-free rollouts?」「有哪篇 paper 說 CAD tool 需要即時 CD?」
- **選項**: (A) 補搜 RT-1/ALOHA/OpenVLA 撐 (ii); Autodesk Robotics 或類似撐 (iii). (B) 砍掉 (ii)(iii) 只留 (i).
- **危險程度**: 🔴🔴 直接質疑 motivation credibility

#### R2 · RoboTwin 撐得起 "digital twin validation" 嗎?
- RoboTwin 主軸是 dual-arm **data generation for imitation learning**, 不是 "digital twin for planning validation"
- Reviewer 若真讀 RoboTwin, 會抓 misrepresentation
- **選項**: (A) 找其他更貼切的 DT paper (NVIDIA Isaac Sim, Siemens Xcelerator survey). (B) 改口氣 "recent DT frameworks such as RoboTwin exemplify the trend of dual-arm scenario generation".
- **危險程度**: 🔴 中高. 要嘛 misrepresent 要嘛換 citation.

#### R3 · APEX-MR / mr-shortcut / VAMP-MR 三個 baseline 都是 TODO bibkey
- refs.bib 裡標的都是 TODO 作者/venue
- Reviewer 一看 references 全是 TODO 直接抓
- **選項**: 你確認正確 metadata 給我補. VAMP-MR 我已知 arXiv 2607.13478, APEX-MR / mr-shortcut 需要你確認 RSS 2025 / IROS 2025 的正確作者 title
- **危險程度**: 🔴🔴 直接被抓 draft 送人

### 🟡 中優先度 (reviewer 會問, 但你可以現場答)

#### R4 · $3.86\times$ 只有 cliff 一個 task?
- Intro Contribution 3 說 "$3.86\times$ ADG-construction wall-clock speedup on APEX-MR"
- Reviewer 會問「11 個 LEGO task 為什麼只報 cliff?」
- **答法** (§4 展開時解決): "cliff is one representative task; per-task breakdown in §4.5 shows range from XX to YY, with median XX"
- **危險程度**: 🟡 中. 現場可答.

#### R5 · +29% pooled planning speedup 怎麼 pool?
- "pooled" 這個字 reviewer 會問「怎麼 pool? mean? median? weighted?」
- **答法** (§4 展開時解決): 定義 pool 方法
- **危險程度**: 🟡 中. 定義清楚就過.

#### R6 · 為什麼是 3 個 tier 不是 2 或 4?
- Reviewer 會問「為什麼剛好 3 個 redundancy」「有沒有其他潛在冗餘我沒考慮」
- **答法**: 「這 3 個是我們觀察到最主要, 各對應 kinematic + temporal + hierarchical 一種 axis」— 可以補一句到 Intro
- **危險程度**: 🟡 中. 要在 §3 展開.

#### R7 · 為什麼 Tier 3 是 9x9 = 81 links?
- Panda 7-DoF 實際上有 8 links (base + 7 joint), xArm 7 類似, GP4 6-DoF 有 7 links
- 說「$9 \times 9 = 81$」對 Panda 錯了 (應該是 $8 \times 8 = 64$ or $7 \times 7 = 49$ 依算法)
- **危險程度**: 🔴🔴 數字錯. **要修**.
- 建議改成: "for two 8-link Panda arms, up to $8 \times 8 = 64$ link pairs (some pairs constant so effective count lower)" 或直接改一個 general 描述

### 🟢 低優先度 (nice to have)

#### R8 · Correctness guarantee (sampling vs analytical)?
- Reviewer 會問「你 sampling 之間會 miss 碰撞嗎? 有 correctness proof 嗎?」
- **答法** (§5 Limitations 已規劃): 誠實承認 "sampled bound + margin, not analytical", future work 補 Jacobian bound
- **危險程度**: 🟢 低. Limitation 誠實 disclose 就過.

#### R9 · 與 Motes 2026 的關係?
- Motes 也做 multi-arm SIMD, reviewer 可能問「你為什麼不 subsumed by Motes?」
- **答法**: Motes 加速每次呼叫, 我減少呼叫次數, 正交. §4 Route C 疊加測試證明.
- **危險程度**: 🟢 低. Intro 有暗示 (Contribution 3), §2 展開會更清楚.

#### R10 · Multi-articulated-robot 這個名詞是你發明的?
- Field 常見用 "multi-robot" 或 "multi-manipulator", 不是 "multi-articulated-robot"
- Reviewer 可能問「這個 term 是 established 還是你新造?」
- **答法**: 承認是為了精確界定 scope 新造 term, footnote 已列清楚 include/exclude
- **危險程度**: 🟢 低. Footnote 已處理.

---

## 建議行動順序

**立刻 (下週前)**:
1. **R7 · 修 $9 \times 9 = 81$ 數字錯誤** — 5 分鐘, 現在就改
2. **R3 · 補 3 個 baseline 正確 bibkey** — 需要你確認 metadata
3. **R1 · 決定 (ii)(iii) 怎麼處理** — 砍掉 or 補引用

**兩週內**:
4. **R2 · RoboTwin 引用改口氣** — 找更 appropriate DT paper 或改敘述
5. **R6 · 補一句「為什麼 3 個 tier」** — 一個句子 preemptively 答 reviewer

**§2/§3/§4 展開時處理**:
6. R4 · $3.86\times$ per-task breakdown → §4.5
7. R5 · pooled speedup 定義 → §4.5
8. R8 · Correctness → §5 Limitations
9. R9 · vs Motes → §2 展開

---

## 你要不要現在解決 R7?

R7 是**唯一可以現在就修完的硬錯誤** ($8 \times 8$ vs $9 \times 9$).

Panda 7-DoF URDF 標準的 link count:
- 通常包含: base_link + panda_link0 + panda_link1 + ... + panda_link7 + hand
- 若計算「兩個 arm 之間可能相撞的 link pair」, 通常算 7 arm links (link1 到 link7), 有些包含 gripper (link8)

**若我實驗真的用 $8 \times 8 = 64$ 而不是 $9 \times 9 = 81$**, 就要修. 若確實是 9 links (含 base + 7 joint + gripper), 就沒錯.

**你確認一下你程式碼裡實際 loop 幾對 link pair, 我對應改 Intro 數字.**
