# 9/18 Meeting 逐字講稿

**Deck**: 0918.pdf (9 頁, 白版) + 開場口述 (無 slide) + 收尾口述
**目標時間**: 12-14 分鐘
**風格**: 自然口語, 專有名詞保留 (FCL / AABB / TPG / ADG / Panda / xArm / GP4 / Kim 1998 / LEGO / mr-shortcut / APEX-MR / VAMP-MR / Jacobian / mesh)

---

## 開場 (30 秒, 無 slide)

老師好, 今天我報告的是**多手臂碰撞檢查的結構性冗餘過濾器**.

先講一下這次的重新框架 — 我上次報告是講「照 KDS 六個元素設計三層架構」, 老師您點出 KDS 的精華是解析式加動態, 我做的是抽樣式, 不太像. 所以這次我把 KDS 命名拋開, 直接講**結構冗餘 + 三層漸進式過濾**. Kim 1998 只在論文的 Related Work 短提, 不當主軸.

老師想聽的根本問題是: 為什麼 TPG-based 多手臂碰撞檢查有那麼多不必要的比較? 我的答案是 — **有三個結構冗餘, 我三層過濾各對應一個**. 這才是真正的貢獻.

---

## P1 (2 分鐘) · TPG-based 多手臂 CD 有 3 個結構冗餘

這頁是核心洞察.

**冗餘一, 空間**: 兩支手臂整段軌跡掃過的 AABB 若不相交, 什麼時候都不可能撞. 一次靜態檢查就能整對手臂 skip 掉.

**冗餘二, 時間**: 就算掃過的體積有重疊, 手臂 AABB 在**時間軸上**的重疊通常只在很短的窗口. 實測不到 20% 執行時間才有重疊. 只要在窗口內呼叫 FCL 就夠了.

**冗餘三, 幾何**: 就算兩支手臂的 AABB 有重疊, 拆開來看 81 對關節裡大部分還是分離的. 每個關節只佔手臂 AABB 的一小塊. 只有真的靠近的那幾對關節需要 FCL.

現有的 TPG-based framework — APEX-MR, mr-shortcut, VAMP-MR — 都沒明確處理這三個冗餘, 所以有大量冗餘 FCL 呼叫.

---

## P2 (1.5 分鐘) · 3-Tier Cascade

我的架構是**三層過濾, 各解決一個冗餘, 從粗到細**:

**Tier 1 解決空間冗餘** — Static Swept-Volume AABB. 整段軌跡一次算, 擋掉掃過空間不相交的手臂對.

**Tier 2 解決時間冗餘** — 手臂級 Time-varying AABB. 追蹤兩支手臂 AABB 在什麼時間段重疊, 擋掉時間錯開的部分.

**Tier 3 解決幾何冗餘** — 每對關節各自的 Time-varying AABB. 81 對關節各自維持事件序列, 精準抓出「哪對關節真的靠近」.

這是漸進式的 — 大部分手臂對在 Tier 1 或 2 就被擋掉, Tier 3 只處理少數真正需要精細檢查的.

---

## P3 (1.5 分鐘) · 量化冗餘 1 (Tier 1) — mr-shortcut

先看 Tier 1 空間冗餘在 mr-shortcut 的實測. 6 個環境, 各跑 30 條軌跡:

- panda_two — 兩支 Panda, T1 擋 3.3%. 手臂少所以幾乎都進到 T2 T3.
- panda_two_rod — 兩支手臂共拿一根 rod, 空間耦合很緊, T1 擋 0%. 這是 T1 失效的極端例子.
- dual_gp4 — 兩支 Motoman GP4, T1 擋 10%. 跨手臂類型的驗證.
- panda_three — 三支手臂, T1 擋 8.9%.
- panda_four — 四支手臂, T1 擋 41.1%.
- panda_four_bins — 另一組四手臂 setup, T1 擋 44.4%.

規律很清楚 — **手臂數量越多, T1 擋掉的比例越高**. 兩支手臂空間容易重疊, 四支手臂各做各的, T1 就發揮作用.

---

## P4 (1.5 分鐘) · 量化冗餘 1 (Tier 1) — APEX-MR

同樣 Tier 1, 換到 APEX-MR 的 LEGO 任務. 這裡是 **activity 級** — 每個抓放動作段各自算 swept-volume.

11 個 LEGO 任務, T1 擋掉的比例從 22% 到 45%, **平均 31%**. 就算只有兩支 xArm 7, activity 天然分工, T1 也擋掉三成的比較.

底部三句總結:
- 手臂級 T1 在 mr-shortcut, 看整體 setup 分散度, 兩手臂 0-10%, 四手臂 41-44%
- Activity 級 T1 在 APEX-MR LEGO, 看動作段之間的天然分工, 就算兩手臂也擋 22-45%
- **T1 對不同粒度的分離都有效**, 涵蓋三種手臂類型 — Panda 7-DoF, Motoman GP4, xArm 7 全都驗證

---

## P5 (1 分鐘) · 量化冗餘 2 (Tier 2 activity 級) — LEGO

Tier 2 時間冗餘的量化. 這裡看**每次檢查裡平均有幾個 AABB 重疊事件**. 理論上界是 2W (W 是路徑點數):

- cliff: 上界 16.5, 實測 1.53, 少 11 倍
- stairs_rotated: 上界 19, 實測 1.8, 少 11 倍
- bridge: 上界 15.9, 實測 1.33, 少 12 倍
- vessel: 上界 26.8, 實測 3.11, 少 9 倍 (稍密但仍稀疏)

10 個 LEGO 任務平均 — 上界大約 18, 實測 1.8, **少 10 倍**. 意思是 **Tier 2 擋掉 90% 的冗餘時段**, AABB 重疊只發生在很短的窗口內.

---

## P6 (1 分鐘) · 量化冗餘 2 (Tier 2 arm-pair 級) — mr-shortcut

同樣是 Tier 2, 換到 mr-shortcut, 這裡是 **arm-pair 級** — 整條 trajectory 上兩支手臂的 AABB 重疊事件:

- panda_two: K 大約 16.3, 上界 120, 少 7 倍
- panda_three: K 大約 23.8, 上界 120, 少 5 倍
- panda_four: K 大約 7.7, 上界 120, 少 15 倍

底部三句對照:
- Activity 級 T2 在 LEGO, K 大約 1.8, 少 10 倍
- Arm-pair 級 T2 在 mr-shortcut, K 從 7.7 到 23.8, 少 5-15 倍
- **不同粒度 T2 都很稀疏**, 包圍盒重疊只在很短時段

尺度差異 — activity 級每段短 (50 個路徑點左右), arm-pair 級是整條 trajectory (100-200 個路徑點).

---

## P7 (1.5 分鐘) · 量化冗餘 3 (Tier 3) — LEGO

Tier 3 幾何冗餘. 拆到 81 對關節 (9 個 link 對 9 個 link), 理論上界是 162W:

- cliff: 上界 2005, 實測 7.25, **少 277 倍**
- stairs_rotated: 上界 2612, 實測 9.04, 少 289 倍
- vessel: 上界 2201, 實測 6.97, 少 316 倍
- rss: 上界 2651, 實測 7.31, 少 362 倍 (只有 end-effector 那幾對關節才近)

10 個任務平均, 上界大約 2500, 實測大約 8, **少 300 倍**. 幾何冗餘非常顯著 — 81 對關節裡大部分在整段軌跡都是分離的, 只有末端執行器那幾對真的需要 FCL.

---

## P8 (2 分鐘) · 為什麼減 FCL 呼叫 = 減總執行時間

這頁把「少 FCL 呼叫」跟「快 wall-clock」連起來. 三步邏輯:

**第一步 — FCL 每次呼叫很貴**: 每次 FCL 精細碰撞檢查平均 98.58 微秒 (cliff 實測). 為什麼慢? 因為要比對兩支手臂 mesh 的三角形. 每次呼叫都是重活, **少一次就直接省 100 微秒**.

**第二步 — FCL 呼叫次數很多**: cliff 任務若沒有過濾器, 977,000 次. 有我三層過濾器, 只剩 219,274 次, **減 78%**. 少 78% 呼叫乘每次 100 微秒, 若單線程直接省 76 秒 FCL 時間.

**第三步 — FCL 佔 ADG 建構 wall-clock 幾乎 100%**: FCL 累計 21.6 秒 (跨執行緒), 除以平行 5 倍等於 4.4 秒 wall-clock, **這就是整個 ADG 建構時間**. 意思是 T1 T2 T3 檢查本身幾乎不耗時, FCL 是唯一瓶頸.

**結論 — FCL 又貴又多又主導 wall-clock, 少呼叫就直接是少總時間**. cliff 實測 3.86 倍加速就是這樣來的.

---

## P9 (1.5 分鐘) · Novelty 總結

我的貢獻分四點:

**一, 結構洞察** (Structural insight) — 首次量化 TPG-based 多手臂 CD 的三個結構冗餘. 之前沒人明確拆這三個結構性 property.

**二, 系統設計** (System design) — 三層過濾各對應一個冗餘, 漸進式從粗到細.

**三, 廣泛實測驗證** (Empirical validation) — 三種手臂類型 (Panda 7-DoF, Motoman GP4 6-DoF, xArm 7), 17 個 environment (6 個 mr-shortcut + 11 個 APEX-MR LEGO) 全部驗證.

**四, 框架通用** (Framework-agnostic) — 三個結構冗餘是 TPG-based CD 的通用性質, 已經在 APEX-MR, mr-shortcut, VAMP-MR 三個 baseline 上驗證.

底線 — **不是「加一個過濾器減少比較」, 是「結構洞察 + 系統設計 + 廣泛實測驗證」**.

---

## 收尾 (30 秒)

以上是我這兩週的進度. 拋開 KDS 命名之後主軸更清楚, 對齊三層過濾各解決一個冗餘的敘事. 想聽老師意見, 特別是 Novelty 這四點的定位是否夠強, 還有下一步 Phase B 要做的方向. 謝謝老師.

---

## 附錄 · 可能追問的 Q&A 備答

**Q1: 你 sample 之間會不會漏檢?**
> 目前用路徑點抽樣加 0.08 公尺膨脹當保險, 正確性靠膨脹量撐. 沒推 Jacobian 上界那種嚴格的解析式. 這是未來要延伸的方向 — 用 Jacobian 推每個連桿的球體掃描上界, 取代抽樣加膨脹, 給嚴格的正確性證明.

**Q2: 場景變了 (物體移位) 你 filter 還能用嗎?**
> 目前是規劃時算好, 執行中不改, 是離線規劃的情境. 未來延伸方向是**場景變時只重算被影響的 AABB, 不重跑整個規劃**. 這才對齊 Kim 1998 動態更新的精神. 這是 filter 內部的動態化, 不是換題目做 dynamic replan.

**Q3: 老師 8/5 講的 dynamic 呢? Phase B 做什麼?**
> 老師講的 dynamic 我有想過幾種可能, 若是「filter 動態化」我可以延伸 (答 Q2). 若是「執行途中重規劃軌跡」那是另一個獨立題目, 不在我這個 filter 的範圍內. 想跟老師確認方向.

**Q4: 3.86x 是 cliff 一個任務, 其他任務呢?**
> Cliff 是完整 pipeline 從 planning 到 ADG 建構的 wall-clock 加速, 我先完整驗證這個. 其他 10 個 LEGO 任務目前有 FCL 呼叫次數的減少 (P8 表格 78% 減量規模都類似), wall-clock 對比是下週補. VAMP-MR 那邊 Route C 有 +29% pooled 的加速.

**Q5: dual_gp4 T1 只擋 10%, 是不是 filter 對 6-DoF 手臂效果差?**
> 不是 6-DoF 效果差, 是 dual_gp4 這個 setup 兩支手臂空間本來就重疊高. 手臂類型 (Panda 7-DoF vs GP4 6-DoF) 對 T1 影響小, 主要是**setup 分散度**. 4-arm setup 都是 40% 以上, 兩支手臂就要看 setup.

**Q6: 你的方法跟 VAMP-MR 的 SIMD 加速有什麼差別?**
> VAMP-MR 是硬體加速 (SIMD 148 倍), 我是純演算法 broad-phase filter. 兩個正交, 可以疊加. Route C 我把 filter 接到 VAMP-MR 上面, 又拿到 +29% 的 pooled 加速, 證明 filter 對 SIMD 加速過的 pipeline 也有效.

**Q7: KDS 你到底 borrow 什麼?**
> 概念上 borrow「用 kinetic AABB 追蹤時變重疊事件」, Kim 1998 是球體我改用 AABB 加抽樣. 但我做的**不是 KDS**, 是結構冗餘過濾器. Kim 1998 只在論文 §2 Related Work 給一句 credit, 不當主軸.
