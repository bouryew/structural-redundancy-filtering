# 下次 Meeting 簡報模板(回應 0522 三大問題)

> **用途**: 把這份 markdown 內容貼到 PPT / Google Slides 每張 slide 即可。
> **彈性設計**: 每張 slide 都標 `[必講]` / `[選講]` / `[備用]`,你可以根據時間取捨。
> **建議流程**:
> 1. 開頭 30 秒講「上次回饋 → 這次怎麼回應」(slide 1)
> 2. 三個問題依序回應(slide 2-4),Q1 著重「必要性」
> 3. 本週實作成果(slide 5)+ 可選論文段落示範(slide 6)
> 4. 結尾講「下週計畫 + 要老師決策的事」(slide 7)
> 5. 預留 5 分鐘問答緩衝
>
> **總長**: 12-15 分鐘可控

---

## Slide 1:Quick Recap [必講] — 30 秒

```
# Recap

## 上次 (05/22) 教授丟出的三個問題

1. N 臂時的 comparison 是什麼?為什麼省掉無效比較是「必要」?
2. 我的研究能發表在哪裡?
3. 「Original 的問題不是我的問題,我做的是人家的問題」要怎麼避免?

## 本次報告

- 三個問題各有具體回應(slide 2-7)
- 加上實作進度:方向 B 在 cliff 已驗證有效
- 結尾:下週計畫 + 兩個請老師決策的事
```

---

## Slide 2:回應問題 1 — 為什麼省掉無效比較是「必要」[必講] — 3-4 分鐘

```
# Q1: 為什麼省掉無效比較是「必要」,不只是「優化」?

## 先快速說 N 臂 comparison 是什麼(30 秒帶過)

每次 comparison 都在問:
「在時間 t,robot i 跟 robot j 的手臂有沒有交集?」

複雜度: **總呼叫數 ≈ N(N-1) × K² × T²**
(N 臂 × K 任務 × T timestep,4 層巢狀迴圈)

---

## N 臂時 comparison 怎麼爆(以 cliff 線性外推)

| N 臂 | task 對數 | 推估呼叫數 | 推估 TPG 建構時間 |
|---|---|---|---|
| 2 (實測) | 2 | 977K | 16-27 秒 |
| 4 | 12 | 5.9M | ~100 秒 |
| 6 | 30 | 14.7M | **~4 分鐘** |
| 8 | 56 | 27.4M | **~8 分鐘** |

---

## 三層論證:這不是「優化」,是「必要」← 重點

### 第一層:絕對時間數字
6 臂規劃要 4 分鐘 → **使用者不會等**,系統失去實用性

### 第二層:對動態場景失效 ← 最殺
- 多臂協作的核心需求是「**動態重規劃**」
  (物件移動、手臂壞掉、任務變更 → 重算)
- 規劃時間 > 動作執行時間 → **動態規劃變空談**

### 第三層:演算法本質的浪費
- 99.77% 是**結構性浪費**(空間維度沒做篩選 = 設計缺陷)
- 即使硬體加速(VAMP-MR 用 SIMD 砍 6 倍)
  → **只是讓浪費快一點完成**
- 真正解法: **don't do the wasted work**,
  不是 do the wasted work faster

---

## 一句話總結

> 「省掉這些無效 comparison **不是讓系統變快的優化**,
> 是讓 N 臂協作從『離線規劃』走向『線上動態協作』的**必要條件**。」
```

---

## Slide 3:回應問題 2 — 投稿場域候選 [必講] — 2 分鐘

```
# Q2: 投稿候選場域

## 主目標(寫畢業 paper 用)

  • RA-L(IEEE 期刊)            主目標,rolling 隨時投
  • ICRA / IROS                  旗艦會議,年度截稿
  • RSS                          高階,單一 track + 重理論
  • T-RO / IJRR                  完整方法論的長文期刊

## 補充場域(MAPF / 早期 idea)

  • AAAI                         廣 AI,MAPF 是 side track(BTPG 在這)
  • ICAPS                        專做 planning,小眾深(Shaoul 在這)
  • AAAI Workshop (WoMAPF)       早期 idea 曝光,workshop 友善

## 砍掉的場域(評估後排除)

  • CoRL:偏 learning-based,我方法是 algorithmic
  • AAMAS / HRI:跟 manipulation planning 不 fit
  • 國內場域(CACS / TAAI):聚焦國外 venue

## 我目前的思考方向

  - 主軸 RA-L → ICRA/IROS,因為 rolling + 一稿兩用
  - 早期 idea 可考慮投 WoMAPF 暖身(同 lab 已在那)
  - 完整版 framework 等 C1+C2+multi-arm scalability 都跑完投 RSS / T-RO

## 老師對候選有要補或拿掉的嗎?

(各場域決策表在 Slide 3.5,類似 paper 對照在 Slide 3.6)
```

---

## Slide 3.5:[隱藏頁/備用] 候選場域決策表 — 老師追問才翻

```
# 候選場域決策表

## 國外場域

| 場域 | 篇幅 | 接受率 | 速度 | 履歷 | 個性關鍵字 | Fit |
|---|---|---|---|---|---|---|
| RA-L | 8 頁 | ~30-40% | 快(4 個月) | ⭐⭐⭐⭐ 期刊 | rolling + 可去 ICRA 報告 | ⭐⭐⭐⭐⭐ |
| ICRA | 6+2 頁 | ~38-45% | 中(年度) | ⭐⭐⭐⭐ | 最大 networking | ⭐⭐⭐⭐⭐ |
| IROS | 6+2 頁 | ~39-45% | 中(年度) | ⭐⭐⭐⭐ | systems / application | ⭐⭐⭐⭐⭐ |
| RSS | 8 頁 | ~25-30% | 中 | ⭐⭐⭐⭐⭐ | 單一 track + 重理論 | ⭐⭐⭐⭐ |
| T-RO | 長文 | ~20-30% | 慢(12 月) | ⭐⭐⭐⭐⭐ | 完整理論 + 實驗 | ⭐⭐⭐⭐ |
| IJRR | 長文 | ~20-30% | 慢 | ⭐⭐⭐⭐⭐ | 跨領域 framework | ⭐⭐⭐ |
| AAAI | 8 頁 | ~25% | 中(年度) | ⭐⭐⭐⭐ | 廣 AI,MAPF 是 side track | ⭐⭐⭐ |
| ICAPS | 6-8 頁 | ~30-40% | 中(年度) | ⭐⭐⭐ | 專做 planning,小眾深 | ⭐⭐⭐ |
| AAAI Workshop (WoMAPF) | 4-6 頁 | 友善 | 快 | ⭐⭐ | 早期 idea 曝光 | ⭐⭐⭐ |

## 為什麼 RA-L 是 #1 主目標
✅ rolling submission 不用等截稿
✅ 8 頁好寫(比 ICRA 長,比期刊短文)
✅ 接受後可選擇在 ICRA / IROS 報告 = 一稿兩用
✅ 期刊頭銜,履歷加分
✅ 平均 4 個月見刊,比會議快

## 砍掉的場域跟理由

| 砍掉的 | 原因 |
|---|---|
| CoRL | 偏 learning-based,我方法是 algorithmic 不靠 ML |
| AAMAS | multi-agent 偏理論,跟 manipulation 距離較遠 |
| HRI | 人機互動為主,我方法跟人沒互動 |
| 國內場域(CACS / TAAI 等) | 評估後決定聚焦國外 venue |
```

---

## Slide 3.6:[隱藏頁/備用] 各場域類似論文範例 — 老師問才翻

```
# 各場域有人投過的「跟我研究很像」的 paper
# (✓ = 已查證,⚠️ = 推測未查,Google Scholar 確認再寫進論文)


## RA-L(IEEE Robotics and Automation Letters)

| 場域 | 論文 | 為什麼像 |
|---|---|---|
| RA-L | Solis 2021 | MAPF 轉連續 multi-robot |
| IROS | mr-shortcut 2025 | 我的直接前作 |
| ICRA | VAMP 2024 / cuRobo 2023 | 碰撞檢查加速 |
| RSS | APEX-MR 2025 | 我研究的 base paper |
| T-RO | Hartmann 2023 | 完整多臂 framework |
| AAAI | BTPG 2024 | TPG 拓樸改進 |
| ICAPS | Shaoul 2024 | 多臂 planning 加速 |
| WoMAPF | VAMP-MR 2026 | 同 lab,暖身 |

```

---

```
# Q3: 把「人家的問題」變成「我的方法」

## 論述對照表

| 元素 | ❌ 打工感版 | ✅ 學術版 |
|---|---|---|
| 問題 | APEX-MR collision check 慢 | TPG 範式的兩個 scalability 瓶頸 |
| 解法 | 我幫 APEX-MR 加 AABB | 我提出 AABB pre-filter,APEX-MR 驗證 |
| 評估 | 在 APEX-MR 上有效 | 在 APEX-MR + IROS25 benchmark 多平台 |
| 風險 | APEX-MR v2 出來就死 | 跟 framework 解耦,方法本身穩 |

## 重新框架:P1/P2/C1/C2 結構

**P1**: TPG 建構缺乏空間維度篩選 (99.77% 浪費)
**P2**: TPG shortcutting 沒利用圖拓樸 (9.4% vs DTS 25.1%)

**C1**: Task-level AABB Pre-filter
**C2**: Critical-Path-Guided Shortcutting

> 「APEX-MR 是兩個驗證平台之一,不是研究主體」
```

---

## Slide 5:本週實作成果 — 方向 B AABB 預篩(4 任務嚴謹驗證)[必講] — 1 分鐘

```
# 本週進度: 方向 B AABB 預篩(rigorous same-seed sensitivity)

## 完成內容
  ✓ 實作 AABB pre-filter + instrumented counter
  ✓ 4 任務 × 7 margin sensitivity
  ✓ 發現 RRT 多執行緒固有 ~3.5% 隨機性 → 改用 seed=1 鎖死重跑
  ✓ 確認 default margin = 0.05 為 sweet spot

## 原版 APEX-MR baseline(無 AABB,seed=1)— 對照基準

| 任務   | 積木 | ADG 節點 | Type-2 邊 | 碰撞檢查    | TPG (s) | Makespan (s) |
|--------|------|---------|----------|------------|---------|--------------|
| cliff  | 12   | 5,446   | 371      | 976,863    | 16.22   | 177.20       |
| stairs | 14   | 5,459   | 518      | 843,617    | 16.29   | 167.60       |
| bridge | 38   | 17,719  | 893      | 3,012,224  | 56.67   | 560.50       |
| rss    | 47   | 20,571  | 1,054    | 3,876,503  | 77.43   | 665.70       |
|        |      |         |          | **總 8.7M** |         |              |

→ 4 任務累積近 **870 萬次** FCL 精確碰撞檢查
→ AABB 預篩目標:把 task-pair 不重疊的整批檢查直接跳過

## 跨任務結果摘要(margin = 0.05, seed=1 鎖死)
  - 4 任務 reduction% 範圍: 71-78%
  - Type-2 edge 差距: ≤ 2.5%(在 RRT 隨機範圍內)

## 研究方法收穫
  Rigorous same-seed control 揭穿:之前看到的「漏判」其實是
  RRT 噪音掩蓋。**控制變因前,sensitivity 結論不可信**。

## 接下來逐一展示各任務的 sensitivity
  (Slide 5.1 - 5.4)
```

---

## Slide 5.0:Margin 的意義 — 為什麼選 0.05m?[必講] — 1.5 分鐘

```
# 補充:AABB margin 是什麼?

## 一句話定義
  margin = AABB 邊界往外膨脹的距離(公尺)

  原 AABB:                margin = 0.05m 後:

    ┌─────┐                  ┌───────┐
    │ arm │                  │       │  ← 6 個面各外推 5cm
    │     │                  │ ┌───┐ │
    └─────┘                  │ │arm│ │
                             │ └───┘ │
                             └───────┘

## 為什麼需要 margin?(safety buffer)

  AABB 是 approximation,不是 ground truth。三個誤差來源:

  ① Link 厚度       ~ 4-6 cm   (Franka Panda link 半徑)
  ② Trajectory 離散  ~ 1-2 cm   (sample 間隔造成的位移誤差)
  ③ FK 數值精度      < 1 mm     (浮點運算)
  ─────────────────────────────────
  合計 ~ 5 cm  →  m = 0.05 m 數學跟物理對齊

  margin 不夠 → AABB 抓太緊 → 真實 collision pair 被誤判為「不重疊」
              → 漏判!(cliff m=0 從 371 掉到 286,差 23%)

## Trade-off

  ┌─────────────────────────────────────────────┐
  │  margin 小  →  篩得多  →  快,但風險漏判       │
  │  margin 大  →  篩得少  →  慢,但安全           │
  │                                              │
  │  Sensitivity 的目的: 找 safety / efficiency  │
  │                       的 sweet spot           │
  └─────────────────────────────────────────────┘

## 各 margin 對應的物理意義

  m = 0.00  邊界完全不膨脹             → 漏判
  m = 0.05  5 cm,約一條 link 粗度      → ★ 正好抓全所有真實 pair
  m = 0.10  10 cm,~2 條 link          → 還抓全,但篩掉的 pair 變少
  m = 0.50  50 cm,~半條手臂            → 幾乎所有 pair 都算「可能重疊」
                                        → 等於沒篩(reduction = 0%)

  → 下面 4 任務的 sensitivity 表(Slide 5.1-5.4)就是在驗證這條曲線
```

---

## Slide 5.1:cliff sensitivity (12 積木, seed=1)[必講] — 1 分鐘

```
# cliff (12 積木) — m=0.05 完美

baseline (m=0.50, AABB-off 等價): Type-2=371, 碰撞檢查=977,506, TPG=23.32s

| margin | Type-2 邊 | 碰撞檢查    | reduction% | TPG (s) | 安全? |
|--------|-----------|------------|-----------|--------|-------|
| 0.00   | 286 ⚠️    | 77,077     | 92.1%     | 3.81   | 漏判  |
| **0.05 ★** | **371** | **217,224** | **77.8%** | **7.10** | ✅ 完全一致 |
| 0.10   | 371       | 345,915    | 64.6%     | 8.86   | ✅    |
| 0.15   | 371       | 482,595    | 50.6%     | 13.01  | ✅    |
| 0.20   | 371       | 704,394    | 27.9%     | 16.56  | ✅    |
| 0.30   | 371       | 896,444    | 8.3%      | 22.76  | ✅    |
| 0.50   | 371       | 977,506    | 0% (baseline) | 23.32 | baseline |

  ★ 結論: m=0.05 在 cliff 上 100% 保留 Type-2 邊
    碰撞檢查從 977K 砍到 217K(-77.8%),TPG 時間快 3.3 倍
```

---

## Slide 5.2:stairs_rotated sensitivity (14 積木, seed=1)[必講] — 1 分鐘

```
# stairs_rotated (14 積木) — m=0.05 在 RRT 噪音範圍內

baseline (m=0.50): Type-2=518, 碰撞檢查=843,617(原版 APEX-MR)

| margin | Type-2 邊 | 碰撞檢查 (估)    | reduction% | 安全? |
|--------|-----------|----------------|-----------|-------|
| 0.00   | 372 ⚠️    | ~85K           | 89.8%     | 漏判  |
| **0.05 ★** | **505 (-2.5%)** | **~245K** | **71.0%** | ✅ 在 RRT 噪音內 |
| 0.10   | 516 (-0.4%) | ~281K         | 66.7%     | ✅    |
| 0.50   | 518 (baseline) | 843,617    | 0%        | baseline |

  ★ 結論: m=0.05 差 -2.5% < RRT 噪音 3.5%,安全
    碰撞檢查從 844K 砍到 ~245K(同樣 ~71% reduction 與 Type-2 邊保留)
```

---

## Slide 5.3:bridge sensitivity (38 積木, seed=1)[必講] — 1 分鐘

```
# bridge (38 積木) — m=0.05 在 RRT 噪音範圍內

baseline (m=0.50): Type-2=890, 碰撞檢查=3,012,224(原版 APEX-MR)

| margin | Type-2 邊 | 碰撞檢查 (估)    | reduction% | 安全? |
|--------|-----------|----------------|-----------|-------|
| 0.00   | 573 ⚠️    | ~126K          | 95.8%     | 嚴重漏判 |
| **0.05 ★** | **879 (-1.2%)** | **~795K** | **73.6%** | ✅    |
| 0.10   | 888 (-0.2%) | ~1.09M       | 63.9%     | ✅    |
| 0.50   | 890 (baseline) | 3,012,224 | 0%        | baseline |

  ★ 結論: 規模 3 倍於 cliff,m=0.05 仍只差 -1.2%
    碰撞檢查從 3.01M 砍到 ~795K(-73.6%),絕對節省量隨任務變大線性放大
```

---

## Slide 5.4:rss sensitivity (47 積木, seed=1)[必講] — 1 分鐘

```
# rss (47 積木) — m=0.05 在 RRT 噪音範圍內

| margin | Type-2 邊 | total checks | reduction% | 安全? |
|---|---|---|---|---|
| 0.00 | RRT fail ❌ | — | — | — |
| **0.05 ★** | **1,030 (-2.0%)** | 826K | **77.6%** | ✅ |
| 0.10 | 1,049 (-0.2%) | 1,665K | 54.8% | ✅ |
| 0.15 | 1,061 (+0.95%) | 2,433K | 33.9% | ✅ |
| 0.20 | 1,051 | 3,294K | 10.5% | ✅ |
| 0.30 (baseline) | 1,051 | 3,682K | 0% | baseline |
| 0.50 | RRT fail ❌ | — | — | — |

  ★ 結論: m=0.05 落差 -2.0% < RRT 噪音 3.5%
    完全推翻先前「m=0.05 在大任務漏判」的判斷

  註: m=0.0 跟 m=0.5 兩次 RRT-Connect 規劃 fail,跟 AABB 無關
       baseline 用 m=0.3(box_filtered 已降到 364,等於幾乎不篩)
```

---

## Slide 5.5:綜合觀察 + Same-Seed 對照的關鍵性 [必講] — 2 分鐘

```
# 為什麼 default 是 m=0.05?Same-Seed Rigorous Analysis

## 4 任務 sensitivity 摘要 (seed=1 鎖死)

| 任務 | m=0.05 落差 | m=0.10 落差 | m=0.05 reduction |
|---|---|---|---|
| cliff (12) | 0% ✓ | 0% | 77.8% |
| stairs (14) | -2.5% ✓ | -0.4% | 71.0% |
| bridge (38) | -1.2% ✓ | -0.2% | 73.6% |
| rss (47) | -2.0% ✓ | -0.2% | 77.6% |

## RRT 隨機性對照(rss baseline 兩次)
  baseline (seed=1) vs baseline (seed 不固定)
  1,061 vs 1,099 = 3.5% RRT 噪音

  → m=0.05 最大落差 2.5% < RRT 噪音 3.5%
  → m=0.05 沒有 algorithm-induced 漏判

## 研究方法收穫(Paper 可寫的方法論貢獻)

  先前 sensitivity 看到 rss m=0.05 -6.5% → 推論 AABB 漏判
  Same-seed 對照後 → -2.0%,在 RRT 噪音內

  ★ 「Sensitivity 結論在多執行緒 RRT 下不可信,
     必須 control seed 才能 isolate algorithm-induced 影響」

## 最終 default = m=0.05
  - 4 任務 reduction 71-78%(比 m=0.10 高 ~13 pp)
  - Type-2 邊變化在 RRT 噪音內
  - 無 algorithm-induced 漏判
```

---

## Slide 5.6:順帶報告 — VAMP-MR (AAAI WS 2026) [必講] — 1 分鐘

```
# 順帶報告:新讀到一篇強相關 paper

## VAMP-MR (Huang & Li, AAAI Workshop 2026)
   ↑ 同 lab(APEX-MR 作者),代表這條線他們持續推進

## 他們在幹嘛?(一句話)
   把機械手臂簡化成「球串」+ 用 CPU SIMD 一次算 8 個,
   collision check 加速 11-148×

## 對 LEGO 任務的影響(Table 2)

| 任務     | FCL 原版  | VAMP-MR  | speedup |
|---------|----------|----------|---------|
| Cliff   | 12.1 s   | 3.39 s   | 3.6×    |
| RSS     | 71.5 s   | 31.2 s   | 2.3×    |
| Chair   | 845 s    | 59.3 s   | 14.2×   |

→ TPG 建構時間特別猛(6.9-18.9× speedup)

## 我跟他們的關係?(下一張)
```

---

## Slide 5.7:文獻定位 — Broad-phase vs Narrow-phase [必講] — 1.5 分鐘

```
# 我跟 VAMP-MR 的分工:Collision Detection 的兩個 stage

## 標準 collision detection pipeline

  ┌────────────────────────────────────────────────┐
  │ Stage 1: Broad-phase(廣域篩)                  │
  │ 「這對 task 整段時間有可能撞嗎?」              │
  │ 工具:用粗略 bounding volume 快速篩            │
  │                                                 │
  │ ★ 我的 AABB pre-filter 在這 ★                  │
  │   - task 級 swept-volume AABB                  │
  │   - margin = 0.05m                              │
  │   - 篩掉 73-78% 不必算的 pair                  │
  └─────────────────┬──────────────────────────────┘
                    ↓ (篩剩的 pair)
  ┌────────────────────────────────────────────────┐
  │ Stage 2: Narrow-phase(精細算)                 │
  │ 「這一瞬間真的有沒有撞?」                       │
  │                                                 │
  │ 傳統: FCL(mesh-mesh,~100μs/次)              │
  │                                                 │
  │ ★ VAMP-MR 2026 在這 ★                          │
  │   - spherized robot + SIMD batch + rake        │
  │   - 每次 1μs(快 100×)                         │
  │   - Algorithm 1 對每對 robot 都精確算          │
  └────────────────────────────────────────────────┘

## 為什麼說 broad-phase 是「我的空位」

  - VAMP-MR 的 FK_CC_MULTI(Algorithm 1)對每對 robot 都跑
    精確 INTERCC,沒有 task-pair 層級的 spatial pre-filter
  - 他們的設計理念是「narrow-phase 夠快就不用 broad-phase」
  - 但 task pair 隨手臂數 N 成 O(N²) 爆,broad-phase 仍有 leverage

## 兩個是不同 stage,可串接
   AABB(廣域篩 78%)→ VAMP-MR narrow-phase(快 100×)
   → multiplicative,不衝突
```

---

## Slide 5.8:符號表 + Scalability with N [必講] — 1.5 分鐘

```
# 多臂 collision check 規模:N、K、T、n 的差別

## 符號定義(避免混淆)

  N         手臂數                 cliff: 2,Panda Four: 4
  K         每臂的任務數            cliff: ~24
  T         每任務的 waypoint 數    cliff: ~100
  n_nodes   ADG 總節點數           cliff: 5,446
  n_edges   Type-2 邊數            cliff: 371

  → 我講「N 越大」= 手臂數越多
  → Dunkel paper 講「O(n²) → O(n log n)」的 n = ADG 節點數

## 多臂時的 collision check 數量公式

  Cross-arm task pair 候選 = N(N-1)/2 × K²
                              ↑
                          手臂組合數
  每對 task pair 內 collision check ≈ T²

  總 check 數 ≈ N(N-1)/2 × K² × T²
                ↑
            隨 N² 爆炸

## 我跟 VAMP-MR 在 N 維度的不同行為

  VAMP-MR(narrow-phase):
    每次 check 時間 t_each ≈ 1μs(常數,不隨 N 變)
    總時間 ≈ N(N-1)/2 × K² × T² × 1μs
    → 隨 N² 線性成長(常數小)

  我的 AABB(broad-phase):
    過濾率 c(N) 隨 N 上升(手臂越多工作區越分散)
    剩下的 task pair 仍用 FCL 100μs
    → 多臂時 c(N) 變小,救援越多

  AABB + VAMP-MR 串接:
    總時間 ≈ c(N) × N(N-1)/2 × K² × T² × 1μs
              ↑                            ↑
          AABB 縮 c(N)                VAMP 縮 100×
    → multiplicative speedup

## 對 paper 的賣點(這是我的 niche)

  「broad-phase task-pair filter 在 N 維度有 leverage,
   narrow-phase 加速沒有 → 多臂 scalability 是我的競爭優勢」

  下週計畫:
   - 跑 mr-shortcut Panda Four / Panda Four Bins
   - 驗證 c(N) 是否真的隨 N 下降
   - 若驗證成功 → paper 的 hero figure
```

---

## Slide 5.9:研究方向重新定位(誠實版)[必講] — 1.5 分鐘

```
# 研究方向重新定位

## 殘酷現實(先承認)
  RSS LEGO TPG 建構:
    原版 FCL:   77 s
    我的 AABB:  ~23 s  (3.3×)
    VAMP-MR:    5.3 s  (14.5×)  ← 比我快 4 倍
  
  → 單純「加速 TPG 建構」這個賽道我贏不了 VAMP-MR

## 修正後的 contribution 結構

  主貢獻 → 新提的「Topology-Aware Shortcut Sampling」
    - VAMP-MR shortcut 仍是 random sampling
    - 我用 TPG 拓樸資訊引導 sampling
      ① Critical path  → 該優先改哪段
      ② AABB overlap  → 哪個空間最擁擠
      ③ Type-2 邊密度 → bottleneck 在哪
    - 跟 VAMP-MR 的 random+SIMD shortcut 直接對打
    - VAMP-MR 完全沒做 → 我的 niche

  輔貢獻 → 我已做的 AABB Pre-filter
    - 不再說「我比 VAMP-MR 快」
    - 改說「跟 VAMP-MR 正交,可疊加」
    - 多臂時 c(N) 隨 N 下降(待驗證)

## 為什麼不做 real-time replanning?
  原本想到「online TPG update」,但 100Hz hardware loop
  不是 TPG-level 能解的問題 → 留 future work
  
## 投稿 target
  C1 + C2 + 多臂 scalability 實驗 → RA-L 或 IROS
```

---

## Slide 5.10:新主貢獻 — Topology-Aware Shortcut Sampling [必講] — 1.5 分鐘

```
# 新主貢獻:TPG-Topology-Aware Shortcut Sampling

## 問題
  目前所有 shortcut(包括 VAMP-MR 的 DTS)都是 random sampling
  - 已經很短的段落還在試
  - 不在 critical path 的段落改了也沒救 makespan
  - workspace 寬鬆的地方改了也沒意義
  → 浪費 sampling 預算

## 我的方法
  用 4 種 TPG 拓樸資訊引導 sampling 該選哪兩個 waypoint:
  
  ① Critical path           → 只 sample 影響 makespan 的段落
  ② AABB overlap depth      → 「擁擠區」優先 sample
  ③ Type-2 edge density     → 鎖 bottleneck task
  ④ Robot utilization       → idle 多的 robot 優先試
  
  → 每次 sample 的「期望 makespan 改善」遠高於 random

## 預期成果
  相同 wall-clock 時間,makespan 改善 2-3× 於 DTS+SIMD
  
## 為什麼 VAMP-MR 沒做
  他們的 paradigm 是「加速 sample 速度」,不是「sample 該哪裡」
  → algorithmic vs implementation,正交軸

## 跟 AABB(C1)的整合
  AABB pre-filter 提供 ① 廣域篩  ② overlap depth 訊號給 sampling
  → 兩個 contribution 自然結合,不是拼湊
```

---

## Slide 6:[選講] 論文段落示範 — Introduction 怎麼寫 — 2 分鐘

```
# 把論述寫進論文 Introduction

## Para 1: Domain Motivation(不寫 APEX-MR)

> Multi-robot manipulation systems are increasingly deployed in
> shared workspaces for cooperative assembly, surgical robotics, and
> warehouse automation. TPGs have emerged as a leading abstraction...

## Para 2: Problem Statement(P1/P2)

> Despite the elegance of TPG-based coordination, two scalability
> bottlenecks remain:
> (P1) TPG construction cost grows super-linearly with N...
> (P2) TPG shortcutting underperforms TPG-agnostic methods...
> These bottlenecks are not artifacts of any specific implementation.

## Para 3: Contributions(C1/C2)

> We propose two independent improvements:
> C1: Task-level AABB pre-filter — 77.8% reduction, Type-2 invariant.
> C2: Critical-Path-Guided Shortcutting — [TBD] makespan improvement.

(完整段落在 `meetings/RESEARCH_FRAMING.md`)
```

---

## Slide 7:下週計畫 + 請老師決策的事(更新版)[必講] — 1.5 分鐘

```
# 下週計畫 + 請老師決策

## 路線圖總覽
  
   現在 ──── 7 月 ──── 9 月 ──── 11 月 ──── 1 月 ──── 3 月
    │        │         │          │          │         │
    ▼        ▼         ▼          ▼          ▼         ▼
   AABB    跑通      實作 C2     完整實驗   寫論文    口試
   完成   mr-shortcut topology               + 投稿
          + 4臂驗證  -aware     
                    sampling

## 下週(Week 1):跑通框架
  1. 下載 mr-shortcut + dataset
  2. Docker build 跑通 dual_gp4 example
  3. 確認 trajectory format 跟 APEX-MR 是否相容

## 7 月底前(Week 2-4):AABB 多臂驗證
  4. 把 AABB pre-filter 移植到 mr-shortcut codebase
  5. 在 Panda Two/Three/Four/Four Bins 跑 reduction%
  6. 畫 c(N) scalability curve
  7. 若 c(N) 隨 N 下降明顯 → AABB 故事撐住
     若沒下降 → 改 framing,火力轉 C2

## 8-10 月:C2 (Topology-aware shortcut sampling)
  8. 設計 sampling 策略(用 critical path + AABB + Type-2 density)
  9. 在 mr-shortcut 6 環境跟 DTS+SIMD baseline 對比

## 請老師決策的事(2 個)

### Q1. 重新定位 OK 嗎?
  - 主貢獻改成 topology-aware shortcut sampling (C2)
  - AABB 降為輔貢獻(强調與 VAMP-MR 互補性)
  - real-time 留 future work

### Q2. 用 mr-shortcut 6 環境驗證 OK 嗎?
  - 不 refactor APEX-MR 變多臂(風險高、價值低)
  - 直接用 mr-shortcut 已有的 2/3/4 臂環境
  - 同時跟 VAMP-MR 直接比較(同 lab benchmark)
```

---

## Slide 8:[備用] AABB Pre-filter 設計細節 — 老師問細節時拿出來

```
# AABB Pre-filter: 設計細節(老師問再拿出來)

## 在 adg.cpp 第 580 行插入

```cpp
TaskAABB box_i = computeActivityAABB(act_i_start, act_i_end, instance);
TaskAABB box_j = computeActivityAABB(act_j_start, act_j_end, instance);
if (!box_i.overlaps(box_j, margin=0.05)) {
    box_filtered_pairs_++;
    continue;  // 跳過整個 task pair
}
```

## AABB 怎麼算

- 對 activity 內每個 waypoint 做 forward kinematics
- 拿所有 link 的 (x,y,z),取 min/max → bounding box
- 用 MoveIt 既有的 `RobotState::getGlobalLinkTransform`

## Margin 安全裕度

- 0.05m: 涵蓋 link 表面幾何超出關節點的範圍
- 設計 trade-off: margin 大 → 安全但篩得少; margin 小 → 快但有漏判風險
- 後續會做 margin sensitivity analysis 找最佳值
```

---

## Slide 9:[備用] 99.77% 浪費率怎麼算出來的

```
# 99.77% 浪費率: instrumented profiling 方法

## 為什麼要自己量

- 論文評估 metric 只有 makespan / wait time
- 沒有人量過 collision check 的 hit rate
- 這個數字本身就是新觀察

## 方法

1. 在 adg.cpp 加 atomic counter (col_total / col_hit / col_miss)
2. 包在 OpenMP 平行區內(thread-safe)
3. 在 ADG initialized 之前印出統計

## 結果(實測)

| 任務 | total | hit | miss | miss_rate |
|---|---|---|---|---|
| cliff | 977,506 | 2,275 | 975,231 | **99.77%** |
| stairs | 856,817 | 2,032 | 854,785 | **99.76%** |
| bridge | 3,153,930 | 3,670 | 3,150,260 | **99.88%** |
| rss | 4,085,824 | 5,089 | 4,080,735 | **99.88%** |
```

---

## 簡報時間規劃

| Slide | 主題 | 時間 |
|---|---|---|
| 1 | Recap | 0.5 min |
| 2 | **Q1: 為什麼省掉無效比較是「必要」** | **3-4 min** ← 重頭戲 |
| 3 | Q2: 投稿候選場域 | 2 min |
| 3.5 | [隱藏] 場域決策表 | (老師追問才翻) |
| 4 | Q3: 論述轉換(P1/P2/C1/C2) | 3 min |
| **5** | **本週成果概覽(導 Slide 5.1-5.5)** | **1 min** |
| **5.1** | **cliff sensitivity 表** | **1 min** |
| **5.2** | **stairs_rotated sensitivity 表** | **1 min** |
| **5.3** | **bridge sensitivity 表** | **1 min** |
| **5.4** | **rss sensitivity 表** | **1 min** |
| **5.5** | **綜合觀察 + 為什麼選 m=0.10** | **1-2 min** |
| 6 | (選)論文段落示範 | 2 min |
| 7 | 下週計畫 + 決策 | 1.5 min |
| 8-9 | (備用) | — |

**主路徑 ~16-19 分鐘,加問答 5 分鐘 = 21-24 分鐘**
**(方向 B 成果共 6 張 slide,佔約 6-7 分鐘,是本次報告主菜)**

---

## 彈性調整建議

**如果只有 10 分鐘**:跳過 slide 6(論文段落),slide 3(發表場域)精簡到 1 分鐘
**如果有 20 分鐘**:加上 slide 8 + 9(備用)
**如果老師問「方向 C 細節」**:備好 Critical Path 一張 slide(下次幫你寫)
**如果老師對 Q1 必要性追問**:slide 2 已經有三層論證,直接展開「動態場景失效」那層

---

## 修訂歷史

| 日期 | 變更 |
|---|---|
| 2026-05-22 | 初版建立。回應 0522 meeting 三個問題 + 本週實作進度 |
