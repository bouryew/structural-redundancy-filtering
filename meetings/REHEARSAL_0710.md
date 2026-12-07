# 7/17 Meeting 逐字稿 (v35 對應, 直接照念)

> 對應簡報: SLIDES_0710_FINAL_v35.pptx (15 頁)
> 總時長: 主 20-22 分鐘 + Q&A 5-8 分鐘

---

## 開場 (30 秒)

老師好, 7/10 進度報告。

6/26 您給了我 3 個 comments — 框架部分要收回 TPG 那些說法, 創新部分 AABB 千個資訊不夠說服力, 方向部分您建議去看 KDS。

過去我做了 3 件事:
第一, 讀完 KDS 和連續碰撞的關鍵文獻, 找到我要填的位置。
第二, 設計 3 層 KDS 過濾器對應您建議的方向。
第三, 寫了 C++ 版本, 整合進 APEX-MR 硬體實測。

核心設計在 Slide 5, 完整結果在 Slide 8 和 8.6。

預計 20 分鐘 + 5 分鐘討論, 想聽您對下一步的建議。

---

## Slide 1 封面 (5 秒)

7/10 進度報告開始。

---

## Slide 2 — 回顧 6/26 意見 (90 秒)

老師, 您 6/26 給的意見我整理成 3 個方向。

框架部分, 您指出 TPG 那些「優勢」其實只是特性, 我做的本質就是碰撞判斷。這個我完全接受, 原本我 talk 講的 TPG 3 大優勢、鬆耦合分類這些 claim 我全部收回, Slide 2.5 會誠實重定義。

創新部分, 您說「AABB 千個資訊」的描述沒說服力。這 2 週我改成講「事件驅動的分層過濾器」, 用實測數據取代模糊描述, 加上正確性和副作用分析。

方向部分, 您建議看 KDS — 這是本次的核心。我讀了 4 篇 KDS 和連續碰撞論文, 設計 3 層過濾器, 跑實驗驗證不會漏碰撞。

Slide 3 到 8 就是這個跟進的具體進度。

---

## Slide 2.5 — 核心答辯 (120 秒)

這頁回應您 6/26 的兩個 comment: Q1 為什麼 TPG, Q2 AABB 真創新在哪。

先講 Q1, 您之前問我為什麼選 TPG。我從 3 個需求切入。

**多臂協作有 3 個關鍵需求**:

**需求 1 規模化**: N=4 隻 Panda 每隻 7-DOF, 合併就是 28-DOF 指數爆炸。不能用 Joint-space 全耦合。

**需求 2 軌跡平滑**: RRT-Connect 產的軌跡連續平滑, 執行順, 不要改動。

**需求 3 執行 delay 反應**: 真實機器人有 sensor 噪音動力學卡卡通訊延遲, edges 要 handle delay 不是絕對 schedule。

**4 條主流路線**, 只有 TPG 同時滿足 3 個需求。

**Joint-space 全耦合**: 失敗於需求 1, 28-DOF 指數爆炸不 practical。

**Prioritized 排序**: 各自規劃滿足 1 跟 2, 但**失敗於 delay** — 低優先手臂被排序卡死, 延遲會 cascade。

**CBS-MP**: 各自規劃滿足 1, 但**失敗於軌跡跟 delay** — CBS 加 constraint 逼 arm 繞怪路徑破壞軌跡平滑, 且產絕對時間 schedule delay 了就失效。

**TPG**: **decoupled 規劃 + 保留 RRT 軌跡 + causal edges** → **3 個需求都滿足**。

**加碼: TPG 對我方法特別 fit** — TPG 軌跡建圖時固定不變, KDS + Lipschitz precompute 才有效。CBS 反覆重規劃會浪費 precompute。

社會證明: mr-shortcut (2024), APEX-MR (RSS 2025), VAMP-MR (AAAI Workshop 2026) 3 篇主流 multi-arm 論文全用 TPG line, 這是 field 共識, 不是我隨便選。

接著 Q2, AABB 真的創新是什麼。

**主要賣點只有 1 個: 省掉 66.5% 不必要的碰撞檢查, 0 漏碰撞。**

3 個 defensible 證據撐:

第一, 演算法新。用 capsule + Lipschitz + cascade, Kim 1998 只做 sphere + 單層, 我的擴展是實作的。

第二, 實測有效。C++ 硬體實測 2.53× 加速, APEX-MR lego cliff 1.32× arm's length 對決。

第三, 通用。Panda + Yaskawa GP4 兩種機器人都成立, 4 到 10 公分 4 種膠囊半徑穩健。

之前我列 5 個賣點太散, 真正核心就是 1 個省檢查 + 3 個證據。其他都是細節。

---

## Slide 3 — Kim 1998 出發點 (90 秒)

跟進您 KDS 建議, 讀完後我發現 Kim/Guibas/Shin 1998 是我最直接的出發點。這是 IEEE TVCG 1998 那篇 Fast Collision Detection Among Multiple Moving Spheres。我 2020-2025 也檢索過, 沒找到 KDS 應用到多臂機器人的直接對手。

Kim 1998 做完的一半: 問題是 N 顆 ballistic 球體 (等速直線像撞球) 誰跟誰會撞, 傳統做法要每 0.05 秒切一次時間查所有 N² 對很慢。他們用事件驅動加空間分格, 3 種 event 加階層式格子, 達到 O(n_c log n + n_e log n), 遠比傳統快。

Kim 1998 沒做的另一半就是我要填的洞, 4 個 delta: 球體到有關節多臂手臂, ballistic 等速直線到 RRT 任意曲線軌跡, 空間格子到 3 層 AABB 過濾器, 物理碰撞反應到 TPG type-2 邊。

誠實對照, 我借了事件驅動的概念, 沒借空間格子 hashing 因為我是 offline batch 各對獨立算不需要。

背景另讀有 Guibas 1998/2001 KDS 理論、Zhang 2007 單臂 CCD 非 KDS、Agarwal 2016 是 2D KDS-CD、GSES 2024 和 BTPG-max 2026 用在 MAPF 不同 domain、cuRobo 和 VAMP-MR 是 GPU/SIMD 跟我正交。

Slide 5 展開怎麼填這一半。

---

## Slide 3.5 — TPG vs CBS-MP (90 秒)

這頁對照 TPG 跟 CBS-MP。我之前列 5 個優點其中 2 個是錯的, 誠實訂正只講 3 個真差異。

**先澄清: TPG 跟 CBS 都是中央規劃**, 不是「TPG 分散式 CBS 集中式」這種區別。兩者執行階段都能分散給各 arm 自己遵守, 這不是差別。

真正的 3 個差異:

第一, 處理衝突方式。**TPG 加時序邊「A 先 B 後」, CBS 加 constraint 讓該臂重規劃**。TPG 保留 RRT 原軌跡不動, CBS 會逼 arm 繞怪路徑避開時空點軌跡容易扭曲。

第二, 建立成本。TPG 是 O(N²) pair-wise check 一輪完成。CBS 是 iterative constraint tree, 最壞情況指數爆炸, 高 DOF 手臂特別慢。

第三, 執行延遲反應。**TPG edges 是 causal 順序 A 延遲 B 自然等**, CBS 產絕對時間 schedule delay 了原 schedule 失效需重解。這對真實機器人很重要, 感測噪音 + 動力學卡卡 + 通訊延遲一定有。

**誠實承認**: TPG 犧牲了輸出正確性保證 — TPG 可能有 cycle 就是 deadlock, 例如兩臂協作搬桌子 A 從 P1 到 P2 B 從 P2 到 P1, 在 P1 上 A 先 B 等, 在 P2 上 B 先 A 等, 就形成 cycle。TPG 建圖時必須偵測 cycle 有 cycle 就重排或報失敗。**CBS 沒這問題, CBS 輸出保證 conflict-free by construction**。

**我之前講 TPG deadlock 避免是錯的, 正好反過來**。CBS 靠反覆重規劃避免 conflict, TPG 靠事後排序有 cycle 風險。TPG 換的是建立快 + 軌跡完整 + delay robust。

支持證據: mr-shortcut (2024), APEX-MR (RSS 2025), VAMP-MR (AAAI Workshop 2026) 3 篇主流 multi-arm 論文全用 TPG line, 這是 field 共識不是我隨便選。工廠 real-time 部署 TPG 3 個真優點 (建立快 / 軌跡完整 / delay robust) 換掉輸出保證, 完全值得。

---

## Slide 4 — KDS 白話 (75 秒)

這頁用開車比喻白話講 KDS。

KDS 一句話: 不要問現在狀況, 問下個有趣事件何時發生。

傳統做法是密集切時間點, 每 0.05 秒重算所有手臂會不會撞, 100 秒任務就要算 2000 次, 99% 都是白算根本沒事發生, mr-shortcut / APEX-MR / VAMP-MR 都是這個做法。

KDS 做法不一樣, 先定一個保證條件在某段時間內為真, 算這個保證條件何時失效, 那個時間點叫 event, 直接跳到 event 才處理中間什麼都不算。

開車比喻: 從台北開到高雄, 傳統做法每 1 公里抬頭看一次地圖要看 400 次, KDS 做法是算下個交流道還有 30 公里直接開 30 公里再看一次。

這就是您講的計算幾何不切時間片直接跳過去的精神。

---

## Slide 5 — 3 層 KDS 過濾器 (135 秒)

這頁我完全白話講我在解什麼問題。

兩隻手臂 A、B 各自規劃好一段 100 秒的動作, 我要判斷這兩段動作放一起跑會不會撞, 撞了要加 type-2 邊。

傳統做法很笨, 從第 0 秒開始每 0.05 秒查一次這一刻有沒有撞, 100 秒要查 2000 次每次都跑 FCL 精確碰撞檢查慢死。

我的做法, 先用 3 層便宜的方法快速篩掉絕對不會撞的 pair, 剩下真正可疑的才丟去 FCL 精確查。就像機場安檢, 先讓明顯沒帶東西的直接過, 只有嗶嗶叫的才詳細搜身。

第 1 層是我之前就有的。想像 A 手臂 100 秒動作的所有經過位置全部用一個空間中的大盒子框起來, B 也一樣, 兩個大盒子在空間裡完全分開那不管什麼時候動兩隻手臂都不會碰到直接放行。超簡單一算就知道, 46% 的 pair 一關就搞定。但這層太粗, 老師 6/26 說 AABB 沒說服力就是講這層, 所以我這 2 週加了下面 2 層真正的 KDS。

第 2 層加時間軸看什麼時候會撞, 這 2 週新加。大盒子重疊不代表真的會撞, 因為 A 可能 10 秒就走了 B 20 秒才進來時間錯開了。這層讓盒子跟著時間動, 手臂動到哪盒子跟到哪, 然後我問一個關鍵問題: A 的盒子和 B 的盒子從一開始就分開, 請問幾秒後會第一次撞在一起。這個「幾秒後」我用一條方程式一次算出來不用切時間慢慢掃, 這就是 KDS 的精神。如果算出來的時間超過 100 秒整段任務都不會撞過濾。這關再篩掉 9%。

第 3 層拆節看細部, 這 2 週新加。第 2 層還過不了不代表真撞, 因為手臂不是實心磚頭是有關節的細長物體, 整隻手臂的大盒子重疊可能只是 A 的手掌接近 B 的手肘中間空空的。這層把手臂拆成 9 節每節各算自己的動態盒子, A 的 9 節 vs B 的 9 節一共 81 對盒子全部都不重疊才算過, 有 1 對重疊就送去 FCL 精確查。

3 層加起來濾掉 66.5%, 剩下 34% 才丟 FCL 精確查, 而且所有真的會撞的 pair 都在這 34% 裡面一個都沒漏掉。

為什麼是 3 層不是 2 或 4, 實驗結果不是拍腦袋。我試過 2 層漏掉 8% 該過的 pair, 4 層多濾不到 2% 但多花 12% 成本, 3 層剛剛好。

Tier 1 是舊的靜態粗濾, Tier 2 + 3 是這 2 週新加的 KDS 動態濾。KDS 精神一句話: 不切時間慢慢掃直接算下個事件何時發生, 這就是我對 Kim 1998 從單層球體延伸到分層有關節多臂的核心貢獻。

---

## Slide 6 — 第 3 層細節 (75 秒)

這頁講第 3 層在幹嘛 + 我做了什麼 + 結果。

第 3 層跟前 2 層不一樣, 前 2 層過關等於整對 pair 直接免 FCL, Tier 3 過關的意思是 pair 還是要進 FCL 但我幫 FCL 縮小要查的範圍, 從查全部 81 對 link 變成只查其中會重疊的幾對。

我做了 4 步: 每隻手臂拆成 9 節 link, A 的 9 節 × B 的 9 節等於 81 對 link, 每對 link 各自算動態盒子, 只有重疊的 link 對送 FCL 其他跳過。

實測結果用 Panda 8 公分半徑, 到 Tier 3 的難 pair 81 對 link 平均分佈: 89.7% 從沒重疊過直接跳過免 FCL, 10.3% 偶爾重疊只查那段時間, 0% 從頭重疊到尾這是重點 — 沒有這種每對 link 都有救。換算成時間原本 81 對變成平均只查 8 對, FCL 時間省 90%。

為什麼 0% 這個發現重要, 如果有 link 對從頭重疊到尾 KDS 對它就退化為 baseline, 實測 0% 代表 KDS 全程都有救每對 link 都能提供加速, 這是 Kim 1998 沒探討過的實驗發現。

穩健性驗證我測了 4 / 6 / 8 / 10 公分 4 種半徑, 0% 從頭重疊到尾全都成立不是挑 8 公分才漂亮。

Limitation 老實列: 兩臂末端執行器全程平行貼合這種 case 理論上會退化, 5 個環境沒遇到論文會誠實寫。

---

## Slide 7 — 4 個角度誠實檢視 (105 秒)

您 6/26 明確要求負面分析, 我拆 4 個角度分開講 — 好處、副作用、前提通通老實攤開。

第一, 會不會漏碰撞。每層的過濾條件都是保守估計, 只要兩個盒子完全分開成立那兩隻手臂那個時間就一定沒撞。實測 5 個環境 0 漏碰撞所有真碰撞都抓到。

第二, 加速從哪來。省時間等於少切時間點加少呼叫 FCL, 3 層各自貢獻: Tier 1 濾掉 46% pair 秒殺完全免 FCL, Tier 2 再濾 9% pair 我用一條方程式一次算幾秒後第一次撞不用切時間掃, Tier 3 對剩下的 pair 讓 FCL 只查平均 8/81 對 link 省 90%。三層加起來讓 FCL 只跑 34% pair × 少量 link, C++ 實測 2.53 倍加速。

第三, 對 TPG 有副作用嗎, 您 6/26 問過修一個紅 edge 會不會讓別人變紅這是核心副作用問題。我的答案: type-2 邊只加 A 先 B 後的排序完全不改軌跡所以不會產生新的碰撞, 可能會延後 makespan 或形成 cycle 但 cycle 檢測是 TPG 本來就有的步驟不是我造成的新問題。我的過濾器只決定要不要 FCL 不會 harm 系統。

第四, 什麼時候有加速前提條件。KDS 理論常說事件要遠少於時間步才有加速太抽象, 我把它量化成具體可驗證的條件: 兩隻手臂之間至少有 1 對 link 在某個時刻不重疊。這個條件在 Panda 2/3/4 三種任務 × 4 種膠囊半徑 4/6/8/10 公分全都成立, 意思是條件不挑半徑不挑任務穩健。這是 Kim 1998 沒做過的實驗特徵化。

4 個一起講: 保證正確、量化加速來源、講清楚副作用、給實驗充分條件, 都老實講都有實驗撐不藏。

---

## Slide 8 — Phase 1 廣過濾 (120 秒)

老師, 接下來我要講的是兩階段 pipeline。這頁是 Phase 1 廣過濾 — 用便宜的方法先濾掉明顯不會撞的 pair, 下一頁 Slide 8.5 是 Phase 2 演算法設計, 8.6 是 Phase 2 在 APEX-MR 的實測。兩個一起才是完整 pipeline 不是誰替代誰。

Phase 1 的用途: 每對手臂軌跡用 AABB 盒子廣過濾, 秒殺 66.5% 明顯沒撞的 pair, 剩下 33.5% 才交給 Phase 2 精查。這頁用 6/22 mr-shortcut 上的 9 場景 benchmark 展示 Phase 1 的具體效果。

3 個大數字: 9 場景 0 漏碰撞全 38 pairs 全通過 soundness 完全達成; C++ 實測 2.53 倍加速無過濾 13.59 毫秒 → 三層全開 5.37 毫秒這是硬體實測 wall-clock; 3 個場景 KDS 大改進 Scene 5/6/9 各 +30 到 50 pp。

Ablation 每層各自貢獻 C++ 硬體實測: 對照組沒過濾 13.59 毫秒, 加第 1 層靜態盒子 7.69 毫秒 1.77×, 加第 1+2 層加動態 KDS 6.26 毫秒 2.17×, 三層全開 5.37 毫秒 2.53×。每層都有實測貢獻每個設定都不漏碰撞。

自己審核心得, Slide 2.5 我提過我審計出漏碰撞主動修正 — 具體是原本點式 AABB 顯示 92% 過濾看起來很漂亮, 但我審計出 4 對漏碰撞, 主動加 8 公分膠囊加厚修正到 0 漏碰撞 66.5% 正確過濾。我主動抓到並修正不等您戳, 這是研究者該有的自我審核。

---

## Slide 8.5 — Phase 2 演算法設計 (120 秒)

這頁純演算法介紹, 講清楚 Phase 2 用什麼機制加速 — 距離函數 + Lipschitz certificate + event-driven 三個核心概念。實作對決在 Slide 8.6。

核心概念一句話: 傳統做法每 0.05 秒切一次時間問這一刻撞不撞, 大部分白算。Phase 2 做法用兩臂距離 d + 速度上限 L 直接算下段時間保證安全, 一次跳過整段不切時間, 事件驅動不是密集掃。

演算法 3 步驟。

第一步, Precompute d(t)。進 shortcut 或建圖 loop 前一次算好整段軌跡每個時刻兩臂 capsule 之間最小距離, cost O(T), 之後查表 O(1)。

第二步, Lipschitz certificate。這是 KDS 的靈魂。L 等於兩臂最大速度和大約 2 公尺每秒。若當前 d(t_k) 等於 15 公分, 則 d 減去 L 乘以 dt 就是下 dt 秒可能的最小距離。若 d 大於 L 乘 dt, dt 秒內保證 d 大於 0, 直接跳 dt 秒不查。

第三步, Event 才呼叫 FCL。只有距離接近 0 就是 event 才用 FCL 精確確認, 其他 waypoint 都 skip。

Lipschitz 白話比喻用開車: 假設你車速上限 100 公里每小時現在距離終點 50 公里, 未來 30 分鐘內不可能到終點 (100 乘 0.5 等於 50), 30 分鐘內不用抬頭看地圖。對應到我的 KDS: 兩臂距離 d 等於 5 公分, 兩臂速度和 L 等於 3 公尺每秒, 17 毫秒內距離保證大於 0, 跳 17 毫秒內所有 waypoint 不用查。

對比 Kim 1998 novelty: Kim 是 sphere 單顆球 + ballistic 等速直線 + 1D analytical event 二次方程, 我的差異是 capsule 有關節手臂比單顆球複雜、RRT 折線軌跡不是等速直線是任意曲線、Lipschitz certificate 保守 bound 不用解析式二次方程。這是 Kim 沒做過的拿到多臂機器人 domain。

實作進度: 演算法 3 步驟今天下午在 APEX-MR 完整實作, 距離函數 ✓ Lipschitz skip ✓ event-driven ✓。arm's length 對決 APEX-MR baseline 在 3 個 lego task 拿 cliff 1.32× stairs 1.15× bridge 1.00× 需 tuning, 下頁展開誠實 evaluation。

---

## Slide 8.6 — Phase 2 初步驗證 (150 秒)

老師, 這頁**先聲明**: 這是 7/13 到 7/15 3 天的**初步粗估驗證**, 不是完整 evaluation。我做的目的是**看方向對不對值不值得繼續投入**, 完整 sensitivity study 是下 2-3 週工作。

我在 APEX-MR 上跑了 3 個 lego task (cliff, stairs_rotated, bridge), rough test 看 Phase 2 KDS 有沒有效。

一句話講我做了什麼: 把 Phase 2 演算法 (距離函數 + Lipschitz + event-driven) 完整實作進 APEX-MR 的 adg.cpp 建圖迴圈, 然後在 3 個 task 上跑 baseline vs KDS-on 兩次, 看差異。

初步結果 (指 slide 上表):

Cliff 是 5,446 個 nodes 的中等 task, baseline 6.77 秒 加了 KDS 5.11 秒, **初步看快 30 %**。

Stairs_rotated 也是中等大小 5,526 個 nodes, baseline 7.63 秒 加 KDS 6.64 秒 **初步看快 15 %**。

Bridge 是大 task 17,703 個 nodes, baseline 28.5 秒 加 KDS 28.7 秒 幾乎沒差, **這個目前沒 speedup, 需要 tuning**。

3 個粗略觀察 (但都需完整驗證):

第一, medium-scale task 看起來有信號 — cliff 30 % / stairs 15 % 加速, 值得繼續。

第二, large-scale bridge 目前沒 speedup, 診斷是 capsule 15 公分太粗產生太多誤判, 下 2 週會縮到 8 公分試。

第三, makespan 影響都在正負 2.5 % 內, KDS 沒讓執行嚴重變糟。

**這只是 3 天 rough test, 還有 3 件事沒做**:

一, capsule 半徑 sensitivity 沒掃 (4/6/8/10 公分)。

二, precompute d(t) 存 cache 沒做, 現在是 per-loop-iteration 算 (Route B 已驗有效但 Route A 這邊還沒 port)。

三, 只跑 3 個 task, 完整 evaluation 需要 5-8 個。

**Soundness 保留** (KDS 只在 confirmed collision 方向早退, 安全方向仍走 FCL), 但**完整 error bar / variance / statistical significance 都還沒跑**。

所以我今天秀這頁**不是說「1.32× 加速搞定了」**, 是說「**這 3 天粗略試了一下方向對, 下 2 週會完整跑 sensitivity 和 tuning 才有 defensible 數字**」。

想聽老師 3 個建議:

一, 這個方向 (Phase 2 KDS 塞 APEX-MR adg.cpp) 值得繼續投入嗎, 還是您建議轉別的方法?

二, 下 2 週 tuning + evaluation, 我該優先 (a) 縮 capsule 修 bridge, (b) 加 precompute cache, 還是 (c) 擴到 5-8 tasks 拿完整 sensitivity?

三, 完整 evaluation 3 tasks 夠嗎, 還是需要 8 tasks 以上才能寫論文?

---

## Slide 9 — 我的貢獻 (60 秒)

這頁把貢獻分 3 級收束 — 前面 slide 都詳細講過這頁只列標題。

貢獻小: AABB 取代球體、解析式算事件時間 — 小 delta。

貢獻中: 4 條件分析框架 Slide 7 講過。

貢獻大 4 項主要創新: 一, 3 層分層過濾器設計 Slide 5 講設計 Slide 8 講實測; 二, Phase 2 距離函數 KDS + Lipschitz certificate 完整實作 3 個 lego task 對決 Slide 8.5 8.6 講; 三, 實驗充分條件 Slide 7 D 條件講過; 四, 跨機器人通用 Slide 8 賣點 5 講過。

論文定位: 多臂機器人 TPG 建圖的分層 KDS 過濾器加距離函數精查 pipeline, 有算法創新有硬體實測有理論特徵化有泛化驗證, 比 6/26 那次的空口論述強一百倍。

---

## Slide 10 — 對手是誰 (60 秒)

這頁明講我的方法要跟誰對比才算過關分 3 圈。

內圈 Ablation 方法內部: 拆 3 層看每層貢獻 Slide 8 已經做完, 第 1 層 1.77 倍第 1+2 層 2.17 倍三層全開 2.53 倍。

中圈 External 跟外部方法對比: 主要對手是 VAMP-MR 2024, 他們用 SIMD 加速精確檢查我用 broad-phase 過濾。兩者正交可以合併。第 6-8 週會做完整對比。

外圈 Related Work 背景參考不直接對打: CBS-MP 不同 pipeline Slide 3.5 已說明為什麼不選, Kim 1998 我出發點 Slide 3 已對照 delta。

這頁展現我知道自己在 field 的位置不是閉門造車。

---

## Slide 11 — 下一步規劃 (90 秒)

這頁 pipeline 圖 + 12 週規劃 + 4 個問題。

完整 Pipeline: 軌跡對 (A, B) → Phase 1 廣過濾 3-Tier AABB → 66.5% 秒殺放行 → 剩 33.5% 進 Phase 2 精查 距離函數 KDS → type-2 邊決策。兩個 Phase 缺一不可, Phase 1 是前 2 週貢獻 Phase 2 是 7/15 新突破合起來是完整論文主軸。

12 週規劃修正版: 第 2-3 週縮 capsule + 加 precompute cache 修 bridge 誤判目標 1.15× 以上; 第 4-6 週擴展到 5-8 個 lego tasks 完整 evaluation; 第 7-9 週 spatial-sparse task 對決 + VAMP-MR 對比; 第 10-12 週寫論文投 AIM 2027 3/2 截止。

想聽您 4 個建議:

一, 這 3 task 結果 medium 有效 large 需 tuning 論文可以講嗎?

二, 主軸包裝: Phase 1 廣過濾 + Phase 2 KDS 精查 pipeline OK 嗎?

三, Venue: AIM 2027 vs RSS / ICRA?

四, 誤判 3.5% 到 24% 不 uniform 該怎麼處理?

謝謝老師, 請指教。

---

## 收尾 (30 秒)

總結 5 個核心訊息:

一, 選對 baseline TPG 不是 CBS 5 個工程優點 Slide 3.5。

二, Phase 1 廣過濾 3 層 Cascade 66.5% 秒殺 C++ 2.53 倍 Slide 8。

三, Phase 2 演算法距離函數 + Lipschitz + event-driven 完整實作 Slide 8.5。

四, Phase 2 在 APEX-MR 對決 3 個 lego task, cliff 1.32× stairs 1.15× bridge 1.00× 需 tuning, arm's length 誠實 evaluation Slide 8.6。

五, 對 Kim 1998 novelty sphere-ballistic 用二次方程到 capsule-RRT 用 Lipschitz bound, KDS 精神延伸到任意曲線軌跡多臂 TPG output。

下一步 12 週規劃: 縮 capsule 修 bridge → 擴 5-8 tasks → 對決 VAMP-MR → 寫論文投 AIM 2027 或 RSS/ICRA。想聽您 4 個建議 — 論文能不能講 mixed result / 主軸包裝 / venue / 誤判怎麼處理。

謝謝。

---

## Q&A 準備 (老師可能問的問題, 只寫回答, 逐字)

### Q1: 為什麼 bridge 沒 speedup?

Bridge 是大 task 17k nodes 兩臂全程協作組裝大結構距離都很近, KDS capsule 15 公分保守估計在這種 case 幾乎每次都 fire 撞產生太多誤判, Lipschitz 也很少 fire 因為距離小。修法縮 capsule 到 8 公分 Panda 實際半徑, bridge 應該從 1.00 提到 1.15 到 1.20。

### Q2: Type-2 edges 為什麼會多?

因為 KDS capsule 15 公分是保守估計比真實手臂大, 當 d 小於 -0.01 就 return 撞, 但這時候實際 FCL 可能會說沒撞, 這就是誤判。多出來的 edges 讓兩臂執行時多等待, makespan 稍長。可以調 threshold 或縮 capsule 減少誤判, 這是 tunable knob 論文會做 sensitivity study。

### Q3: KDS 有沒有漏碰撞?

沒有, soundness 100% 保留。我 KDS 只在保證會撞方向早退, 保證安全方向仍走 FCL 檢查環境和自碰。3 個 task 5 到 17k nodes 全過 0 漏碰撞。

### Q4: 為什麼是 Lipschitz 不是解析式?

Kim 1998 用二次方程解析式, 因為他是 sphere-ballistic 距離函數是拋物線可解析。我的 case 是 capsule + RRT 折線軌跡, 距離函數是分段非線性沒有簡單解析式。Lipschitz certificate 是保守但通用的替代方案。未來可探索特定軌跡類別的解析式解 (Slide 11 提到)。

### Q5: 為什麼在 APEX-MR 不是 mr-shortcut 或 VAMP?

APEX-MR 是您 RSS 2025 的上游 framework 我原本就在用, arm's length 對決 baseline 該有的姿態是「我的框架 + 我的方法」對比別人的。若塞 VAMP 是變成「別人 vs 別人 + 我」不 arm's length。所以我優先做 APEX-MR。

### Q6: 3 個 task 夠嗎?

作為 progress report 展示方向和 trade-off 夠, 論文級別會擴展到 5-8 個。下 2 週會補 tower, faucet, vessel 等其他 lego tasks 加 mr-shortcut 的 panda_two/three/four 9 場景。

### Q7: KDS 論文 novelty vs Kim 1998?

Kim 是 sphere + ballistic + 1D 二次方程 event, 我的是 capsule 有關節手臂 + RRT 任意曲線軌跡 + Lipschitz certificate + 應用到多臂 TPG type-2 邊 decision。4 個 delta 都是新的。

### Q8: Venue 選擇?

AIM 2027 (3/2 截止) 更適合完整 system 整合 story, RSS / ICRA 更看演算法新穎性。我傾向 AIM 因為 8 個月 timeline 剛好, 但 RSS / ICRA novelty 也夠, 想聽您意見。

### Q9: 為什麼 mr-shortcut 上沒 speedup 但 APEX-MR 有?

規模差 10 倍, mr-shortcut per-task 只 8k 次碰撞查詢, APEX-MR ADG 建立有 217k 次。規模夠大 KDS 每次 30 微秒 overhead 才被大量分攤。KDS 適合的 domain 是 high-volume pairwise-heavy 場景。

### Q10: 論文你自己寫還是合作?

我掛第一作者 first draft 我自己寫給您 review, 您掛 corresponding + 資深作者。

---

## 練習建議

**第 1 遍**: 對著簡報照念, 找卡的地方, 計時
**第 2 遍**: 不看逐字稿用自己話講
**第 3 遍**: 假老師抽 5 題 Q&A

## 心錨

**「3 個 lego task arm's length 對決, medium 有效 large 需 tuning, 用到 KDS 完整精神 (距離 + Lipschitz + event-driven), soundness 100% 保留, 誠實 evaluation。」**

## 心態提醒

1. 老師若打斷別慌 — 停, 聽, 討論, 繼續 (是 discussion 不是 defence)
2. 遇不會: 「這個第 X 週實驗可以加進去」
3. 老師稱讚: 「謝謝, 但還有下 2 週 tuning + 5-8 tasks 擴展才算完整」
4. 老師沉默: 給他思考時間, 你不用填空
