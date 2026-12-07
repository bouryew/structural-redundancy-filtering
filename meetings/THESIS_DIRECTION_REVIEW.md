# 碩論方向 Review 請求

**請求類型**: 全方位 review + 驗證方向 + scoop 後重新定位
**作者**: 碩二上學生,NTUST,約 1 年到口試
**領域**: Multi-arm motion planning,TPG (Temporal Plan Graph) framework

---

## 1. 一段話 Executive Summary

我研究多機械手臂 motion planning 加速。原本計畫做兩個 algorithmic 改進
(C1: AABB broad-phase 預篩,C2: TPG-topology-aware shortcut sampling),
**但同 lab 剛 release 一篇 VAMP-MR (AAAI 2026 WoMAPF) 用 SIMD 把
collision check 加速 100×,在我 base benchmark 上速度贏我 4 倍**。我需要
驗證:(1) 我的研究方向是否仍 publishable;(2) 怎麼重新定位讓我跟
VAMP-MR 不衝突;(3) 我的 hypothesis(broad-phase 隨 N 上升 leverage 越大)
是否合理。

---

## 2. 研究問題 + Hypothesis

### 原本問題
> 「TPG 範式的多臂 motion planning 兩個 scalability 瓶頸:
> P1 — TPG construction 階段缺乏空間預篩(99%+ collision check 浪費)
> P2 — Shortcut 階段是 random sampling,沒利用 TPG 拓樸資訊」

### 我提的兩個 contribution
- **C1: Task-Level AABB Pre-filter** — 在 task pair 層級用空間 bounding box 篩
  掉不可能碰撞的對,broad-phase filtering 概念
- **C2: TPG-Topology-Aware Shortcut Sampling** — 用 critical path + edge density
  + AABB overlap depth 引導 shortcut sampling 該選哪段,對打 random DTS

### 重新定位後的 Hypothesis(待驗證)
> **Broad-phase filtering 的 leverage 隨 N(臂數)上升,而 narrow-phase
> implementation 加速(SIMD / GPU)是常數,所以多臂時 broad-phase 是必要
> 補充,跟 narrow-phase 可疊加產生 multiplicative speedup。**

---

## 3. 目前 evidence

### 3.1 C1 (AABB) 在 APEX-MR 雙臂 LEGO 上已驗證

| 任務 | Type-2 baseline | m=0.05 reduction | 結論 |
|---|---|---|---|
| cliff (12 brick) | 371 | **77.8%** | ✅ Type-2 完全保留 |
| stairs (14 brick) | 518 | **71.0%** | ✅ 差 -2.5% 在 RRT 噪音內 |
| bridge (38 brick) | 890 | **73.6%** | ✅ 差 -1.2% |
| rss (47 brick) | 1051 | **77.6%** | ✅ 差 -2.0% |

→ AABB 在 2 臂上有效,collision check 砍 71-78%

### 3.2 2 vs 4 臂 scaling 數字(mr-shortcut benchmark)

| 指標 | 2 臂 dual_gp4 | 4 臂 panda_four | 增長 |
|---|---|---|---|
| ADG nodes | 198 | 1,188 | 6× |
| Type-2 edges | 38 | 228 | 6× |
| Collision checks | 9,702 | 527,459 | **54× ⚠️** |
| TPG 建構時間 | 0.48 s | 54.05 s | **113× ⚠️** |

→ 多臂時 collision check 暴漲 54×,broad-phase 槓桿空間理論上很大

### 3.3 hypothesis 尚未證明的部分

- c(N) = 過濾率隨 N 上升的曲線 → **尚未實測**,計畫下 2-4 週在
  mr-shortcut 6 環境跑 c(N) curve
- AABB × VAMP-MR combined speedup → **尚未實測**,計畫整合 VAMP-MR 後測
- C2 (Topology-aware sampling) → **尚未設計**

---

## 4. 競爭對手地圖(關鍵:VAMP-MR 是主要 scoop risk)

### 4.1 同 lab 系列(CMU Jiaoyang Li)
- **APEX-MR (RSS 2025)** — 我的 base paper,雙臂 LEGO assembly,TPG framework 來源
- **mr-shortcut (IROS 2025)** — 6 環境多臂 shortcut benchmark,DTS 是 SOTA shortcut
- **VAMP-MR (AAAI 2026 WoMAPF)** — **主要 scoop risk**

### 4.2 VAMP-MR 細節(必須認真評估的對手)
- SIMD vectorized FK + collision checking,robot 用 spherized 球串近似
- 每次 collision check 從 100μs 降到 1μs(100×)
- 在 LEGO RSS 任務(47 brick):TPG 建構 43s → 5.3s(8×)
- 我的 AABB 估算同任務:43s → ~23s(2-3×)
- → **單純速度上 VAMP-MR 贏我 4 倍**
- 重點:VAMP-MR 在 Algorithm 1 對「每對 robot」都跑精確 INTERCC,**沒有
  task-pair 層級的 spatial pre-filter** → 這是 broad-phase 空缺

### 4.3 其他 implementation-side 對手
- **VAMP (ICRA 2024)** — 單臂 SIMD,VAMP-MR 前作
- **cuRobo (ICRA 2023)** — NVIDIA GPU CUDA collision check
- 三篇都在 narrow-phase 層級(per-config 加速)

### 4.4 algorithmic-side 競爭者
- **BTPG (AAAI 2024)** — Bidirectional TPG,讓 passing order 可切換
  → 跟我 C2 同 topology-level 維度,但他們改 execution,我改 shortcut sampling
- **Streamlining ADG (Dunkel arxiv 2024)** — MAPF 領域的 candidate filter,
  從 O(n²) 降到 O(n log n)
  → 跟我 C1 概念類似,但他做 discrete vertex hash,我做 continuous AABB
- **mr-shortcut DTS** — Random sampling with multi-armed bandit
  → 我 C2 對打對象,我做 informed sampling 取代 random

---

## 5. 主要策略決策點(我糾結的)

### Decision 1: C1 vs C2 哪個是主貢獻?
- **A**: C1 (AABB) 為主 — 我已實作完整,有 4 任務數據
- **B**: C2 (Topology-aware shortcut) 為主 — VAMP-MR 沒做,但我還沒實作
- **C**: C1 + C2 並列(兩個 contribution paper)
- **我目前傾向**: B 或 C,因為 C1 在速度上輸 VAMP-MR
- **疑問**: 我已經做了 C1 大量實驗,把它降成「輔貢獻」會不會很可惜?
  還是該 frame 成「C1 是 framework,C2 是核心 algorithmic insight」?

### Decision 2: 多臂 scalability 實驗該不該下重注?
- **A**: 全押,把 paper hero figure 賭在 c(N) 隨 N 下降
- **B**: 不押,保守做 2 臂 LEGO 完整 + 小規模多臂補充
- **我目前傾向**: A,因為這是我跟 VAMP-MR 的唯一 differentiation
- **疑問**: 如果 c(N) 在 LEGO 場景(工作區擠)沒明顯下降,我整個 hypothesis
  就垮了。是否該分散投資?

### Decision 3: 投稿 venue 該瞄多高?
- **A**: 主目標 RA-L / IROS / ICRA(realistic),完整版衝 RSS
- **B**: 主目標 ICAPS / AAAI(small community,我聚焦 algorithmic)
- **C**: 主目標 RSS(完整 framework + theoretical analysis)
- **我目前傾向**: A,因為 1 年內畢業
- **疑問**: 如果 paper 故事不夠 strong,RA-L 可能也很難?

### Decision 4: VAMP-MR 該不該主動聯繫合作?
- **A**: 寄 cold email 問 Philip Huang 是否可以合作(AABB + VAMP-MR joint paper)
- **B**: 維持獨立路線,把 VAMP-MR 當 baseline 對打
- **我目前傾向**: 不確定。合作有「免費 CMU 共同作者」加分,但失去主導權
- **疑問**: 對碩士生而言,獨立發 paper vs 共同作者哪個重要?

### Decision 5: Real-time / Online incremental TPG 是 contribution 還是 future work?
- **A**: 當第三個 contribution 做(高 impact 但時程吃緊)
- **B**: 只寫 future work,留 hook 給後續研究
- **我目前傾向**: B(碩士時程不夠)
- **疑問**: 老師若覺得「沒 real-time 不夠 sexy」,我該堅持 B 還是讓步 A?

---

## 6. 時程 / 資源 Constraint

- **時程**: 碩二上(現在 2026 6 月),目標 2027 春口試 + 畢業
- **可用時間**: ~12 個月,扣掉寫論文跟投稿來回 + 課業,實際實驗時間
  6-8 個月
- **資源**:
  - 單一 Docker container(WSL on Windows)
  - GPU: 1080 Ti(舊,VAMP-MR 那套用 AVX2 CPU,不需強 GPU)
  - 老師 1 個,沒有 sub-supervisor
  - 程式語言: C++ / Python / ROS
- **背景限制**:
  - 沒做過 formal proof(若 paper 要寫 soundness analysis 要學)
  - 第一篇正式投稿
  - non-elite lab(NTUST,不是 CMU/MIT)

---

## 7. 我希望 reviewer 給的建議類型

### A. 「我這方向值不值得做」— 驗證方向
- 在 VAMP-MR 存在下,broad-phase filter + topology-aware shortcut 還能撐起
  一篇 paper 嗎?
- Hypothesis(c(N) 隨 N 上升 leverage 越大)credible 嗎?有沒有 prior work 反例?
- 我的 reframe(broad ⊥ narrow phase,可疊加)是強論述還是 cope?

### C. 「VAMP-MR scoop 後重新定位」— 框架建議
- 如果 C1 在 LEGO 雙臂上 reduction 77.8% 但 VAMP-MR 整體速度仍勝,
  C1 怎麼 frame 才不會被 reviewer 打「why not VAMP-MR」?
- 我推測「broad-phase filter 隨 N 上升,narrow-phase 加速是常數,
  所以多臂時 AABB 才有意義」是否合理?
- 該寄 cold email 找 VAMP-MR 作者合作嗎?碩士生立場合適嗎?

### F. 全方位 review
- 整個 thesis story 的 narrative arc 順嗎?(P1/P2 → C1/C2 → 驗證 → impact)
- 我有沒有低估或高估自己的 contribution?
- 1 年內畢業,哪些東西該砍掉?
- 哪些 weakness reviewer 一定會問,我該提前準備?

---

## 8. Bonus: 我已釐清不打算做的方向

- 真正的 100Hz real-time replanning(hardware-level,超出 TPG 能解)
- GPU-accelerated 路線(VAMP-MR / cuRobo 已主導,我打不過)
- 純 implementation 加速(輸定)
- 國內研討會作為主要產出(改聚焦國際 venue)

---

# 附:相關 paper 確認清單(寫進 paper 用)

| Venue | Paper | Year | 角色 |
|---|---|---|---|
| RSS | APEX-MR (Huang et al.) | 2025 | 我的 base paper |
| IROS | mr-shortcut (Huang, Shaoul, Li) | 2025 | 我的 C2 對手 |
| AAAI WS | VAMP-MR (Huang, Gao, Li) | 2026 | **主要 scoop risk** |
| ICRA | VAMP (Thomason, Kingston, Kavraki) | 2024 | VAMP-MR 前作 |
| ICRA | cuRobo (Sundaralingam et al.) | 2023 | GPU narrow-phase |
| T-RO | Hartmann et al. | 2023 | 多臂 framework |
| AAAI | BTPG (Su, Veerapaneni, Li) | 2024 | TPG topology-level |
| ICAPS | Shaoul et al. | 2024 | search-based MRMP |
| RA-L | Solis et al. | 2021 | MAPF → 連續 multi-robot |
| arxiv | Streamlining ADG (Dunkel) | 2024 | preprint, MAPF candidate filter |
