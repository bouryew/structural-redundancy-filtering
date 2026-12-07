# Phase A 簡報講稿 (5 slides)

**對應**: `PHASE_A_KDS_MAPPING_v6.pptx`
**時長**: 約 8-10 分鐘 + Q&A
**風格**: 自然口語, 少英文詞
**目的**: 回應老師 8/5 meeting feedback #2「整理你和 KDS 實際有關聯的地方」

---

## 📌 講之前先講的一句話 (開場)

> 「老師好, 這份是 Phase A 的成果, 專門回應您 8/5 提到的**第二個 feedback** — 要我整理『跟 KDS 到底有什麼實際關聯』。我用五頁把這件事講清楚。」

---

## Slide 1 — 封面 (30 秒, 可跳過)

**畫面**: 標題 "Phase A: KDS Mapping" + 老師原話引用 + 3 個核心 slide 預覽

**你講**:

> 「這頁只是 cover, 我快速帶過。這份簡報**回應老師 8/5 meeting 的第二點**, 也就是要我整理清楚『Roy 這個做法到底跟 Kim 1998 的 KDS 有什麼實際關聯』。
>
> 因為老師擔心, 如果我沒講清楚, reviewer 會打『你這根本不是 KDS 啊』。
>
> **我用 3 個核心 slide 回答這件事**: 一個對照表 (證明我跟 KDS 有關聯), 一個主動 disclaim (承認實作上偏離什麼), 一個差異化 (跟其他相關工作區別開)。」

**過渡**: 「先看架構。」

---

## Slide 2 — 3-Tier Cascade 架構 (1-2 分鐘)

**畫面**: T1 / T2 / T3 三欄, 每欄有名字、儲存內容、觸發時機、平均 skip%、是否真 KDS

**你講**:

> 「先回顧我的做法。我的 broad-phase collision filter **有 3 層**, 從最粗到最細。
>
> **第一層 T1 是**靜態 swept-volume AABB** — 意思是把整段軌跡上每個手臂的 capsule AABB 全部聯集起來, 變成一個大長方體, **一次算完**, 不隨時間變。兩支手臂如果連這個大長方體都不相交, 表示整段軌跡不可能撞。
>
> 這一層**便宜, 但不是真 KDS**, 因為沒有 event queue。它是**靜態 prefilter**, 平均擋掉 32% 的 pair。
>
> **第二層 T2** 是真 KDS 的主力。它維護的是**每支手臂在時間 t 的 AABB**, 隨手臂動而變化, 用 event queue 追蹤兩支手臂的 AABB 在**什麼時間開始重疊、什麼時間結束**。只有在重疊時段才會進到下一層或直接 FCL 精算。平均擋掉 54% 的 pair, **是主力**。
>
> **第三層 T3** 是 per-link 版, 更細。每對 link (9×9 = 81 對) 各自維護一個 event queue, 追蹤具體哪對 link 真的靠近。**貴, 但精細**, 對大 task 特別有效, 平均再擋 2% 的 pair。
>
> **合計三層擋掉 88% 的 pair, 只有 12% 進 FCL 精算**。這就是我 speedup 的來源。」

**過渡**: 「架構講完了, 現在進入重點 — 我跟 Kim 1998 的 KDS 元素對照。」

---

## Slide 3 — KDS 元素對照表 (2-3 分鐘, ⭐ 核心)

**畫面**: 4 欄表格 (Kim 1998 元素 / T1 / T2 / T3) × 7 列 (6 元素 + 結論)

**你講**:

> 「這頁是**核心** — 我用 Kim 1998 KDS 的 6 個元素, 對照我三層的實作。
>
> 先解釋一下 Kim 1998 的 KDS 有 6 個核心元素:
>
> 1. **Kinetic Attribute** — 隨時間變化的幾何屬性, 例如 Kim 1998 是「最近 feature 對」。
> 2. **Certificate** — Boolean 判斷式, 證明屬性目前是對的。
> 3. **Failure Time** — 每個 certificate 什麼時候會失效, 從運動函數**解方程**得到。
> 4. **Event Queue** — 按失效時間排序的優先佇列。
> 5. **Update Rules** — event 發生時 local 更新, 不做全部重算。
> 6. **Priority Ordering** — event 按時間先後處理, 保證不漏。
>
> 這 6 個元素構成 event-driven 的 KDS pipeline。
>
> **接下來我一個一個對到我三層的實作**:
>
> **T1 灰色欄**: 大部分是 N/A, 因為 T1 沒時間變化、沒 event queue、沒 update rules — **不是真 KDS**, 是輔助 prefilter。
>
> **T2 綠色欄**: 這才是我 KDS 的主力。
> - Attribute 是「兩支手臂 AABB(t) 是否重疊」— **符合 KDS 定義的動態幾何屬性**。
> - Certificate 是「每個時間點 AABB 不相交的 boolean」— 精神跟 Kim 1998 一樣, 但**是離散到 waypoint**, 不是連續 predicate。
> - Failure Time 我用**掃描式**, 掃過 waypoint 看狀態變化 — **這是我唯一核心偏離的地方**, 下一頁專門解釋。
> - Event Queue 是「每對手臂的 sorted event list」— **完全對應 Kim 1998**。
> - Update Rules 是「event 給我區間, 我只在區間內做 FCL 精算」— **完全對應 KDS interval pruning 精神**。
> - Priority Ordering 也是按時間先後 — **一致**。
>
> **T3 橘色欄**: 跟 T2 邏輯完全一樣, 只是細到 per-link 級 (81 對 link event queue), 也**是真 KDS**。
>
> 底部這一列**「是不是真 KDS?」給結論**:
> - T1: **不是**, 是輔助 prefilter
> - T2: **真 KDS** (6 元素中 4 一致 + 1 部分一致 + 1 偏離)
> - T3: 同 T2, **真 KDS** (更細粒度)
>
> **重點**: 我論文寫法會是**「3-Tier Cascade with 2 KDS event queues (T2, T3) + 1 static prefilter (T1)」**, 明確 disclaim 三層的性質。」

**過渡**: 「6 元素中有 1 個核心偏離 — Failure Time 我用掃描式, 不用解方程式。下一頁專門解釋為什麼。」

---

## Slide 4 — Sampled vs Analytical Disclaim (2-3 分鐘, ⭐ 救命 slide)

**畫面**: 3 個 box (紅: analytical 不適用 · 綠: sampled 剛好 · 藍: 3 個 sufficient 理由) + 底部大字結論

**你講**:

> 「這頁專門解釋**為什麼我 Failure Time 用掃描式而不是 Kim 1998 的解方程式**。我要主動說明, 這**不是弱點, 是務實選擇**。
>
> **紅色 box: 為什麼解方程式對我不適用**
>
> Kim 1998 原版需要解方程算出 event 精確時間。但對我的 domain — 6 自由度手臂 — **手臂末端位置公式是三角函數複合** (一堆 sin cos)。要寫「兩個 AABB 什麼時候開始相交」的方程式, 這個方程式**沒有代數解**, 只能用 Newton's method 數值迭代。
>
> 每對手臂、每次都要重算一堆 forward kinematics, **累積起來成本比省下來的時間還多**。所以對我 domain, **解方程式不適用, 不是我不想做, 是不划算**。
>
> **綠色 box: 為什麼掃描式對我剛好**
>
> 我的上游 planner 是 **RRT**, RRT 本來就把軌跡切成 100-200 個離散路徑點。這是**既有輸入**, 我沒多做。
>
> 每個路徑點算兩支手臂 AABB 有沒有重疊, 只要 6 個大小比較, **超便宜**。
>
> 最重要的是, **我用同一批路徑點做 event 跟後續 FCL 精算**, 兩者完全一致, 沒有多餘的離散化成本。所以掃描式**天生跟 RRT 契合**。
>
> **藍色 box: 掃描式對我夠用的 3 個理由**
>
> 第一, **路徑點密度是 20-50 毫秒**, 手臂在這麼短時間內移動的距離**遠小於 AABB 半徑** (8 公分), 所以「event 開始又結束都在兩路徑點之間」的機率**趨近於零** — 實務上沒漏過 event。
>
> 第二, **就算真的漏了 event, FCL 精算才是最終答案** — 只影響 filter 效率, **不影響碰撞判定的正確性**。
>
> 第三, **對高自由度手臂, 掃描式是唯一可行的選擇** — 解方程式太貴又沒公式解。
>
> **底部大字結論**: 掃描式是務實選擇, 不是弱點。我論文會寫「**KDS 精神 + 掃描式 event 偵測**」, 主動說明這個設計選擇。這樣 reviewer 看到, 反而會覺得**我懂 KDS 理論, 有意識地做了 practical 適配**。」

**過渡**: 「這頁講完老師擔心的核心問題, 最後一頁快速講差異化。」

---

## Slide 5 — Differentiation (2 分鐘)

**畫面**: 3 個 box (橘: vs USQ · 紅: vs VAMP-MR · 深藍: vs pure KDS)

**你講**:

> 「這頁是為了防**reviewer 打『這 USQ / VAMP-MR / pure KDS 已經做了』**。我列 3 個相近工作, 明確講清楚差異化。
>
> **對 USQ (Zhang, WAFR 2024)**: 他們也做 broad-phase filter, 但是**2D 移動機器人**用**空間 quad-tree**。我是**3D articulated arm**, 用**時間變化的 kinetic AABB event queue**, 而且**有 KDS 理論根基** — 他們是 heuristic tree, 沒理論基礎。
>
> **對 VAMP-MR (Huang, IROS 2026)**: 這是我 slide 8 提過的直接對手, CPU SIMD 硬體加速 148×。**他們做的是 narrow-phase per-check 加速**, 我做的是**broad-phase filter, 完全不同 axis**。**兩者可以疊加** — 我 Route C 實驗證明把 KDS 加進 VAMP-MR 額外 +29% speedup。
>
> **對 Pure Kim 1998 KDS**: 剛剛講過, 他們**解方程式**我用**掃描式**。這是**適配 discretized RRT planner 輸出**的必要 trade-off, 不是弱點。
>
> 所以我論文會強調: **『這是首個把 KDS 套用到 multi-arm broad-phase filter 的工作, framework-agnostic (Route C 證明), 且明確 disclaim sampled event detection 的實作 trade-off』**。」

**過渡** (若進 Q&A): 「Phase A 的產出就是這 5 頁 + 一份詳細 markdown 文件, 論文 §3 直接抄就好。**接下來我會依老師建議做 Phase B (dynamic replan POC) 跟 event count 實測**。歡迎老師 comment。」

---

## 🎯 講完 Phase A 的 3 句總結

若老師問「你這 Phase A 講完重點是什麼?」:

> **1. 我 3 層中 T2 和 T3 是真 KDS** (6 元素 4 一致 + 1 部分一致 + 1 偏離), T1 是輔助靜態 prefilter。
>
> **2. 唯一核心偏離是 Failure Time — 我用掃描式而非解方程式**, 這是務實選擇 (6-DoF 手臂沒 closed-form 解 + RRT 本來就 discrete)。
>
> **3. 論文寫法是「KDS-inspired with sampled event detection」**, 主動 disclaim, 保住 KDS 論述根基, 對抗 reviewer 「不是真 KDS」的攻擊。

---

## 🛡️ 老師可能追問的 8 個問題 (快速對答)

### Q1: 「Kim 1998 那個 attribute 是什麼?」
**A**: 「兩個 3D 凸多面體之間的**最近 feature 對** — feature 是頂點/邊/面。當這對距離變 0 = collision。」

### Q2: 「你 T2 event queue 具體怎麼實作?」
**A**: 「Sorted list, 每對手臂一個。Event 是 `(時間點, START 或 END)`, 掃 waypoint 時記錄, 之後按時間順序讀出來看區間。」

### Q3: 「T3 是 81 個獨立 queue?」
**A**: 「對, 每對 link pair (9 × 9 = 81) 各自一個 event list。大部分 list 是空的 (那對 link 全程不相交), 只少數幾對真的有 event。」

### Q4: 「AABB(t) 每 waypoint 重算還是 cached?」
**A**: 「每 waypoint 重算, 因為手臂位置隨 t 變。但每次算只要 forward kinematics + capsule endpoint → AABB, 是 O(9 link) 的簡單計算, 便宜。」

### Q5: 「掃描式有沒有可能漏 event?」
**A**: 「理論上有可能 — 兩個 waypoint 之間發生「開始又結束」的短暫 event。但實務上路徑點間隔 20-50 ms, 手臂在此時間內移動遠小於 AABB 半徑 (8 公分), **沒漏過**。就算漏了, FCL 精算是 ground truth, 只影響效率不影響正確性。」

### Q6: 「你為什麼不做 Voronoi walk (Kim 1998 原版)?」
**A**: 「Voronoi walk 是為 rigid body 設計的, 我的 domain 是 articulated multi-arm, 每支手臂有 9 個 link + kinematic chain 約束, Voronoi region 結構完全不同。用 AABB overlap 是更適配 multi-arm 的 attribute。」

### Q7: 「T1 為什麼不算 KDS?」
**A**: 「T1 是**靜態 swept-volume AABB**, 一次算完不隨時間變, 沒 event queue、沒 failure time、沒 update rules。但**它極便宜, 早期擋掉 32% pair**, 讓 T2/T3 專注在剩下 68%。所以論文寫「3-Tier Cascade with 2 KDS event queues (T2, T3) + 1 static prefilter (T1)」」

### Q8: 「你 Phase A 完了下一步?」
**A**: 「接下來 5 週做 **Phase B — dynamic replan POC**, 回應老師 8/5 第三個 feedback。目標是簡化 benchmark 展示 event 連鎖處理, 進一步完整 KDS 精神。」

---

## ⏱️ 講的時候 pacing 建議

| Slide | 時間 | 內容重點 |
|---|:-:|---|
| 1 封面 | 30 秒 | 快速帶過, 說明對應哪個 feedback |
| 2 架構 | 1-2 分 | 3 層 T1/T2/T3 快速講清楚 |
| 3 對照表 | 2-3 分 | ⭐ 核心, 一個一個講 6 元素 |
| 4 Disclaim | 2-3 分 | ⭐ 救命 slide, 3 個 box 逐一講 |
| 5 差異化 | 1-2 分 | vs USQ / VAMP-MR / pure KDS |
| Q&A | 2-3 分 | 準備好 8 個 defense 問題 |
| **總計** | **8-12 分** | |

---

## 🎬 講的**風格 tips**

1. **少念 slide 上的字** — 用自己話講, 老師才會覺得你懂
2. **每頁開始說「這頁在幹嘛」** — 給老師 context
3. **每頁結束用一句話 transition** — 帶到下一頁
4. **遇到英文詞先講中文再括號英文** — 例如「掃描式 (sampled scan)」而不是直接 "sampled scan"
5. **核心數字念出來** — 「88% 的 pair 被擋掉」比 slide 上寫 "88%" 更有 impact
6. **Disclaim 那頁**特別放慢, 語氣**主動不是防守** — 「這是務實選擇, 不是弱點」而不是「我知道我 sampled 不夠純」

---

## 📝 一句話總結 (若時間爆掉只剩 30 秒)

> **「我 T2 T3 是真 KDS, T1 是輔助 prefilter。唯一偏離是掃描式而非解方程式, 這是務實選擇因為手臂 kinematics 沒 closed-form 解。論文寫 KDS-inspired with sampled event detection, 主動 disclaim 保住 KDS 論述根基。」**
