# 論文 Intro 中文說服稿

**用途**: 內化 framing, 逐字對應 main.tex 的 Abstract + Introduction, 讓你能用中文向老師 (或口試委員) 說服.

**風格**: 講給老師聽的口氣, 減少晶晶體, 專有名詞保留 (FCL / TPG / ADG / AABB / APEX-MR / mr-shortcut / VAMP-MR / Panda / xArm / GP4 / Kim 1998).

---

## 題目

**「多關節機器人協同運動規劃的結構冗餘過濾器 — 讓大規模模擬更可擴展」**

英文: *Structural Redundancy Filtering for Scalable Multi-Articulated-Robot Coordinated Motion Planning*

**關鍵詞說服**:
- **多關節機器人** — 不是「多手臂」也不是「多機器人」. 這個範圍剛好對應我方法真正適用的邊界: 有 kinematic chain 的都可以 (手臂、人形、mobile manipulator、蛇形、多指手). AGV / drone 因為是 single rigid body 我不 claim, 避免 overclaim.
- **結構冗餘過濾器** — 我的方法名字. 不叫 KDS (因為不是解析式), 不叫「加速器」(太籠統), 就叫 filter — 精準描述它做什麼.
- **可擴展** (Scalable) — 隱含 digital twin / simulation motivation. 現代工作流最缺就是規模.

---

## Abstract (一段)

「現代 robotics 越來越依賴 simulation — 不管是 digital twin 驗證、imitation learning 訓練資料生成、還是互動式機器人工作站設計. 這些場景下, **真正的 bottleneck 不是實機執行, 而是規劃階段的碰撞檢查 (planning-time CD)**. 當你要模擬幾十支協同機器人時, 每次規劃都要跑成千上萬次的 FCL mesh-level 碰撞檢查, 這才是實際卡住整個 workflow 的點.

現有加速方法走兩條路 — **一條是加速每一次 CD 呼叫** (VAMP 用 SIMD, GPU CD, RTX ray-tracing), **另一條是特定框架內部優化** (APEX-MR 用 TPG 抓時間依賴). 但**「哪些 CD 呼叫根本就不用跑」這個 broad-phase 問題, 一直沒人系統性處理**.

我們發現 TPG-based 多關節機器人的碰撞檢查有**三個結構性冗餘** — 空間冗餘 (兩支手臂軌跡掃過的空間不相交)、時間冗餘 (就算空間有重疊, 時間上重疊只在短窗口)、幾何冗餘 (就算 arm-level AABB 有重疊, 81 對 link 大部分還是分離). 這三個冗餘不是某個 framework 的 quirk, 是**多關節機器人 + TPG 協同規劃這個問題本身的性質**.

我們據此提出一個 **3 層漸進式過濾器**, 每層 exploit 一個冗餘, 從粗到細. 這個過濾器**跟底層 planner 無關** — 不用改 APEX-MR, 不用改 mr-shortcut, 不用改 VAMP-MR, 就能接進去.

在 **17 個 environment × 3 種手臂類型 (Panda 7-DoF、Motoman GP4 6-DoF、xArm 7) × 3 個 SOTA planner** 的實驗中, FCL 呼叫最多減少 78%, APEX-MR ADG 建構加速 3.86 倍, VAMP-MR pooled planning 加速 +29%. 值得注意的是: VAMP-MR **本身已經用 SIMD 加速每個 FCL 呼叫**, 我的方法還能再省 29%, 證明 **algorithmic broad-phase 跟 hardware acceleration 是正交的、可以疊加**.」

---

## Introduction §1 — 動機 (直接答老師「沒硬體為什麼要做」)

「老師, 我知道您 concern 沒硬體正當性不夠. 我這裡直接答:

**現代 robotics 的重心正在從『單台實機執行』轉向『大規模 simulation』**. 舉幾個具體場景:

1. **Digital twin** — Siemens Xcelerator、NVIDIA Omniverse 這種平台, 工廠先在虛擬廠房把多台機器人的協同流程排完, 才佈署實機. 每天可能跑上萬次 planning simulation.

2. **Imitation learning 訓練資料** — 訓練 manipulation policy 動輒要 millions of rollouts, 每個 rollout 都要驗證軌跡不會撞. 沒有 fast CD 就沒有 scalable training.

3. **互動式機器人工作站設計** — Autodesk、PTC 這種 CAD 工具讓工程師拖拉機器人擺放, 每動一下都要即時算 collision, 卡住就沒人用.

這些場景**共同特徵**: 硬體不是 bottleneck, **planning-time CD 才是**. 你有再快的機器人, 若模擬一個 30 秒的 workflow 要跑 2 分鐘 CD, digital twin 就 scale 不起來.

**所以『沒硬體』不是缺點, 而是這條研究線本來就以 simulation 為 target**. 我的方法直接對這個 bottleneck 動手, 不需要跑實機也能講清楚 impact.」

---

## Introduction §2 — 現有方法缺口

「既然 planning-time CD 是 bottleneck, 那前人做了什麼?

**現有 CD 加速走兩條路, 都不是我這條**:

**第一條 · 每次 CD 呼叫變快** — 這是硬體加速路線:
- VAMP (RSS 2024): 用 SIMD 讓每次 FCL 加速 148 倍
- GPU CD, RTX ray-tracing CD: 用顯卡平行算

這條路線把「一次呼叫」變快, 但**呼叫次數本身沒動**.

**第二條 · 特定框架內部優化** — 這是 framework-specific:
- APEX-MR (RSS 2025): 用 TPG 抓時間依賴, 讓某些 pair 不用檢查
- mr-shortcut (IROS 2025): 針對 shortcut smoothing 優化

這條路線改進了 planner 本身的邏輯, 但**不能拿到別的 planner 上用**.

**我的方法填第三塊缺口 · broad-phase filter, 通用於任何 TPG-based planner** — 直接判斷「哪些 CD 呼叫根本不用跑」. 這個問題**跟第一條正交** (我減少呼叫次數, VAMP 加速每次呼叫, 兩個可以疊加, 實驗有證明), **跟第二條互補** (我不改 planner, 但幫任何 planner 省 CD).

**為什麼之前沒人做?** 有兩個原因:
1. 大家假設 planner 已經處理好了 (其實沒有, APEX-MR/mr-shortcut/VAMP-MR 都沒有 explicit broad-phase filter)
2. 大家把注意力放在硬體加速 (SIMD 賣點強), broad-phase filter 看起來「純軟體 trick」不夠 sexy

但我們證明: **broad-phase 過濾在多關節機器人這個具體 setting 下, 有 78% 的 FCL 呼叫是冗餘的**. 這不是微優化, 是根本性缺口.」

---

## Introduction §3 — 三個結構冗餘

「那**為什麼**多關節機器人的 CD 會有這麼多冗餘? 我們發現這來自問題本身的三個結構性性質:

**冗餘一 · 空間冗餘 (Spatial)**
兩支機器人若整段軌跡掃過的空間 (swept-volume) 不相交, 那**什麼時候都不可能撞**. 這種 pair 的 CD 呼叫是**先驗地** 100% 浪費. 一次靜態 AABB 檢查 (< 1 μs) 就能判斷, 之後這對 pair 全程 skip.

**冗餘二 · 時間冗餘 (Temporal)**
就算兩支機器人的 swept-volume 有重疊 (T1 沒擋住), **它們的 AABB 在時間軸上重疊也只在短窗口**. 實測小於 20% 執行時間才會有 overlap. 窗口外的 CD 呼叫也是浪費. 這靠 kinetic AABB 追蹤事件, 只在窗口內呼叫 FCL.

**冗餘三 · 幾何/階層冗餘 (Geometric-hierarchical)**
就算 arm-level AABB 有重疊 (T2 也沒擋住), **拆到 link 級, 81 對 link 中大部分還是分離的**. 通常只有 end-effector 附近幾對 link 真的靠近. 這靠 per-link AABB 精準過濾.

**關鍵點**: 這三個冗餘不是**某個 framework 的 bug**, 是**問題本身的性質**. APEX-MR 有、mr-shortcut 有、VAMP-MR 也有. 這也是為什麼我方法是 framework-agnostic — 因為我 exploit 的是問題本質, 不是某個 planner 的 quirk.」

---

## Contributions (三條)

「三個貢獻:

**第一 · 首次系統性刻畫並量化這三個結構冗餘**
不是**發明**這三個冗餘 (broad-phase CD 界早就知道空間分離、時間錯開這種概念), 而是**首次針對『TPG-based 多關節機器人協同』這個具體 setting, 系統性拆出這三個冗餘、給出定義、並在三個 SOTA planner (APEX-MR / mr-shortcut / VAMP-MR) 上實測量化**. 之前沒人這樣拆過.

**第二 · 3 層漸進式過濾架構**
每層對應一個冗餘, 從粗 (整段 static AABB) 到細 (per-link time-varying AABB). 設計原則: 上一層擋掉的絕大多數 pair, 下一層根本不用碰. 而且**這個過濾器不需要改底層 planner 一行 code** — 純軟體 hook, 相容任何 TPG-based framework.

**第三 · 廣泛驗證方法有效且通用**
- **廣度**: 17 個 environment (11 個 APEX-MR LEGO 組裝任務 + 6 個 mr-shortcut 多手臂 setup)
- **多樣性**: 3 種手臂類型 (Panda 7-DoF、Motoman GP4 6-DoF、xArm 7)
- **框架通用**: 3 個 SOTA planner 都能接
- **結果**:
  - FCL 呼叫減少最多 78%
  - APEX-MR ADG 建構加速 **3.86 倍**
  - VAMP-MR pooled planning 加速 **+29%** (儘管 VAMP-MR 已經用 SIMD 加速)
- **關鍵洞察**: VAMP-MR 那個 +29% 特別重要 — 它證明我的 **algorithmic filter 跟 hardware SIMD 是正交的、可以疊加**. 不是替代硬體加速, 是補上硬體加速沒動到的那塊 (呼叫次數).」

---

## 論文組織 (§ 對應)

- §2 Related Work: TPG-based planner、broad-phase CD、Kim 1998 KDS、硬體加速 CD、digital twin
- §3 Method: 定義三個冗餘 → T1 → T2 → T3 → 跟現有 planner 怎麼接
- §4 Experiments: 3 個 planner × 3 種手臂 × 17 環境, 量化每層冗餘 + wall-clock 加速
- §5 Discussion: **generalization 到 non-arm articulated (人形、mobile manipulator、蛇形)** + limitation + future work
- §6 Conclusion

---

## 老師可能問 → 你怎麼答

**Q1: 「多關節機器人」是什麼意思, 為什麼不叫多手臂?**
> 「因為我方法本質適用範圍是**任何有 kinematic chain 的 multi-agent system**, 不只手臂. 人形、mobile manipulator、蛇形都在內. 但實驗只用手臂當 primary demo (資料集夠豐富、DOF 高、challenging). §5 有一小段講怎麼 generalize.」

**Q2: 為什麼不做 multi-robot (含 AGV/drone)?**
> 「AGV/drone 是 single rigid body, 我 T3 幾何冗餘拆 link 對它們不適用. T1/T2 是可以用, 但論文誠實界定 scope 在 articulated. §5 討論會提這個 boundary.」

**Q3: 沒硬體, 3.86 倍加速真的有意義嗎?**
> 「意義在 simulation 端不在實機. Digital twin 每天跑上萬次 planning simulation, CD 是 bottleneck. 3.86 倍讓 twin 能 scale 到更多機器人 / 更複雜場景. 現代 robotics workflow 大部分時間就是在 simulation, 不是實機. 若您堅持要實機驗證, 是 Future Work.」

**Q4: KDS 到底 borrow 什麼?**
> 「Kim 1998 是球體版本的 kinetic data structure, 追蹤時變重疊事件. 我 T2/T3 概念上 borrow 這個 event-driven 追蹤, 但用 AABB + 抽樣, 不是解析式球體. Related Work 短提, 不當主軸.」

**Q5: 你這個算 novelty 嗎? Broad-phase 是 60 年代就有的東西**
> 「Broad-phase CD 本身不 novel, 但 **broad-phase for TPG-based coordinated multi-articulated planning** — 沒人系統性做過. APEX-MR、mr-shortcut、VAMP-MR 三個 SOTA 都沒有 explicit broad-phase filter, 我補上這塊, 且證明它跟硬體加速正交可疊加. Novelty 在具體 setting × 系統性刻畫 × 廣泛驗證.」

---

## 給你的內化建議

**明天 review 這份稿**:
1. 讀一遍全篇, 標出哪句你講不出口 (太拗、太浮誇、你不同意)
2. 那些句子跟我說, 我改
3. Ready 之後把這份 (中文) 給老師看, 對照 main.tex (英文)
4. 若老師接受 framing, 我起 §2 Related Work 和 §3 Method 骨架

**若老師 push back framing**:
- 記錄他推哪一點 → 該點就是 real gap, 要處理
- 別當場 defend 到底, 記回來我們一起想 counter
