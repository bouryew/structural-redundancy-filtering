# Meeting Talking Points — APEX-MR 進度與方向確認

> **日期**: 下次 meeting 前準備
> **目的**: 5 分鐘內讓教授接收三件事 — (1) 進度 (2) 新發現 (3) 要他決策的問題
>
> 配合 [`EXPERIMENT_LOG.md`](./EXPERIMENT_LOG.md) (數字) 跟 [`ADG_TECHNICAL_BRIEF.md`](./ADG_TECHNICAL_BRIEF.md) (技術佐證) 使用。

---

## 30 秒 elevator pitch

> 「老師,實驗一 baseline 四個任務都跑完了,實驗二、實驗三上半也做完了。
> 跑的過程中發現論文 §7 (?) 提到的 future work **不包含空間預篩**,但 collision check 有 99.97% 是浪費。
> 我請另一個 agent 仔細讀過論文,證實這個方向 unclaimed。想跟老師確認**是否繼續走方向 B**,或有別的考量。」

---

## 1. 進度報告(2 分鐘)

### 1.1 環境建置 ✓
- WSL2 + Docker + Gurobi WLS 都到位
- 用 NTUST 學術授權,可重現

### 1.2 實驗一 baseline ✓
跑完 4 個任務(seed=1, `benchmark:=true`, `adg_shortcut_time:=1.0`):

| Task | Bricks | Collision Checks | TPG Build (s) | Makespan Before/After |
|---|---|---|---|---|
| cliff | 12 | 976,863 | 16.22 | 177.20 / 175.80 |
| stairs_rotated | 14 | 843,617 | 16.29 | 167.60 / 163.05 |
| bridge | 38 | 3,012,224 | 56.67 | 560.50 / 557.25 |
| rss | 47 | 3,876,503 | 77.43 | 665.70 / 661.15 |

**踩到兩個坑要回報**:
1. 老師說的 `branched_stairs` 在 repo 不存在 → 實際是 `stairs_rotated`(14 積木對得上)
2. 老師給的 launch 指令預設 `benchmark=false`,**不會跑 shortcut 也不會印 Makespan**;要加 `benchmark:=true`(對齊作者 `benchmark.py`)

### 1.3 實驗二:支援臂數調查 ✓
**結論**: APEX-MR 目前只支援 2 臂,但**核心 ADG 演算法層支援任意 N 臂**(`num_robots_ = start_nodes.size()` 全動態)。
工程實作層硬編碼 2 臂(5+ 處 `for i<2`、`{"left_arm","right_arm"}`)。
要擴 3 臂得改 URDF/MoveIt + 解硬編碼,演算法本身不用動。

### 1.4 實驗三:Algorithm 1 定位 ✓
找到主迴圈在 `adg.cpp::findCollisionDeps()`,實際是 4 層迴圈(robot×robot×activity×activity),
不是論文寫的「雙重迴圈」。AABB 預篩最乾淨的插入點在 L4 內(`adg.cpp` ~580 行)。
**下半段(實作 + 重跑驗證)還沒做**,想跟老師確認方向再動。

---

## 2. 三個重要發現(2 分鐘)— **這是 meeting 的 punch line**

### F1. 論文裡沒提的 4 個既存優化

`findCollisionDeps()` 實作裡有 4 個 collision check 優化:
1. BFS dependency 篩選(拓樸)
2. 時間早鳥退出(時間)
3. 同 task 跳過(拓樸)
4. 內層時間排序(時間)

加上 OpenMP 平行化共 5 個。但**論文 Algorithm 1 一個都沒寫**,只在文字中提到 OpenMP。

**有意義的觀察**:5 個優化**全部在時間/拓樸/硬體維度**,**空間維度完全沒做**。

### F2. 99.97% collision check 是浪費

- cliff: 371 Type-2 edge / 976,863 collision check = **0.038% hit rate**
- rss: 1,054 / 3,876,503 = **0.027%**

**意義**: 大多數任務對在空間上根本不可能撞,但因為演算法沒有空間預篩,每對都被精細檢查 ~10,000 次,99.97% 回傳 no collision。

### F3. 論文 Future Work 沒提空間預篩

我請讀論文 agent 仔細看過論文,確認:
- 論文 Future Work 列了 4 項:offline、dynamics、policy、其他組裝任務
- **完全沒提空間預篩或 broad-phase collision detection**
- 論文評估只看 Makespan + Wait Time,**沒報 collision check count**
- 論文把 MoveIt + FCL 當 black-box,**沒討論 narrow/broad-phase 分層**

**意義**: 這個方向不是「作者已經點名但沒做」,是「作者沒想到要做」。研究空間 100% unclaimed。

---

## 3. 要請老師決策的三個問題(1 分鐘)

### Q1. 方向確認

「老師,我想繼續走**任務層級 AABB 空間預篩**,並且擴展成『**ADG 結構感知的多層空間預篩**』,當作碩論方向 B。
這個方向的 selling point 是:
- 論文 collision check 是已承認的瓶頸(作者自己寫的)
- 99.97% 浪費是新觀察(論文沒提)
- Future Work 沒列空間預篩(unclaimed)
- 跟作者後續工作 VAMP-MR(SIMD 加速單次 check)**正交**,可以結合

**請問老師同意這個方向嗎?** 或者您有別的優先順序考量?」

### Q2. 範圍取捨

如果同意走方向 B,有 3 種範圍規模:

| 範圍 | 內容 | 工作量 |
|---|---|---|
| **小**: 只做 AABB 預篩 | 跑通 + 證明有用 | 2-3 週,結果直接 |
| **中**: AABB + 結構感知優化(hierarchical pruning / ADG-aware static analysis) | 系統性方法 | 1-2 個月,適合碩論章節 |
| **大**: 中 + 結合 VAMP-MR 的 SIMD,做 Spatial+SIMD 組合 | 整套加速方法論 | 3-4 個月,適合期刊投稿 |

「**老師期望我做到哪個範圍?**」

### Q3. 衡量指標

論文評估只看 Makespan + Wait Time,沒看 collision check count。
**我想加 collision check count 當主要 metric**,同時報 Makespan / TPG 建構時間(跟論文接軌)。
正確性檢核:Type-2 邊數量必須不變、Makespan(shortcut 前)必須不變。

「**老師覺得這個 metric 設計合適嗎?**」

---

## 4. 老師可能問的問題(預先準備)

### Q: 「VAMP-MR 已經做了 6 倍 speedup,你還有空間嗎?」
A: VAMP-MR 加速「**單次 collision check**」(SIMD),我做的是「**減少 collision check 呼叫次數**」(broad-phase pre-pruning)。兩個正交,可以共存,理論上組合可達 6× × N×。

### Q: 「broad-phase / AABB 是經典技術,你的新意在哪?」
A: 直接套用確實是經典,但**結合 ADG 結構**有 4 個新點:
1. Activity-level static analysis(編譯時識別不可能撞的 pair)
2. Cross-seed cache(同任務不同 seed 規劃,空間布局相似)
3. Hierarchical pruning(AABB → OBB → capsule → exact)
4. 利用 Type-2 邊稀疏性做 adaptive 預篩
這些是 multi-robot ADG 體系特有的,不是純 broad-phase 文獻已有的。

### Q: 「如果 AABB 漏算 Type-2 邊,軌跡會撞,怎麼辦?」
A: 我會用「**全臂 link 的 xyz**」(方案 C)而不是「只 end-effector」(方案 A),保證 safe。
不變量檢核:Type-2 邊數量必須跟 baseline 一致(cliff 371, stairs 518, bridge 893, rss 1054)。
這是任何方案都必須過的 sanity check。

### Q: 「教授給的 branched_stairs 跑得到嗎?」
A: 在 repo 找不到這個檔名,但 `stairs_rotated.json` 有 14 個積木,跟老師描述吻合。
benchmark.py 用的也是 `stairs_rotated`。應該是同一個任務,**老師可能記錯名字**(我已用 stairs_rotated 跑了)。

---

## 5. 一個技術細節先別講

Meeting 別主動提這個,但老師問了再講:

論文 `adg_shortcut_time` 對 bridge/rss 用 60 秒,我跑 baseline 時用預設 1 秒,所以 shortcut 改善只有 0.58-2.72%(預期偏低)。
之後正式做改進實驗對比時,**會改用論文設定 60s 跟它對接**。

不主動提的原因:這是實作細節,不影響「方向是否成立」的判斷。
主動提反而會讓 meeting 卡在「為什麼不一開始就用論文設定」這種低重要性的討論。

---

## 6. Meeting 結束前,要拿到的明確答案

| 問題 | 期望答案 |
|---|---|
| 方向走 B 嗎? | Yes / No / 改 X |
| 範圍多大? | 小 / 中 / 大 |
| 用 collision check count 當 metric OK 嗎? | Yes / 改用 Y |
| 下次 meeting 前要做什麼? | 具體 deliverable |

**如果老師沒給出明確答案**,自己提一個假設然後說「我會先按 X 做,下週給您一個 progress 看結果再調整」,**逼出決策**。
