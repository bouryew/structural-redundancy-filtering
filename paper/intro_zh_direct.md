# Introduction · 中文白話翻譯 + 問題標記

**用途**: 一一對應 main.tex 的 §1 Introduction 段落, 白話翻譯 + 標記回答了什麼問題.

**標記圖例**:
- 🟡 **主要在答**: 這段整段的核心任務
- 🟢 **順便答**: 這段同時答到的問題
- ⭐ 標星 = 對應老師 9/22 feedback

---

## 段 1

🟡 **主要在答**: 為什麼要做 CD 加速? (CD 真的是瓶頸嗎)
🟢 **順便答**: 多機器人情境有什麼特別?
🟢 **順便答**: 你怎麼知道 CD 真的佔了主要時間? (⭐ 老師 9/22 想聽的「正當性」)

**翻譯**:

在 sampling-based motion planning (SBMP) 這個領域, 碰撞檢查 (CD) 是**主要的執行時間成本**. 到了多機器人協同情境, pairwise 的 robot-robot CD 查詢隨機器人數量**二次方成長**, robot-obstacle CD 查詢只是線性成長. 當協同的手臂數量增加, FCL mesh 級的 CD 查詢就會主導端到端的執行時間 — 這使得**規劃吞吐量 (而非實機執行)** 成為現代以模擬為主的機器人工作流的實務瓶頸.

---

## 段 2

🟡 **主要在答**: ⭐ 沒硬體, 為什麼要做這個? (老師 9/22 核心 concern)
🟢 **順便答**: 具體哪些場景會需要?

**翻譯**:

這個瓶頸在**兩個具體場景**浮現:

**(i) 大規模模擬場景生成** · 做 imitation learning 資料用
- 例如 RoboTwin 在模擬中生成多樣的 dual-arm 場景
- 大規模 IL pipeline 都仰賴**上千次驗證過碰撞的軌跡展開 (trajectory rollout)**

**(ii) 規劃密集的多機器人協同**
- 規劃器對共享工作空間中幾十支手臂反覆評估候選運動計畫
- 每次規劃迭代的 CD 成本直接主導端到端執行時間

**兩個場景的共通點**: **規劃時 CD 就是限制吞吐量的關鍵** — 也就是限制了能建構什麼、能驗證什麼.

---

## 段 3

🟡 **主要在答**: 別人已經做了什麼? **為什麼現有方法都沒處理 broad-phase 這塊** (也就是「哪些 CD 呼叫根本不用跑」)?
🟢 **順便答**: Broad-phase 不是老東西嗎? (傳統有, 但沒人在多手臂情境做)

**翻譯**:

**近期的多手臂協同規劃框架 (例如 APEX-MR、mr-shortcut、VAMP-MR) 都採用** Temporal Plan Graph (TPG) — 這是**協同 agent 之間時間順序依賴的通用表示方式**, 能夠支援異步執行和軌跡 shortcut 等應用. 然而這些 TPG-based 規劃框架對每一對候選手臂對都直接透過 FCL 跑 mesh 級 CD, **沒有系統性的 broad-phase 機制**來判斷哪些 pair 結構上就保證不撞、可以直接跳過.

先前的 CD 加速研究可以分成**兩條正交的路**:

**(a) 每次 CD 呼叫的硬體加速**
- SIMD 平行 (VAMP、Motes 2026 多機器人 vector primitives)
- 在多手臂情境下最高可達 **1109 倍驗證加速**

**(b) 特定 planner 內部優化 (framework-specific)**
- 綁死在**某個 planner 的內部資料結構或排程**上的優化
- 例如: planner-internal 的 lazy collision checking、客製化的 validity-check 排程
- **要搬到別的 planner, 等於要重寫**

**兩條都沒回答 broad-phase 這個根本問題**:
> **哪些 pairwise CD 呼叫在結構上就保證不撞, 可以完全跳過 — 不管每次 CD 多快、不管用什麼 planner?**

雖然我們的過濾器也會讀 TPG 的時間資訊, 但我們是把 TPG 當作**跨 planner 共用的表示方式** — 同一份過濾器程式碼可以直接插進多個 planner, 不需要改任何 planner. 這跟 (b) 綁死 planner 內部的做法不一樣.

傳統 broad-phase 方法 (BVH、sweep-and-prune、spatial hashing) 在單物體 CD 領域早就成熟. 但**在 TPG-based 多關節機器人協同規劃**這個情境, **沒有前人系統性處理過**. (細部對比留在 §2 展開.)

---

## 段 4

🟡 **主要在答**: 我到底發現什麼?
🟢 **順便答**: ⭐ 我的題目主題是什麼? 手臂是什麼角色? (老師 9/22 feedback)

**翻譯**:

我們發現 TPG-based 的**多關節機器人協同規劃** — 也就是**每個 agent 都有運動學鏈 (kinematic chain) 的多 agent 系統**, 包含固定基座手臂、mobile manipulator、人形、蛇形、多指手 — 有**三個內在的結構冗餘**:

<!-- 原本的 footnote (手臂作為 experimental vehicle) 已移到 §4 Experiments 介紹, 按老師 10/12 feedback -->


**三個結構冗餘**:

**冗餘 1 · 空間冗餘** · 兩支手臂整段軌跡的 swept-volume 若不相交, 就**永遠不可能撞**; 這種手臂對的 pairwise CD 呼叫可證明是浪費.

**冗餘 2 · 時間冗餘** · 就算 swept-volume 有重疊, 兩支手臂的 time-varying AABB 也只在**短窗口**內重疊; 窗口外的 CD 呼叫都是浪費.

**冗餘 3 · 幾何/階層冗餘** · 就算 arm-level AABB 有重疊, **9 × 9 = 81 對 link** 中大部分仍然分離; per-link 分解可以進一步剪枝.

---

## 段 5

🟡 **主要在答**: 為什麼我的方法 framework-agnostic?
🟢 **順便答**: 現有 framework 為什麼沒發現這個?

**翻譯**:

**這三個冗餘不是某個框架的 bug** — 它們來自**多關節機器人的運動學結構 + TPG 協同的時間結構**. 但是, 現有框架對**每一對候選對 (candidate pair)** 都直接透過 FCL 跑 mesh 級 CD, 留下大量加速機會沒被利用.

---

## 段 6 · Contributions

🟡 **主要在答**: 我到底做了什麼 (deliverable)?
🟢 **順便答**: 為什麼有 novelty?
🟢 **順便答**: ⭐ 跟 VAMP-MR 差別在哪? (老師 9/22 可能關心)

**翻譯**:

**總結, 我們有三個貢獻**:

**1)** 我們**識別並實證量化** TPG-based 多關節機器人 CD 的**三個結構冗餘**: 空間、時間、幾何階層.

**2)** 我們提出 **3-Tier Cascade Filter** — 一個 framework-agnostic 的 broad-phase 過濾器, 三層分別利用一個冗餘, 借鑑 Kim 1998 的 kinetic data structures, 不需要修改任何 planner.

**3)** 當方法應用於多手臂協同規劃時, 我們的過濾器**減少 FCL mesh 級 CD 呼叫最多 78%**, 並帶來顯著的端到端 wall-clock 加速.

---

## 段 7 · 論文組織

🟡 **主要在答**: 讀者要往下讀什麼?

**翻譯**:

本論文其餘部分安排如下:

- **§2 Related Work** — 回顧協同運動規劃、碰撞檢查、kinetic data structures 相關工作
- **§3** — 介紹 3-Tier Cascade Filter 及其跟 TPG-based planner 的整合方式
- **§4** — 呈現實驗設計與結果
- **§5** — 討論對非手臂的多關節系統的推廣、限制、後續方向
- **§6** — 結論

---

# 簡報切頁建議

| Slide | 內容 |
|---|---|
| 1 | 段 1 · CD 是瓶頸 |
| 2 | 段 2 · 沒硬體正當性 (⭐ 老師 9/22) |
| 3 | 段 3 · 兩條路 + broad-phase 缺口 |
| 4 | 段 4 · 三個結構冗餘 (核心洞察) |
| 5 | 段 4 的註腳 · 題目主題 + 手臂角色 (⭐ 老師 9/22) |
| 6 | 段 5 · 冗餘是問題本質 |
| 7 | 段 6 · Contributions 三條 |
| 8 | 段 7 · 論文組織 |

**對老師 9/22 的三個回應** 分散在 slide 2 (沒硬體)、slide 5 (手臂角色)、slide 7 (contribution 跟硬體正交).
