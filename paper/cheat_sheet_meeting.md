# 📋 Meeting 小抄 · 老師問文獻你照念

**使用方式**: Meeting 前 15 分鐘讀一遍, 問到就照上面的答法講.

---

# A. 文獻防衛 · 老師抽問你論文裡的每一篇

## 1. **Motes 2026** (引你最多的那篇, 直接 quote 二次方)

**全名**: Multi-Robot Motions in Milliseconds: Vector-Accelerated Primitives for Sampling-Based Planning

**作者**: James Motes, Marco Morales, Nancy Amato (UIUC Parasol Lab)

**arXiv**: 2604.23960

**他們做什麼**:
- 把 VAMP 的 SIMD 加速擴展到多機器人
- 開發兩個 primitive: MOTVAL + FFC
- 在 4-16 支 Panda 手臂上拿到 **1109× validation 加速**

**為什麼你引他**:
- 他們論文 §II.C 直接 quote: "robot-robot CCs scale **quadratically**, robot-obstacle linearly"
- 這句話是你 §1 開頭論述的 anchor
- 他們代表 "硬體加速到極致 (1109×) 卻沒做 broad-phase" — 你的 gap statement

**若老師問「你讀過嗎」**: ✅ 讀過 §II

**若老師問「你跟他們差別?」**:
> 「他們做 per-pair 加速 (SIMD), 我做 broad-phase 過濾. 正交. 我 Route C 測試拿他們方法疊加我 filter 又多拿 29%, 證明兩條路可以疊加」

---

## 2. **RoboTwin** (你 §1.2 唯一的 IL anchor)

**全名**: RoboTwin: Dual-Arm Robot Benchmark with Generative Digital Twins

**作者**: Yao Mu, Tianxing Chen, ..., Ping Luo (14 作者)

**venue**: CVPR 2025 Highlight

**他們做什麼**:
- 用生成式 AI 生成 dual-arm digital twin 場景
- 給 IL 訓練用 (資料生成)

**為什麼你引他**:
- 代表 "dual-arm digital twin 是 active research area"
- 撐你 §1.2 (i) IL 場景的動機

**若老師問「你讀過嗎」**: ✅ 讀過 abstract (CVPR 2025 Highlight)

**若老師問「他們 claim 你 claim 的事嗎 (CD is bottleneck)」**:
> 「不. 他們 focus 是 IL 資料生成, 不是 CD 加速. 我引他只是撐 setting 存在, 不撐 CD claim. CD claim 我用 Motes quote + 自己實驗撐」

**若老師問「有沒有其他 IL paper」**:
> 「有. RT-1, MimicGen, Mobile ALOHA, OpenVLA 這些. 我選最 recent 最直接的 (RoboTwin) 當 anchor, 其他用泛稱 'IL pipelines' 帶過, 避免堆引用」

---

## 3. **APEX-MR** (你的 baseline #1)

**全名**: APEX-MR: Multi-Robot Asynchronous Planning and Execution for Cooperative Assembly

**作者**: Philip Huang, Ruixuan Liu, Shobhit Aggarwal, Changliu Liu, Jiaoyang Li (CMU)

**venue**: RSS 2025

**arXiv**: 2503.15836

**他們做什麼**:
- Multi-robot async execution framework
- ILP → sequential planning → TPG for async execution
- 在 LEGO 組裝任務上 48% speedup vs sequential, 36% vs synchronous

**你用他做什麼**:
- 你的 **直接 baseline**, 你 code 用了, 你實驗跑了 LEGO 11 個 task

**若老師問**: 你很熟 · 直接答實測結果

---

## 4. **mr-shortcut** (你的 baseline #2)

**全名**: Benchmarking Shortcutting Techniques for Multi-Robot-Arm Motion Planning

**作者**: Philip Huang (CMU, 跟 APEX-MR 同組) et al.

**venue**: IROS 2025

**arXiv**: 2508.05027

**他們做什麼**:
- 多手臂 shortcut smoothing 的 benchmark
- 用 Thompson Sampling 自適應策略
- Open-source dataset 1034 instances (MoveIt)

**你用他做什麼**:
- **直接 baseline**, 你實驗跑了 6 個 environment (panda_two 等)

**若老師問**: 熟悉, 直接答

---

## 5. **VAMP-MR** (你的 baseline #3, Route C 疊加對象)

**全名**: VAMP-MR: Vector-Accelerated Motion Planning and Execution for Multi-Robot-Arms

**作者**: Philip Huang (推測 CMU 同組) et al.

**venue**: AAAI 2026 Workshop on Multi-Agent Path Finding (WoMAPF)

**arXiv**: 2607.13478

**他們做什麼**:
- 把 VAMP (SIMD) 延伸到 multi-arm
- Planning + Execution pipeline

**你用他做什麼**:
- **你 Route C 疊加測試對象**: 他們用 SIMD, 你疊 broad-phase filter, **多拿 29%**

**若老師問「跟 Motes 2026 差別?」**:
> 「VAMP-MR 是**workshop paper**, 直接套 VAMP 到多手臂. Motes 2026 是**正式 paper**, 做更深的多機器人 vector primitive 區分 (MOTVAL/FFC). 兩篇不同組, 不同深度. VAMP-MR 是我 baseline, Motes 2026 我引來撐硬體加速已到極致」

---

## 6. **Kim 1998 KDS** (你方法 adapt 的來源)

**全名**: Fast collision detection among multiple moving spheres

**作者**: Dong-Jin Kim, Leonidas Guibas, Sung-Yong Shin

**venue**: IEEE Transactions on Visualization and Computer Graphics 1998

**他們做什麼**:
- 開創 Kinetic Data Structure
- 用 analytical bound 追蹤移動球體碰撞事件

**你用他做什麼**:
- 你 **adapt** 這個 event-driven 概念, 但**從球體改成抽樣 AABB**, 適合高 DoF 多關節

**若老師問「你 adapt 具體改了什麼?」**:
> 「Kim 用解析式球體掃描 → 我用抽樣 waypoint + capsule margin 建 AABB. 因為多關節機器人高 DoF, 解析式球體追蹤成本太高. 犧牲 analytical correctness 換 scalability + 實作簡單」

**若老師問「你還算 KDS 嗎」** (他 9/22 說你不像 KDS):
> 「您上次講的對, 我不是嚴格意義的 KDS. 我是 **KDS-inspired broad-phase filter**. 論文 Related Work 短提 KDS 當靈感, 不當主軸. 題目也不叫 KDS」

---

## 7. **FCL (Pan et al. 2012)** (你 code 用的 library)

**全名**: FCL: A general purpose library for collision and proximity queries

**作者**: Jia Pan, Sachin Chitta, Dinesh Manocha

**venue**: ICRA 2012

**你用他做什麼**:
- 你 code 的 narrow-phase CD 就是用 FCL
- 這是 robotics 界 standard library

**若老師問**: 不會問細節, 標準引用.

---

## 8. **VAMP original (Thomason 2024)** (SIMD 開山祖)

**全名**: Motions in Microseconds via Vectorized Sampling-Based Planning

**作者**: Wil Thomason, Zachary Kingston, Lydia Kavraki (Rice/Kavraki Lab)

**venue**: ICRA 2024

**他們做什麼**:
- **原始 VAMP**, 開創 SIMD-based motion planning
- 用 sphere-based robot representation
- 500× speedup

**你用他做什麼**:
- **硬體加速路線的祖師論文**
- VAMP-MR 是他的延伸

**若老師問**: 標準引用, 不會深入問.

---

# B. 老師最可能問的 **高難度問題** · 預先想好答法

## Q1 · 「你 scope multi-articulated, 實驗全手臂, 這叫 overclaim 嗎?」

**答**:
> 「您指出的對. 我 scope 是 **target class**, 實驗是 **experimental vehicle**. 我選手臂做 primary demo 因為:
> 1. 最成熟的 benchmark + baseline
> 2. 最 challenging (高 DoF, 多 link pair)
> 3. 其他 class (humanoid, mobile mani) 核心邏輯相同
>
> 我 §5 Discussion 會展開 generalization. 若您覺得需要補 non-arm 實驗才能 defend reviewer, 我可以 Future work 排一個 mobile manipulator case study」

## Q2 · 「Novelty 到底在哪? 空間/時間/階層都不是新概念」

**答**:
> 「這 3 個 concept 不新, 我同意. 我 novelty 是**在 TPG-based 多手臂這個具體 setting 系統性拆解 + 量化**. 之前沒人:
> 1. 系統性在這 setting 刻畫 3 個冗餘
> 2. 量化每個冗餘的大小
> 3. 證明可與硬體加速正交疊加 (VAMP-MR +29%)
>
> 我論文賣的是 **具體 setting 的徹底實測**, 不是發明 broad-phase」

## Q3 · 「Scalable 怎麼 defense? 你實驗才 4 手臂」

**答**:
> 「您說的對. 現階段 4 手臂, 但方法本身**跟手臂數量正交**:
> - T1 複雜度 O(N²) pair-wise AABB 便宜
> - T2/T3 每 pair 事件數 K 跟 N 無關 (實測 K ≈ 2-20)
>
> 方法 scale 不會爆. 現在 benchmark 最大就 4, 若要 demonstrate scale, 我可以產 synthetic 8/16 arm scenario」

## Q4 · 「APEX-MR 3.86× 但 VAMP-MR 只 +29%, 落差說明什麼?」

**答**:
> 「兩個差別是 **baseline 本身強度不同**:
> - APEX-MR 用 CPU FCL, 每次 CD 慢, 我 filter 省掉 78% 呼叫 → 直接 3.86×
> - VAMP-MR 已用 SIMD 每次 CD 加速 100×+, 剩下的時間 CD 佔比低, 我 filter 省呼叫的邊際效益小 → +29%
>
> 但 **+29% 才是真的關鍵** — 證明 broad-phase 跟硬體正交可疊加, 這是我論文最強 selling point」

## Q5 · 「(ii) planning-heavy coordination 這段 motivation 沒 citation」

**答**:
> 「對, 這段是用自己實驗撐 (§4 cliff 的 FCL 100% wall-clock). 這是**比論文 citation 更硬的 evidence** — 我直接量到了. 若您覺得需要補文獻, 我可以放 MR-dRRT, CBS 這類 multi-robot planning paper, 它們都是 planning-heavy coordination 的例子」

## Q6 · 「你 Framework-specific (b) 只給抽象描述, 沒具體 paper」

**答**:
> 「對, 我加了例子: planner-internal lazy collision checking (OMPL / Lazy PRM) 這類. 它們是 planner 內部的 CD 排程優化, 要搬到別的 planner 要重寫 planner. 就是 (b) 這條路的典型」

## Q7 · 「§4 cliff 100% wall-clock 是不是只有這一個 task?」

**答**:
> 「是, cliff 這一個 task. 其他 10 個 LEGO task 我有數據, 比例 FCL 80-98% 不等. 我選 cliff 當 anchor 因為代表性最強. §4.6 會展開每個 task 的 breakdown」

## Q8 · 「你用抽樣 + margin, 怎麼保證 correctness?」

**答**:
> 「現階段靠 margin 0.08 公尺作為 conservative bound. 不是嚴格 analytical correctness. 這是 Limitation (§5), Future work 可以用 Jacobian 上界推 analytical bound」

---

# C. **你論文的 8 個引用一次看懂** (meeting 前最後掃一眼)

| # | Bibkey | 一句話 | 你能答? |
|---|---|---|---|
| 1 | mrshortcut2025 | 多手臂 shortcut benchmark (CMU/Huang, IROS 2025) | ✅ baseline |
| 2 | vampmr2026 | VAMP 延伸多手臂 (workshop) | ✅ baseline Route C |
| 3 | apex2025 | 多手臂 async execution (CMU/Huang, RSS 2025) | ✅ baseline LEGO |
| 4 | kim1998kds | KDS 球體開山 (1998) | ✅ 你 adapt 來源 |
| 5 | motes2026 | VAMP 延伸多機器人 1109× (UIUC) | ✅ 讀過 §II, 直接 quote |
| 6 | mu2025robotwin | Dual-arm DT (CVPR 2025) | ✅ IL 場景 anchor |
| 7 | pan2012fcl | FCL library (ICRA 2012) | ✅ 你 code 用 |
| 8 | thomason2024vamp | VAMP SIMD 開山 (Rice, ICRA 2024) | ✅ VAMP-MR 的爸爸 |

**三組記憶**:
- **Baseline 三兄弟 (CMU/Huang 組)**: APEX-MR / mr-shortcut / VAMP-MR
- **Motivation 兩篇**: Motes (quote) + RoboTwin (anchor)
- **Technical 三篇**: Kim 1998 (adapt), FCL (library), VAMP (SIMD 祖)

---

# D. **最糟 scenario** · 老師問到你完全答不出來的 paper

**冷靜答**:
> 「這篇我引用但沒讀全文, 只讀了 abstract. 若您覺得這篇對我 claim 很關鍵, 我這週補讀, 下次 meeting 跟您報告」

**比起編謊話好一百倍**. PhD 誠實 > 裝懂.

---

# E. 最後提醒

- **引用數少 (8 篇) 是刻意的**, 你別慌張覺得「這麼少?」· 老師會覺得你**精挑而不是堆**
- **(b) 現在有 lazy CC 例子**, 不是空殼
- **TPG 澄清段落** 答 "我也用 TPG 跟 APEX-MR 差別" 這個攻擊
- **Scope 跟實驗 mismatch** 是最大洞, 若老師抓, 承認 + 提 future work

**明天進會議, 深呼吸, 老師就是來幫你的, 不是來罵你**. 加油.
