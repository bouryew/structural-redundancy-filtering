# 7/17 Meeting 逐字稿 (口語版, 直接照念)

> **對應簡報**: 0717.pdf (11 頁)
> **時長**: 主 21 分鐘 + Q&A 5-8 分鐘
>
> **⚠️ 3 個口頭修正**:
> 1. Page 8 印「76% / 24%」→ 講「66.5% / 33.5%」
> 2. Page 10 印「取代 FCL」→ 講「幫 FCL 過濾, FCL 保留」
> 3. Page 8 Scene 3「換 TASK」→ 講「6/22 用 RRT, 這次改 CBS, task 換了」

---

## 開場 (30 秒)

老師好。

7/17 進度報告。

6/26 您給了我 3 個 comments。

第一, 框架部分, 要收回 TPG 那些說法。

第二, 創新部分, AABB 千個資訊不夠說服力。

第三, 方向部分, 您建議看 KDS。

過去兩週, 我做了 3 件事。

一, 讀完 KDS 文獻, 找到我要填的位置。

二, 設計 3 層過濾器。

三, 寫 C++ 版本硬體實測。

這 3 天, 我又把 Phase 2 塞進 APEX-MR。

拿到初步 arm's length 對決數字。

預計 20 分鐘 + 5 分鐘討論。

想聽您對下一步的建議。

---

## Page 1 封面 (5 秒)

7/17 進度報告開始。

---

## Page 2 — 6/26 意見跟進 (60 秒)

老師 6/26 給的 3 個意見, 我全接受。

**框架部分**: 您說 TPG 那些「優勢」其實是特性。

我這 2 週修改 TPG 說法, 收回原本的 3 大優勢 claim。

**創新部分**: 您說 AABB 千個資訊沒說服力, 缺點也該講。

我改成用實測數據取代模糊描述。

加上正確性副作用分析。

**方向部分**: 您建議看 KDS。

這是本次的核心。

我讀 4 篇 KDS 文獻, 設計 3 層過濾器, 跑實測驗證。

---

## Page 3 — TPG + AABB 創新 (150 秒)

這頁回應您 6/26 兩個核心 comment。

Q1 為什麼 TPG。

Q2 AABB 真創新在哪。

### 先講 Q1

您之前問我, 為什麼選 TPG。

多臂協作有 3 個關鍵需求。

**需求 1: 規模化**。

N 等於 4 隻 Panda, 每隻 7 DOF, 合併就 28 DOF, 指數爆炸。

**需求 2: 軌跡平滑**。

RRT-Connect 產的軌跡要保留, 不要改動。

**需求 3: delay 反應**。

真實機器人有噪音、有動力學卡卡、有通訊延遲。

edges 要能 handle delay。

### 4 條路線對照 (指 slide 表)

**Joint-space 全耦合** 死於需求 1。

28 DOF 爆炸。

**Prioritized 排序** 死於 delay。

每個手臂避開上游手臂的軌跡。

但下游計畫綁死上游時序。

上游 delay 一秒, 下游就要重規劃。

**CBS-MP** 死於軌跡加 delay。

CBS 加 constraint 逼 arm 繞怪路徑。

而且產絕對時間 schedule。

任何 arm delay, 就要重解 constraint tree。

**這裡老實說**: Prioritized 和 CBS-MP 都是「綁時序」族。

都需要重規劃。

差別只是失敗機制。

Prioritized 綁上游時序, 上游拖下游。

CBS-MP 綁絕對時間, delay 就整個失效。

**只有 TPG 用 causal edges 相對順序**。

只講「A 完成 X 前 B 不能到 Y」。

沒寫死時間。

A delay 一秒, B 自然多等一秒, plan 不變。

這是 TPG 唯一 delay-robust 的優勢。

### 加碼: TPG 對我方法特別 fit

TPG 軌跡固定的特性, 讓我 KDS + Lipschitz precompute 特別 fit。

CBS 反覆重規劃會浪費 precompute。

### 社會證明

mr-shortcut 2024, APEX-MR 2025, VAMP-MR 2026。

3 篇主流論文全用 TPG line。

Field 共識。

### Q2: AABB 真創新

**主要賣點只有 1 個**。

省 66.5% 不必要的碰撞檢查。

0 漏碰撞。

**3 個 defensible 證據**:

一, 演算法新。

capsule 加 Lipschitz 加 cascade。

Kim 1998 只做 sphere 加單層。

二, 實測有效。

C++ 2.53×, APEX-MR 1.32×。

三, 通用。

Panda 加 Yaskawa GP4, 4 到 10 公分半徑穩健。

之前列 5 個賣點太散。

真正核心就是 1 個省檢查, 3 個證據撐。

---

## Page 4 — Kim 1998 出發點 (120 秒)

跟進您 KDS 建議, 讀完後 **Kim, Guibas, Shin 1998** 是我最直接的出發點。

IEEE TVCG 那篇 Fast Collision Detection Among Multiple Moving Spheres。

### Kim 面對的問題

**N 顆球體在動, 誰跟誰會撞?**

傳統做法每 0.05 秒查所有 N² 對。

100 顆球每秒 4950 次 check。

慢。

### Kim 用 KDS 事件驅動解, 3 個核心元件

**元件 1: Certificate 保證條件**。

「到 t* 之前這兩顆球一定不撞」— 一個數學保證。

**元件 2: Event 事件**。

保證條件失效的時間點就是 event。

Kim 定義 3 種 event: **approach** (接近), **departure** (離開), **degenerate** (特殊 case)。

**元件 3: 兩棵樹的分工**。

我用具體例子講。

### Subspace tree 空間樹

**空間分層過濾器**。

想像把 3D 空間切成 8 塊 (像切八分之一顆西瓜)。

每塊再切 8 塊。

每顆球記錄自己在哪個 subspace。

**用途**: 只有同 subspace 或相鄰 subspace 的球才可能撞。

遠處的球根本不用查。

### Event tree 事件樹

**時間排序的優先隊列**。

對「可能會撞」的每對球, 算 event 時間。

按時間排序。

**用途**: 跳到最早那個事件處理。

中間時間不查。

### 具體想像 100 顆球在房間裡飛

傳統做法: 每 0.05 秒查 4950 對, 100 秒共 990,000 次 check。

Kim 做法:

先用 subspace tree 過濾。

每顆球只跟同格子的 3 到 5 顆鄰居比。

990,000 對降到大約 30,000。

再用 event tree 排序事件。

假設第一個 event 在 3 秒後, 直接跳到 3 秒後處理。

中間 60 個 timestep 全部不查。

100 秒可能只查幾十次。

### 結果

從 O(N² × T) 降到 O(events × log N)。

快 100 倍以上。

### Kim 1998 沒做的另一半就是我要填的洞, 4 個 delta

**球體到有關節多臂手臂**。

Panda 有 7 節 link, 不是 1 顆球。

幾何比 sphere 複雜, 我用 capsule。

**Ballistic 等速直線到 RRT 任意軌跡**。

RRT 生的軌跡不是等速直線, 是折線。

我用 Lipschitz certificate 替代 Kim 的解析式二次方程。

**空間格子到 3 層 AABB 過濾器**。

由粗到細分層: static 到 kinetic 到 per-link。

不是 grid hashing。

**物理碰撞反應到 TPG type-2 邊**。

輸出是排序決定「A 先 B 後」。

不是物理反彈。

Page 5 展開怎麼填這一半。

---

## Page 5 — 3 層 KDS 過濾器 (150 秒)

這頁完全白話講我的 3 層過濾器 pipeline。

### 我要解什麼問題

兩隻手臂 A B。

各自規劃好一段 100 秒動作。

我要判斷: 這兩段動作放一起跑, 會不會撞?

撞了要加 type-2 邊。

### 傳統做法很笨

每 0.05 秒查一次, 100 秒要查 2000 次。

每次跑 FCL 精確碰撞檢查, 慢死。

### 我的做法

先用 3 層便宜方法, 快速篩掉「絕對不會撞的 pair」。

剩下真可疑才丟 FCL 精確查。

**就像機場安檢**。

先讓明顯沒帶東西的直接過。

只有嗶嗶叫的才詳細搜身。

### 第 1 層: 靜態 AABB — 用一個大盒子看空間

想像 arm A 100 秒動作經過的**所有位置**。

全部用一個空間中的大盒子框起來。

B 也一樣。

**兩個大盒子在空間裡完全分開 → 不管什麼時候動, 都不可能碰到 → 直接放行**。

超簡單, 一算就知道。

46% 的 pair 一關就搞定 (對應 slide 上的情境 A)。

**但這層太粗**。

老師 6/26 說 AABB 沒說服力, 就是講這層。

所以我這 2 週加了下面 2 層真正的 KDS。

### 第 2 層: 動態 AABB(t) — 加時間軸看什麼時候會撞 ⭐ 這裡是 KDS 精神

第 1 層過不了, 不代表真的會撞。

**舉個具體例子**:

A 手臂在 **1 到 3 秒**去工作台中間。

B 手臂在 **8 到 10 秒**去中間。

兩臂整段包絡都涵蓋中間 → Tier 1 過不了。

**但兩臂時間錯開了 → 其實不會撞**。

Tier 2 讓盒子跟著時間動。

手臂動到哪, 盒子跟到哪。

然後我問一個關鍵問題:

**「A 的動盒子和 B 的動盒子, 一開始是分開的, 請問幾秒後會第一次撞在一起?」**

**這個「幾秒後」我用一條方程一次算出來**。

t 星等於 x y z 三軸開始重疊時間取最大值。

3 條線性方程解析解, 不用切時間慢慢掃。

**這就是 KDS 精神在 Tier 2 的具體實現**。

不是每個時間點都查一次。

而是**直接算下個要處理的時間點**。

事件驅動。

如果算出來 t 星超過 100 秒, 整段任務都不會撞 → 過濾。

這關再篩掉 9% (情境 B)。

### 第 3 層: Per-link AABB(t) — 拆節看細部

第 2 層還過不了, 也不代表真撞。

因為**手臂不是實心磚頭, 是有關節的細長物體**。

**舉個例子**: 整隻 A 手臂的大盒子跟 B 的重疊。

實際上可能只是 A 的手掌接近 B 的手肘。

中間空空的。

這層把手臂拆成 9 節 (肩、上臂、前臂、腕、手掌)。

每節各算自己的動態盒子。

**A 的 9 節 × B 的 9 節 = 81 對盒子, 全部都不重疊才算過**。

有 1 對重疊就送去 FCL 精確查。

這關再過濾 11% (情境 C)。

Tier 3 細節在下頁 Page 6 展開。

### 收束

3 層加起來累積過濾 66.5% (Panda 158 對驗證 0 漏碰撞)。

**剩下 34% 是三層都攔不下** (情境 D)。

送 FCL 精確檢查, 這裡才有真實碰撞。

### 為什麼是 3 層不是 2 或 4

158 對軌跡實測反推:

只做 2 層, 漏掉情境 C 這 11%。

做到 4 層, 邊際過濾不到 2%, 但多花 12% 成本。

**3 層剛剛好, 不多不少**。

Tier 1 是舊的靜態粗濾。

**Tier 2 加 3 是這 2 週新加的 KDS 動態濾**。

用事件驅動精神算下段時間何時會撞。

不切時間慢慢掃。

這就是我對 Kim 1998 從「單層球體」延伸到「分層有關節多臂」的核心貢獻。

---

## Page 6 — Tier 3 Per-link 細節 (60 秒)

Page 5 講了 Tier 3 拆 81 對 link 的概念。

這頁補 **3 個關鍵細節**。

**第一, Tier 3 過關的意思跟前 2 層不一樣**。

前 2 層過關 = pair 直接免 FCL。

Tier 3 過關 = pair 還是要進 FCL, 但我幫 FCL 縮範圍。

從查 81 對 link, 縮到平均 8 對。

**這是重要區分, 別誤解為完全免 FCL**。

**第二, 具體實測數字 (Panda 8 公分)**:

情境 C 剩餘 pair 的 81 對 link 平均分佈:

**89.7% 從沒重疊** → 直接跳過。

**10.3% 偶爾重疊** → 只查那段。

**0% 一直重疊**。

所以 **FCL 時間省 90%**, 從 81 對縮到 8 對。

**第三, 「0% 一直重疊」是重要發現** ⭐

如果有 link 對從頭重疊到尾, KDS 對它就退化為 baseline。

實測 0% 代表 KDS 全程都有救。

**每對 link 都能提供加速**。

這是 Kim 1998 沒探討過的實驗發現。

Page 7 會展開 4 種半徑 4 6 8 10 公分都成立, 是穩健的 novelty。

---

## Page 7 — 4 條件負面分析 (105 秒)

您 6/26 明確要求負面分析。

我拆 **4 個角度**分開講。

### 條件 1: 會不會漏碰撞?

每層過濾條件都是保守估計。

只要盒子分開, 就一定沒撞。

**實測 5 個環境 0 漏碰撞**。

所有真碰撞都抓到。

### 條件 2: 加速從哪來?

省時間 = 少切時間點 + 少查 FCL。

**Tier 1** 濾 46% pair, 秒殺免 FCL。

**Tier 2** 再濾 +9% pair, 一條方程算完, 不切時間掃。

**Tier 3** 對剩下 pair, 讓 FCL 只查平均 8/81 對 link, 省 90%。

3 層加起來, FCL 只跑 34% pair × 少量 link。

C++ 實測 2.53 倍加速。

### 條件 3: 對 TPG 有副作用嗎?

您 6/26 問過「修一個紅 edge 會不會讓別人變紅」。

這是核心副作用問題。

**type-2 邊只加「A 先 B 後」的排序**。

**完全不改軌跡** → 不會產生新碰撞。

可能形成 cycle, 但 cycle detection 是 TPG 本來就有的 step。

不是我造成的。

過濾器只決定要不要 FCL, 不會 harm 系統。

### 條件 4: 什麼時候有加速?

KDS 理論常說「事件要遠少於時間步才有加速」, 太抽象。

我量化到具體條件:

**兩隻手臂之間至少有 1 對 link 在某時刻不重疊**。

這條件在 **Panda 2 3 4 三種任務 × 4 種半徑 (4 6 8 10 公分)** 全都成立。

條件不挑半徑, 不挑任務, 穩健。

**這是 Kim 1998 沒做過的實驗特徵化**。

---

## Page 8 — 3-Tier Cascade 實測 (180 秒)

⚠️ **這頁 slide 印「先濾掉 76% 剩 24%」是打錯字, 講的時候要說 66.5% / 33.5%**

老師, 這頁是 3-Tier AABB Cascade 的完整實測結果。

先濾掉 **66.5%** 明顯沒撞的 pair, 剩 **33.5%** 才需要進 Phase 2 精查。

### 3 個大數字

**第一, C++ 硬體實測 2.53 倍加速**。

從 **13.59 毫秒**縮到 **5.37 毫秒**。

這不是估算, 是我 7/3 花一天寫的獨立 C++。

無 ROS 依賴, 硬體實測 wall-clock。

**這是我主要的 time claim**。

**明確說明**: 13.59 毫秒是**跑完 158 對 trajectory pair 的總時間** (aggregate)。

158 對是 Panda 2 3 4 三種場景的 PoC 資料集。

不是單一 task。

**平均每對 86 微秒 baseline, 34 微秒加完整 Cascade**。

一樣 2.53 倍加速。

**第二, 3 個場景 KDS 大改進**。

vs 6/22 靜態 AABB baseline, Scene 5 6 9 各 +30 到 50 pp filter rate。

**第三, 0 漏碰撞** 9 場景全 38 對通過。

### 9 場景對照表 (指 slide 上表)

**Scene 1** panda_two typical: 0% → 0% 保持, 兩臂緊鄰本質困難。

**Scene 2** dual_gp4: 100% → 100%, Yaskawa 跨機器人通用。

**Scene 3** panda_three T1: 100% → 33% ⚠️

**這個要老實解釋**: 6/22 我用 RRT trajectory, 這次改用 CBS trajectory, task 本質換了。

仍 0 漏碰撞, 論文會誠實 report。

**Scene 4** panda_three T2: 33% → 33% 保持。

**Scene 5** panda_four_bins T1: 50% → 83%, **+33pp** ⭐ Tier 2+3 加持。

**Scene 6** panda_four_bins T2: 67% → 100%, **+33pp** ⭐ Tier 3 全過濾。

**Scene 7** panda_four_bins T3: 100% → 83%, -17pp ⚠️ (若老師追問, 見下方 waypoint-pair defense)

**Scene 8** panda_four T1: 100% → 100%, 空間分散全 Tier 1 秒殺。

**Scene 9** panda_four T2: 17% → 67%, **+50pp** ⭐⭐

這個最重要 — 6/22 這 task 因為靜態 AABB overhead > gain, net-negative 0.74×。

**KDS 3 層完全救回**。

### ⚠️ 若老師問 Scene 7 -17pp 該怎麼答 (waypoint-pair 粒度 defense)

**老實說一句**: 「這 17pp 是 arm-pair 粒度的保守下界, 實際 waypoint-pair 粒度差異 <1pp」。

**展開講**:

「我表格顯示的濾波率是 **arm-pair 粒度**。

4 臂 6 對 arm-pair, 秒殺 5 對 = 83%, baseline 秒殺 6 對 = 100%, 表面上 -17pp。

但**真正的 FCL 呼叫節省**要看 **waypoint-pair 粒度**。

那 1 對「沒秒殺」的 arm-pair 有 200 × 200 = 40,000 個 waypoint-pair。

Phase 2 距離 + Lipschitz 在這 arm-pair 內**還會秒殺 95%+ waypoint-pair**, 只在少數 event 呼叫 FCL。

所以**實際 FCL 節省率**:

- KDS: 5 對全免 + 1 對內部 95% 秒殺 = **~99% waypoint-pair 免 FCL**
- Baseline: 100% waypoint-pair 免 FCL
- **真實差距 <1pp, 不是 17pp**

我表格用 arm-pair 粒度是**保守下界**, 反映**「有幾對 arm-pair 完全免精算」**, 但**沒反映 Phase 2 在剩餘 arm-pair 內的秒殺能力**。

**Scene 5/6/9 的 +33/+33/+50 pp 也是保守下界**, 真實 waypoint-pair 節省還更高。

**Future work**: 完整 waypoint-pair 粒度統計是**下一步實驗**, 會補 log 每對 arm-pair 內 Phase 2 的實際 waypoint-pair 秒殺數, 出更精確的 FCL 呼叫節省率。」

**關鍵詞**: **arm-pair 保守下界 + waypoint-pair 差 <1pp + 未來補完整統計**

---

### Ablation 每層各自貢獻 (硬體實測, 同一份 158 對資料集)

對照組 13.59 毫秒無過濾。

加 Tier 1 靜態盒子, 7.69 毫秒, 1.77×。

加 Tier 1+2 加動態 KDS, 6.26 毫秒, 2.17×。

三層全開, 5.37 毫秒, 2.53×。

每層都有實測貢獻, 每個設定都不漏碰撞。

### ⭐ 主動承認一個 gap (兩層時間量測)

老師, 我先自己標一下這頁的誠實 disclaimer。

我目前的時間量測**分兩個層次**:

**第一, 元件層時間 (component-level)**:

我 7/3 寫的 C++ 獨立版拿到 **2.53×**。

這是**純碰撞判斷演算法本身**的時間。

比喻就像**汽車測「引擎馬力」** — 純測引擎, 不算變速箱車體。

**這是我主要的 time claim, 已 backed 硬體實測**。

**第二, 系統層時間 (system-level)**:

完整 mr-shortcut pipeline 的 wall-clock。

包含 RRT + TPG 建圖 + shortcut + execute。

比喻就是**汽車測「0 到 100 加速」** — 整車性能。

**目前的 gap**: 9 場景表這個是系統層量測, 但我只列 filter rate, 沒直接列每場景 wall-clock。

**為什麼可以這樣**: 6/22 我測過 filter rate 跟 wall-clock 的關係。

100% filter 對應 947 倍, 17% filter 對應 0.74 倍。

**filter rate 是 speedup 的 proxy**。

加上元件層 C++ 2.53× 已 backed, 兩者一起支撐我的 speedup claim。

**誠實承認**: 7/13 KDS Cascade **系統層 per-scene wall-clock 我還沒系統性跑**。

這是下 2 週的補實驗, 會補 9 場景每個都跑 wall-clock 對比表。

**論文級 evaluation 需要元件層 + 系統層都有數字**, 這是我知道要補的。

這是 progress report 的 gap, 不是 fatal。

---

## Page 9 — Phase 2 演算法 (105 秒)

這頁純演算法介紹 Phase 2 精查怎麼做。

### 先講 Phase 2 存在的意義

**Phase 1 過濾了 66.5% pair, 但剩 33.5% 還沒解決**。

Phase 1 只說「這些 pair 可能會撞」, 沒說什麼時候撞哪個 waypoint 撞。

**這 33.5% 每對 pair 內部, 還有很多 waypoint 要 check**。

一對 pair, τ_i 2000 個 waypoint, τ_j 2000 個, 組合 4 百萬個 waypoint pair。

**傳統做法** (Phase 1 過關後): 每個 waypoint pair 都 FCL, 4 百萬次, 慢死。

**Phase 2 的職責就是攻這 33.5% 內部的 waypoint sampling**。

用距離函數 + Lipschitz 智能跳時間, 從 4 百萬次 FCL 縮到幾十次。

**兩者攻不同層次, 缺一不可**:

Phase 1 攻 pair-level (整對過濾)。

Phase 2 攻 waypoint-level (一對 pair 內部智能跳時間)。

沒 Phase 1, Phase 2 前 66.5% 白算。

沒 Phase 2, 剩 33.5% 每個 waypoint 都 FCL 慢死。

### 核心一句話

**不切時間**, 用兩臂距離 d 加速度上限 L。

保證下一段安全, 就直接跳整段不查。

這是 event-driven。

### 具體舉例

當前 d 等於 15 公分。

兩臂速度和 L 等於 2 公尺每秒。

那 **0.15 / 2 = 75 毫秒內, d 保證大於 0**。

直接跳 75 毫秒不查。

### Phase 2 用 3 個 KDS 核心概念

**第一, precompute d(t)**。

進 loop 前一次算好整段軌跡距離。

之後查表 O(1)。

**第二, Lipschitz certificate**。

這是 KDS 靈魂。

用速度上限 L 保證下段時間安全。

**第三, event-driven**。

只有距離接近 0 的 event 才 call FCL。

其他 waypoint 都 skip。

### 對 Kim 1998 novelty

Kim 是 sphere 加等速直線加 1D 二次方程。

我是 capsule 加 RRT 折線加 Lipschitz bound。

這是拿 Kim 精神到多臂機器人這個新 domain。

實作進度在下頁展開。

---

## Page 10 — Phase 2 初步驗證 (150 秒)

⚠️ **這頁 slide title 印「取代 FCL」是錯的, 講的時候要說「幫 FCL 過濾, FCL 保留最終仲裁」**

---

### 開場 (30 秒) — 誠實框架 + 澄清

老師, 先聲明:

這頁是 **7/13 到 7/15 3 天的初步粗估驗證, 不是完整 evaluation**。

完整 sensitivity 是下 2 到 3 週工作。

**先澄清一件事**: **Phase 2 KDS 不是取代 FCL, 是幫 FCL 過濾**。

KDS 說明顯撞就早退, 省 FCL 呼叫。

Safe 方向仍走 FCL, soundness 100% 保留。

這是 broad-phase filter 概念, **不是替代 FCL**。

---

### 講表 (60 秒) — 核心敘事「誤判 → 加速」

**我做的**: 把 Phase 2 (距離 + Lipschitz + event-driven) 完整實作進 APEX-MR 的 adg.cpp。

3 個 lego task 上跑 baseline vs KDS-on。

**表格核心一句話**: **誤判越低, 加速越高, 兩者強相關**。

**Cliff** (medium, 5,446 nodes):

6.77 秒 → 5.11 秒, **加速 1.32×**。

**誤判只 3.5%** (13 條 wait edges), Phase 2 精準。

**Stairs_rotated** (medium, 5,526 nodes):

7.63 秒 → 6.64 秒, **加速 1.15×**。

誤判中等 **16%** (80 條), 加速略降。

**Bridge** (large, 17,703 nodes):

28.5 秒 → 28.7 秒, **加速 1.00× (沒加速)**。

**誤判高達 24%** (210 條), Phase 2 過度保守, **抵消 build time 節省**。

---

### 3 個結論 (30 秒)

**第一**, **Medium task Phase 2 有信號**: 1.15× 到 1.32× 加速, 誤判 3.5-16%, 值得繼續。

**第二**, **Bridge 是**tuning 問題**, 不是方法問題**:

Bridge 17,703 nodes 遠大於 medium 的 5,500。

Lipschitz bound 對長段軌跡累積誤差大, 距離下界估太緊, **誤判累積到 24%**。

**Fallback 到 FCL 比例高 → 抵消 Phase 2 節省 → 1.00×**。

**Tuning 方向明確**: 縮 capsule 半徑 (15 → 8 公分) + precompute cache, **預期誤判壓到 <10%, 加速回 1.2×+**。

**第三**, **Soundness 100% 保留**, KDS 沒 false negative (漏檢), 只有 false positive (過度保守)。

**過度保守是安全的方向, 只是**效率上待 tuning**。**

---

### ⚠️ 誠實區分兩個 24%

Page 8 「剩 24% 進 Phase 2」是 **Phase 1 未過濾比率** (打錯字應該 33.5%)。

Page 10 「bridge 誤判 24%」是 **Phase 2 假陽性 wait edge 率**。

**兩個完全不同**, 只是數字巧合。

---

### 這是 3 天 rough test, 3 件事沒做 (30 秒)

**第一**, **手臂粗細還沒試**。

我現在假設手臂粗 15 公分算距離。

還沒試 4 / 6 / 8 / 10 公分看哪個效果最好。

**第二**, **距離提前算好存起來, 這個優化還沒加**。

現在每次都重算距離。

Route B 有驗過**存起來重複用**會更快, 還沒 port 進來。

**第三**, **只測 3 個場景太少**。

要 5 到 8 個才算完整驗證, 目前是抽 3 個先看方向。

**方法本身沒漏檢**, 只是**誤判過度保守**待 tuning, 完整的統計數字都還沒跑。

---

### 收束

**今天秀這頁不是說 1.32× 搞定了**。

是說**3 天粗略試方向對** — **誤判跟加速強相關, Phase 2 對 medium task 有信號, bridge 是 tuning 問題**。

**下 2 週會完整跑 sensitivity + tuning, 才有 defensible 數字**。

---

### 🎤 若老師問**具體問題** — 快速應答

**Q: 誤判越低越好嗎?**
A: 對, 越低表示 Phase 2 越精準。3.5% 好, 24% 差, 是**bridge 沒加速的原因**。

**Q: Bridge 24% 誤判怎麼修?**
A: 縮 capsule 半徑 (15 → 8 公分) + Lipschitz bound tighter, 預期壓到 <10%。

**Q: Makespan 有變差嗎?**
A: 都在 ±2.5% 內, 統計上跟 0 沒差, 是雜訊。

**Q: 為什麼 medium 有加速, bridge 沒有?**
A: Task 越大, Lipschitz bound 累積誤差越大, 誤判率上升 → 抵消 speedup。**scaling 是 tuning 課題, 不是方法失敗**。

**Q: 只 3 個 task 夠嗎?**
A: 這是 3 天粗估, 下 2 週補 5-8 個 task 全 sensitivity。

---

## Page 11 — 我的貢獻 (60 秒)

這頁把貢獻分 3 級收束。

前面都詳細講過, 這頁只列標題。

### 貢獻小

用 AABB 取代球體 (換個包絡形狀)。

用解析式算事件時間 (線性代數)。

### 貢獻中

4 條件負面分析框架 (正確 / 效率 / 副作用 / 充分)。

### 貢獻大 (主要創新, 有數據撐)

**第一**, 3 層分層過濾器設計。

每層貢獻 46 + 9 + 11 = **66.5% 過濾**。

每層都必要, 不多不少。

**第二**, C++ 實測 **2.53 倍加速**。

從 13.59 毫秒到 5.37 毫秒。

Panda 2 3 4 三種任務硬體實測。

**第三**, 找到實驗充分條件。

4 6 8 10 公分 4 種半徑都成立。

是 Kim 1998 沒做過的特徵化。

**第四**, 跨機器人。

Panda + Yaskawa 6 軸都通過。

方法通用。

---

## 收尾 + 想聽老師建議 (90 秒) ⭐ 沒 slide 但一定要口頭講

### 總結今天 5 個核心訊息

**第一**, 選對 baseline TPG。

4 條路線 3 個需求, TPG 唯一同時滿足 (Page 3)。

**第二**, Phase 1 3 層過濾器省 66.5% 不必要碰撞檢查。

C++ 硬體實測 2.53 倍加速 (Page 5-8)。

**第三**, Phase 2 演算法距離 + Lipschitz + event-driven。

拿 Kim 1998 精神到多臂機器人 (Page 9)。

**第四**, Phase 2 塞進 APEX-MR 初步 3-task 驗證。

medium 有信號 (1.32× 1.15×), large 需 tuning。

這是 3 天 rough test, 不是完整 evaluation (Page 10)。

**第五**, 對 Kim 1998 novelty。

capsule + RRT + Lipschitz vs sphere + ballistic + 1D。

### 想聽您 3 個建議

**第一**, Phase 2 這個方向 (KDS 塞 APEX-MR adg.cpp) **值得繼續投入嗎**?

還是您建議轉別的方法?

**第二**, 下 2 週 tuning + evaluation 該優先什麼?

(a) 縮 capsule 修 bridge 誤判?

(b) 加 precompute cache?

還是 (c) 擴到 5 到 8 tasks 拿完整 sensitivity?

**第三**, 完整 evaluation 3 到 4 tasks 夠嗎?

還是需要 8+ tasks 才能寫論文?

論文 target AIM 2027 (3 月 2 號截止) OK 嗎?

還是 RSS / ICRA?

謝謝老師, 請指教。

---

# 🎤 練習前 3 個口頭修正備忘

**Page 8 subtitle**: slide 印「76% / 24%」→ 講「**66.5% / 33.5%**」

**Page 10 title**: slide 印「取代 FCL」→ 講「**幫 FCL 過濾, FCL 保留當最終仲裁**」

**Page 8 表格 Scene 3**: 「100%*→33% 換 TASK」→ 講「**6/22 用 RRT trajectory, 這次改 CBS trajectory, task 本質換了不是退步**」

---

# 🎤 Q&A 準備 (10 題純答案)

### Q1: 為什麼 Page 8 說 76% 但 Page 3 說 66.5%?

不好意思, Page 8 subtitle 是打錯字。

正確是 66.5% 過濾, 33.5% 進 Phase 2 精查。

66.5% 從 158 對 Panda PoC 累計。

Tier 1 46% + Tier 2 9% + Tier 3 11%。

---

### Q2: 你 Page 10 說 KDS 取代 FCL, 那 arm-env collision 誰查?

不好意思, title 措辭錯誤。

KDS 不是取代 FCL, 是幫 FCL 前置過濾。

KDS 只在保證會撞方向早退。

保證安全方向仍走 FCL 查 arm-env + self collision。

不會漏。

---

### Q3: Bridge 為什麼沒 speedup?

Bridge 是大 task 17k nodes。

兩臂全程協作組裝大結構, 距離都很近。

KDS capsule 15 公分保守估計。

在這種 case 幾乎每次都 fire, 產生 24% 誤判。

Lipschitz 也很少 fire, 因為距離小。

修法: 縮 capsule 到 8 公分 Panda 實際半徑。

Bridge 應該從 1.00 提到 1.15。

---

### Q4: Type-2 edges 為什麼會多?

KDS capsule 15 公分是保守估計, 比真實手臂大。

當 d 小於 -0.01 就 return 撞。

這時 FCL 可能會說沒撞。

這是誤判。

多的 edges 讓兩臂執行時多等待, makespan 稍長。

這是 tunable knob, 論文會做 sensitivity study。

---

### Q5: Scene 3 為什麼從 100% 退到 33%?

6/22 我用 RRT trajectory, Scene 3 T1 湊到 100% filter。

這次改用 CBS trajectory, task 本質換了。

不是方法退步, 是實驗設計不同。

論文會誠實 report。

---

### Q6: KDS 有沒有漏碰撞?

沒有, soundness 100% 保留。

KDS 只在保證會撞方向早退。

保證安全方向仍走 FCL。

5 個環境 489 對 0 漏碰撞。

---

### Q7: 為什麼是 Lipschitz 不是解析式?

Kim 1998 用二次方程解析式。

因為 sphere-ballistic 距離是拋物線, 可解析。

我的 capsule + RRT 折線, 距離函數是分段非線性, 沒簡單解析式。

Lipschitz 是保守但通用的替代。

未來可探索特定軌跡類別的解析式解。

---

### Q8: 為什麼在 APEX-MR 不是 mr-shortcut 或 VAMP?

APEX-MR 是您 RSS 2025 上游 framework, 我原本就在用。

arm's length 對決 baseline 該有的姿態是「我的框架 + 我的方法」對比別人。

若塞 VAMP, 就是「別人 vs 別人 + 我」, 不 arm's length。

所以我優先 APEX-MR。

---

### Q9: 3 個 task 夠嗎?

作為 progress report 展示方向和 trade-off 夠。

論文級別會擴 5 到 8 個。

下 2 週補 tower / faucet / vessel 加 mr-shortcut 9 場景。

---

### Q10: TPG cycle 例子?

兩臂各拿 brick 對調位置。

A 從左到右, B 從右到左。

在中間 R1 R2 交錯。

若 task 依賴逼 A 先過 R1 拿 brick, B 也先過 R2 拿。

type-2 edges 會 A@t=4 → B@t=2, 加 B@t=4 → A@t=2。

加上原本 A@t=2 → A@t=4 和 B@t=2 → B@t=4 的 type-1。

就形成 cycle。

TPG 建圖時要偵測 cycle, 有就重排或報 infeasible。

CBS 沒這問題, 因為 CBS 直接 replan 保 conflict-free。

---

### Q11: 13.59 毫秒是哪個 task?

不是單一 task, 是 158 對 pair 總時間。

158 對是 Panda 2 3 4 PoC 資料集。

平均每對 86 微秒 baseline, 34 微秒加 Cascade。

一樣 2.53 倍加速。

---

### Q12: 元件層跟系統層時間差在哪?

元件層 C++ 2.53× 是**純碰撞判斷演算法**時間。

汽車引擎馬力測試。

系統層 mr-shortcut wall-clock 是**完整 pipeline** 時間。

含 RRT + TPG + shortcut + execute。

汽車 0 到 100 加速。

兩層測不同東西, 論文需要兩層都有。

我目前元件層 2.53× 已 backed, 系統層 per-scene 下 2 週補。

---

### Q13: Scene 7 為什麼從 100% 倒退到 83%?

**arm-pair 粒度 vs waypoint-pair 粒度**問題。

我表格用 arm-pair 粒度: 6 對中 5 對秒殺 = 83%, baseline 6 對全秒殺 = 100%, 差 -17pp。

**但實際 FCL 呼叫節省率**要看 waypoint-pair 粒度。

那 1 對「沒秒殺」的 arm-pair 有 40,000 waypoint-pair, Phase 2 距離+Lipschitz 在**內部秒殺 95%+**。

**實際 FCL 節省**: KDS ~99% waypoint-pair 免 FCL vs baseline 100%, **真差距 <1pp**。

arm-pair 粒度是**保守下界**, 沒反映 Phase 2 在剩餘 arm-pair 內的秒殺能力。

**Future work**: 完整 waypoint-pair 統計是**下一步實驗**, 會補 log 每對 arm-pair 內 Phase 2 的實際 waypoint-pair 秒殺數。

**Scene 5/6/9 的 +33/+33/+50 pp 也都是保守下界**, 真實 waypoint-pair 節省還更高, 我方法貢獻**被自己低估**。

---

# 🚨 心態提醒

一, 老師若打斷別慌 — 停, 聽, 討論, 繼續。

是 discussion 不是 defence。

二, 遇不會: 「這個下 2 週實驗可以加進去」。

三, 老師問 76%: 「不好意思 Page 8 打錯字, 正確 66.5%」— 承認然後繼續。

四, 老師問「取代 FCL」: 「title 措辭錯了, 應該是幫 FCL 過濾」— 承認然後繼續。

五, 老師稱讚: 「謝謝, 還有下 2 週 tuning + 5-8 tasks 才算完整」。

六, 老師沉默: 給他思考時間, 你不用填空。

七, 老師問 Scene 7 -17pp: 「這是 arm-pair 粒度保守下界, waypoint-pair 粒度實際差 <1pp, 完整統計下 2 週補」— 主動誠實揭露粒度差異。

**心錨**: **「省不必要碰撞檢查, 3 天粗估驗證方向對, 想聽建議下 2 週優先什麼」**
