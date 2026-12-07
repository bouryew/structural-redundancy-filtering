# 8/7 進度報告 — 逐字稿 (對應 0807 (8).pdf 最終版)

**總時長**: ~20 分鐘 + Q&A 10 分鐘
**風格**: 自然口語, 不晶晶體, 專有名詞才用英文
**核心 story**: 純演算法 broad-phase, 不靠硬體追近 SIMD SOTA

---

## Slide 1: 封面 (30 秒)

老師好, 今天報告 KDS 這 3 週的進度。這是接續 7/17 那次 feedback 之後的新結果, 主要 4 個核心實驗, 加 2 個補充, 也把 KDS 拿去跟目前 SOTA VAMP-MR 直接對決。等一下會依序講 6 個 result slide。

---

## Slide 2: 實驗設置 (2 分鐘)

先講設置。我這次實驗用**三個框架**做對比:

第一個是 **mr-shortcut**, Huang 2024 那篇, 是最單純的 multi-arm framework, baseline 就是純 FCL 一個一個 check, 完全沒有 broad-phase, 也沒 thread 平行。

第二個是 **APEX-MR**, Kwon 2025 RSS 那篇的 LEGO 組裝框架, 我主要在這個上面加 KDS。它 baseline 是 MoveIt + FCL, 有開 16 threads, 但 **thread 只是把 per-check 平行做, 不算 broad-phase filter**。

第三個是 **VAMP-MR**, Huang 2026 IROS 那篇, 目前的 SOTA。它用 **CPU SIMD 硬體向量化**, 一次 check 8 個 configuration。**它 paper 明確講他們拋棄 broad-phase**, 全靠硬體暴力算。

**這三個框架都沒 broad-phase**, 這就是我補的空缺 — 前人都在優化 per-check (用 thread 或 SIMD), 沒人做 multi-arm TPG 的 broad-phase pruning, KDS 是**第一個演算法級的 filter**。

所以 baseline 定義就是這三個框架各自原版行為, **每個 pair 每個 waypoint 都做一次 FCL 碰撞檢查, 沒過濾**。

---

## Slide 3: 我做的 6 個實驗 (1 分鐘)

這頁快速走一下待會會看到什麼。

**主要 4 種對比**:
- 第一種**內部**: APEX-MR baseline 對比 APEX-MR + KDS, 純 in-framework 加速
- 第二種**拆解**: APEX-MR 裡面 T1 / T2 / T3 三層分開看貢獻
- 第三種**對決**: APEX + KDS 對比 VAMP-MR, 跨框架 SOTA 對決
- 第四種**疊加**: 把 KDS 加進 VAMP-MR, 讓 SOTA 自己更快, 我叫 Route C

再加 **2 個補充實驗**:
- Phase 2 Distance-KDS Lipschitz bound 的額外加速
- Capsule 半徑 sensitivity 找 sweet spot

---

## Slide 4: KDS Event Queue 內容 (1.5 分鐘, 回應 7/17 feedback #1)

這頁是回應上次老師 feedback。老師上次問「KDS 的 event queue 到底是什麼」, 我這次澄清。

Kim 1998 那篇 KDS 嚴格定義是「**event-driven, time-varying data structure**」, 所以嚴格說:

- **Tier 1 是 static swept-volume AABB**, 整段軌跡的 bounding box 一次算完, 判空間交集, **這其實不是真 KDS, 是 static prefilter**。但它便宜, 一次幫我 pass 掉大部分 pair, 所以留在 pipeline 最前面。

- **Tier 2 才是真 KDS 主力**, 存的是 kinetic AABB(t), 就是 AABB 隨時間變化的 overlap 起訖時間點。時間到了才 trigger event, 動態 check。

- **Tier 3 是 per-link 版的 KDS**, 每個 link pair (9 link × 9 link = 81 pair) 都各自維護一個 event queue, **更細粒度**, 但也更貴。

論文寫法我改成「**3-Tier Cascade with 2 KDS event queues (T2, T3) + 1 static prefilter (T1)**」, 這樣不會濫用 KDS 定義。

---

## Slide 5: 結果 1 — APEX-MR + KDS 快 3.86× (2 分鐘)

第一個結果, **APEX-MR 純 in-framework 加速**。

對比 baseline (無 filter) 對比 +KDS 3-Tier, **11 個 LEGO tasks 全跑**。測的是**完整 pipeline wall-clock**, 包含 CBS planning、TPG 建構、shortcut, 從頭到尾都算。

**10 個小 task 合計從 453 秒變 117 秒, 平均 3.86 倍加速**。最強是 cliff 4.95 倍, guitar 4.56 倍。

**Killer 例子是 big_chair** — baseline **直接 timeout, 15 分鐘跑不完**, 加 KDS 之後 **3 分 40 秒完成**。這不是「快多少倍」的問題, **是從跑不完變可行**, 這是 KDS scaling 的貢獻, 大 task 上特別明顯。

右邊表格每個 task 都列, 也對照 **FCL 呼叫縮減率**, 平均 73.8% 的 FCL 呼叫可以免跑。

---

## Slide 6: FCL 呼叫縮減 (2 分鐘, 回應 7/17 feedback #3+#4)

這頁是回應上次 feedback 第 3、第 4 點, 老師問「KDS 到底幫忙 skip 掉多少 pair」。

三個大數字:
- **平均縮減 73.8%** — 就是上一頁 FCL 欄的平均
- **總共 12.9M 次 FCL 呼叫省下** (17.6M → 4.7M)
- **big_chair 最狂, 88.5% 縮減**, 從 17.5M 變 2.0M

下面表格是**每個 task 的 pair-level skip rate**, T1 / T2 / T3 分開看:
- **平均 T1 skip 掉 32%**, T2 再 skip **54%** — **T2 是每個 task 都最主力**
- T3 再多 skip **2% 左右, 但每個 task 差很多**
- 合計約 88% 的 pair 可以 skip 掉不用進 FCL
- **bridge 這種大 task 合計 skip 93.3%, 最狂**

---

## Slide 7: 結果 2 — Ablation, T2 是主力 (1.5 分鐘)

這頁**拆解每一層的貢獻**。測的是 **FCL narrow-phase 執行時間**, 只算 TPG 建構裡面 FCL 花的時間。

11 個 task 各跑三個 config: **T1 only、T1+T2、T1+T2+T3**:

- **T2 是絕對主力, 平均 2.82 倍加速**。時間軸錯開的 pair 被 T2 kinetic AABB(t) event queue 早期 skip 掉, 這是 KDS 的核心 win。

- **T3 平均只 1.05 倍**, 但**特徵是「大 task 賺, 小 task 賠」**:
  - **大 task 賺**: big_chair 1.37 倍, bridge 1.17 倍, vessel 1.26 倍。這種 near-miss 密集的 task, T3 per-link 能挑出高價值 pair
  - **小 task 賠**: cliff, faucet, stairs 這種小 task, T3 反而**變慢 5 到 12%**, 因為 skip 掉的 pair 太少, event queue overhead 攤不回來

**論文論述**: 每一層都有存在必要, 但 **T3 應該做自適應開關** — 大 task 開, 小 task 關, 這是我改進方向。

---

## Slide 8: 結果 3 — 追近 SOTA + 覆蓋率大贏 (3 分鐘) ⭐

**這頁是最強的表格, 跟 SOTA 直接對決**。

**9 個 LEGO tasks 三方對比**: VAMP-MR / APEX baseline / APEX + KDS, 全部用**總 planning wall-clock**。

先講**兩個 killer number**:

### Killer 1: 追近 81% gap
- APEX 原版**平均比 VAMP 慢 12.5 倍**
- 加 KDS 之後**只慢 3.17 倍**
- **純演算法 broad-phase, 追近 SIMD 硬體 81% 的 gap**
- 這是純演算法貢獻, 沒動 CPU 硬體優化

### Killer 2: 覆蓋率 100% vs 82%

這裡我要**特別誠實講**。原本我以為 VAMP 有 4 個 task 解不了, 但這 3 週我親自把 VAMP 各種 flag 都跑過一遍, 發現實際情況是這樣:

- **bridge**: VAMP 加 `--optimize-poses` 這個 flag 就能解, planning wall-clock 4.18 秒。**所以這個 VAMP 能解, 只是要 tune**
- **stairs_rotated**: 一樣, 加 `--optimize-poses` 就能解, 2.44 秒
- **fish_high**: 試了各種 flag 組合, default、--optimize-poses、--no-optimize-brickseq, **全部 `Status: Infeasible`** — 這是 **VAMP ILP task assignment 真的解不出來**, 演算法硬限制
- **faucet**: RRT 錯誤是 `Goal pose is in collision, Colliding link: attachment_0 vs object::b3_1` — **goal state 本身就在碰撞中**, 不是 timeout, 是**演算法真限制**

所以**真正 VAMP 完全解不出的只有 2 個** (fish_high 和 faucet), APEX + KDS 這 2 個都能跑完。**覆蓋率是 100% (11/11) 對 VAMP 82% (9/11), 多解 2 個 task**。

bridge 跟 stairs 這兩行我特別註記, VAMP 那欄用的是 **planning wall-clock (adg + shortcut)**, 不是 makespan (執行時間), 這樣才**公平比**。

---

## Slide 9: 結果 4 — Route C, KDS 升級 SOTA +29% (2 分鐘) ⭐

這是**想法翻轉**。

原本 gut feeling 是「拿演算法去打 VAMP SIMD 硬體加速, 沒機會」— SIMD 太強。但反過來想: **如果我把 KDS 加進 VAMP-MR 自己**, 讓 SOTA 用我的 broad-phase, 那 SOTA 就會更快。

所以我把 KDS 整合進 VAMP-MR 的 `tpg.cpp`, 測 **9 個 arm-motion scenes**, 只算 **TPG 建構時間**:

- **8 個 scenes pooled speedup: 1.29 倍 (+29%)** — 總 baseline 490 ms 變 379 ms
- 最強是 dual_gp4 4.44 倍
- 這證明 **KDS 是 framework-agnostic 的 filter**, 可以疊加在任何 pipeline 上, **包括 SIMD 硬體加速的 SOTA**

**論文論述**: 「**我不是 VAMP 的競爭者, 我是升級者**」。合體就是新 SOTA。

---

## Slide 10: 結果 5 — Phase 2 Distance-KDS +17% (2 分鐘)

這是這 3 週最大的 unexpected win。

**Phase 2 Distance-KDS** 是用 **Lipschitz bound** 做 amortized event skip — 距離下界如果還很遠, 就直接跳過 K 個 waypoint 不用 check。

**3 個 seed 平均, 10 個 LEGO task** (big_chair 因為 30 秒 planning time 會 timeout 排除)。測 TPG 建構時間:

- **合計 125 秒變 107 秒, 平均 +17% 額外加速**, 疊在 Phase 1 3-Tier 之上
- **最強 R 兩倍** (6.8 秒 → 3.4 秒), stairs 1.43 倍, guitar 1.32 倍
- 有 2 個小 task (faucet, S) 略慢, 但**都在 standard deviation 內, 等於打平, 沒 regression**

**加乘效果: Phase 1 內部 3.86× × Phase 2 額外 1.17× = 總體 4.52 倍加速**

有趣的是, **Phase 2 內部 +17%, Route C 疊 VAMP 也 +29%**, KDS 對不同 pipeline 都能帶來邊際收益。論文可以寫「KDS filter 是 framework-agnostic 的 first-class optimization」。

---

## Slide 11: 結果 6 — Capsule 半徑 Sensitivity (1.5 分鐘)

這是**調參實驗**。KDS 過濾用 capsule 包 link, 半徑要多大是 tradeoff:

- **太小**: 過濾太狠, 可能 miss 掉近距離碰撞
- **太大**: 過濾太保守, filter 幾乎不 skip

**5 個 task × 5 個 radii (4/6/8/10/15 cm)**:

- **4-6 cm 對小 task 最快**, 因為 Tier 1 秒殺率高
- **8 cm 是安全 default**, safety margin 夠, **論文 baseline 用這個**
- **15 cm 過保守**, big_chair 直接 timeout

**論文論述**: capsule 大小有 sweet spot, 太大會 over-conservative。

---

## Slide 12: 總結 — 3 個真實贏績 (2 分鐘)

主標: **純演算法 broad-phase, 不靠硬體追近 SIMD SOTA**

VAMP 用 **CPU SIMD 硬體加速**, 我用**演算法級 broad-phase filter**, **完全不同 axis 的貢獻**, 可以並存疊加。

這 3 週的三個結果:

**1. APEX-MR + KDS = 內部 3.86× 加速, 對 VAMP-MR 追近 81% gap**
純演算法, 沒動硬體, 就追近 SIMD SOTA 這麼多。

**2. 覆蓋率 100% (11/11) 對 VAMP 82% (9/11), 多解 2 個 task**
這 2 個 task VAMP 真的解不出來 (fish_high ILP INFEASIBLE, faucet goal 撞), 我都能跑完。

**3. KDS + VAMP-MR = 1.29 倍更快 (+29%)**
KDS 是 framework-agnostic filter, 演算法可疊加在 SIMD 硬體之上, 升級 SOTA。

**這三個一起, 就是 IROS 2027 論文級的 contribution**。

---

## 🛡️ Q&A Defense 準備

### Q: 你怎麼確認 fish_high 是 VAMP 真 limit?
**A**: 試了三種 flag 組合: default、`--optimize-poses`、`--optimize-poses` 加 `--no-optimize-brickseq`, 全部 `Status: Infeasible`。**是 ILP solver 直接判定 task assignment 不可行**, 不是 timeout, 是演算法硬限制。

### Q: faucet 是不是 RRT sample 不夠慢, 加長時間可能可以?
**A**: 不是。錯誤 message 是 `RRTConnect: Goal pose is in collision! Colliding link: Robot 0 left_arm::attachment_0 vs object::b3_1`。**Goal state 本身就撞**, 加長 planning-time 60 秒也一樣, 因為 **collision-free 的 goal 根本不存在**。

### Q: 為什麼 bridge 你之前說 INFEASIBLE 現在說可解?
**A**: 我之前**沒開 `--optimize-poses` flag**, 這次實測開了之後 assign FEASIBLE, motion planning 完整成功。**所以之前的 4 fails claim 有 2 個是我漏測 flag**, 這次先自己修正再帶進 meeting, 不然被老師 catch 就完了。

### Q: 覆蓋率從 100% vs 36% 縮到 100% vs 82%, 論文還有力嗎?
**A**: 力度縮小是事實, 但**論述還是成立**: (1) 多 2 個 task 仍是 KDS 的 scaling 貢獻, fish_high 我 15 秒完成; (2) **big_chair 從 timeout 變 3.7 分鐘**是 KDS 特有的質變, 不是 marginal; (3) 追近 81% gap 和 Route C +29% 這兩個核心貢獻**不受覆蓋率修正影響**。

### Q: Phase 2 為什麼加速差別這麼大 (R 兩倍 vs S 打平)?
**A**: Phase 2 用 Lipschitz bound, 對 **event 密集的 task** (R 這種有多個 sub-task 錯開) 收益大, 一次能 skip 多個 waypoint。**faucet 跟 S 這種小 task, event 本身就少, Lipschitz overhead 剛好抵掉節省**, 但都在 std 內, 沒 regression 就 OK。

### Q: Route C +29% 跟結果 1 的 3.86× 是不是雙重計算?
**A**: 不是。**結果 1 是 APEX-MR (完整 pipeline wall-clock, 包含 planning + TPG + shortcut), Route C 是 VAMP-MR (只算 TPG 建構)**, **兩個不同 framework, 不同時間段**, 不會 double-count。

### Q: 為什麼 T3 有時 (小 task) 會變慢?
**A**: T3 per-link event queue overhead 是 fixed cost, 但 **skip 掉的 pair 若少於 3% 左右, event queue 維護成本會抵掉節省**。所以論文寫 T3 應該**自適應開關**, 大 task (超過 800 type 2 edges) 開, 小 task 關, 這是我 future work 一部分。

### Q: 純 raw speed VAMP SIMD 完勝, 你論文怎麼賣?
**A**: 我**誠實 disclaim** — 純 raw speed VAMP SIMD 確實完勝, **我不打 raw speed**。我贏的是**三個不同 axis**: (1) 追近 gap 純演算法 no hardware; (2) 覆蓋率多 2 個 task; (3) 升級 SOTA framework-agnostic。**這三個 axis 是 SIMD 給不了的**, 這是我論文的 positioning。

---

## 講之前檢查 clipboard

- [ ] 確認 slide 8 aggregate 行是 **平均 9 tasks · 11.3s · 12.5×慢 · 3.17×慢**
- [ ] 確認 slide 8 副標寫 **9 LEGO tasks 三方對比 (planning wall-clock)**
- [ ] 確認 slide 8 有小字 **† bridge/stairs planning wall-clock = adg + shortcut, 非 makespan**
- [ ] 確認 slide 12 bullet 2 是 **VAMP 82% (9/11)**, 不是 64%
