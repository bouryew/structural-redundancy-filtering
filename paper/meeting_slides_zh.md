---
marp: true
theme: default
paper: A4
size: 16:9
---

# 論文 Introduction 進度報告

**這輪重點**: 對齊 9/22 老師 feedback (沒硬體正當性 + 不只 arm), 起 IEEE Intro draft.

**呈現順序**:
- 題目定案 + Framing 決定
- Introduction 各段回答了什麼問題
- 4 個誠實 disclose 的洞
- 下一步

---

# 題目定案

**中文**: 多關節機器人協同運動規劃的結構冗餘過濾器

**英文**: *Structural Redundancy Filtering for Scalable Multi-Articulated-Robot Coordinated Motion Planning*

**三個關鍵詞的意義**:
- **結構冗餘 (Structural Redundancy)** — 我的核心 insight (不是 KDS, 不是加速器)
- **Multi-Articulated-Robot** — 誠實界定 scope (不是 multi-arm, 不是 multi-robot)
- **Scalable** — 隱含 simulation-heavy motivation

---

# 老師 9/22 兩大 concern 的回應策略

**Concern 1**: 沒硬體, 為什麼要做這個?
> **回應**: 現代 robotics workflow **重心已經前移到 simulation** — digital twin / IL 資料生成 / 大規模協同規劃. Planning 時 CD 才是 bottleneck.

**Concern 2**: 「多手臂」框太窄, 3 個冗餘是手臂專有嗎?
> **回應**: Scope 改成 **multi-articulated-robot** — 含手臂、mobile manipulator、humanoid、snake、多指手 (都有 kinematic chain). AGV/drone 誠實排除 (T3 幾何冗餘不適用).

---

# 貢獻定案 · 三條 (壓 punchy 版)

**Contribution 1** · 首次系統性刻畫並量化 TPG-based 多關節機器人 CD 的 **3 個結構冗餘** (空間 / 時間 / 幾何), 在 3 個 SOTA planner 上驗證.

**Contribution 2** · 提出 **3-Tier Cascade Filter**, 每層 exploit 一個冗餘, 借鑑 Kim 1998 KDS 但**從球體改成抽樣 AABB** 適合高 DoF 多關節, **不需改任何 planner**.

**Contribution 3** · **17 環境 × 3 種手臂類型 × 3 個 SOTA planner** 廣泛驗證: FCL 呼叫減 78%, APEX-MR 加速 3.86×, VAMP-MR 已用 SIMD 還能疊加 +29% — 證明**跟硬體加速正交**.

---

# Introduction 段 1 · CD 是 planning bottleneck

**問答形式** (老師想聽的問題 → 我怎麼答):

**Q**: 為什麼你關心 CD?
**A**: CD 是 SBMP 公認的實務主要 runtime 成本

**Q**: 你的 setting 有什麼特別?
**A**: 多機器人 CD **二次方成長** (2 arm → 1 pair, 8 arm → 28 pair, 16 arm → 120 pair)

**Q**: 你怎麼知道 CD 真的是 bottleneck?
**A**: **我們自己實驗**: cliff task 上 FCL 佔 ADG wall-clock **接近 100%**

---

# Introduction 段 2 · 沒硬體正當性 · 兩個 simulation 場景

**Q**: 沒實機為什麼要加速 CD?
**A**: 現代 workflow 重心在 simulation, 這兩個場景 CD 就是 bottleneck:

**場景 (i) · 大規模 IL 資料生成**
- RoboTwin (CVPR 2025 · dual-arm DT)
- RT-1 (Google DeepMind · 130k+ demonstrations)
- MimicGen (CoRL 2023 · 自動 IL 資料生成)
- Mobile ALOHA (2024 · 雙臂 IL 系統)

**場景 (ii) · 規劃密集的多機器人協同**
- 幾十支手臂共享工作空間, 每次規劃 CD 決定 scale 極限

**共通點**: 硬體不是 bottleneck, **planning 時 CD 才是**.

---

# Introduction 段 3 · 兩條現有路線 + 我的 broad-phase 缺口

**現有兩條路** (都不觸及 broad-phase):

**路線 (a)** · **硬體加速每次 CD**
- SIMD: VAMP (ICRA 2024), Motes 2026 (多機器人 1109× 加速)
- GPU: Pan & Manocha 2012

**路線 (b)** · **特定 planner 內部優化**
- APEX-MR 用 TPG 時間依賴

**我的第三塊 · Broad-phase 過濾**:
> 哪些 pairwise CD 呼叫**在結構上就保證不撞、可以完全跳過**?

**正交性**: 我減少呼叫次數, 硬體加速讓每次呼叫變快 — **可以疊加** (Route C +29% 證明)

---

# Introduction 段 4 · 三個結構冗餘 (核心洞察)

**冗餘 1 · 空間** (Spatial)
兩支手臂**掃過空間**若不相交, **任何時候都不可能撞** → 靠靜態 AABB 一次判斷, 全程 skip

**冗餘 2 · 時間** (Temporal)
就算 swept-volume 重疊, **時間軸上 AABB 只在短窗口重疊** (實測 <20%) → 靠 time-varying AABB 追蹤事件, 只在窗口內呼叫 FCL

**冗餘 3 · 幾何/階層** (Geometric-hierarchical)
就算 arm-level AABB 重疊, **81 對 link 大部分還是分離** → 靠 per-link AABB 精準過濾

**關鍵**: 這三個冗餘**不是某個 framework 的 bug**, 是**問題本身的性質** (APEX-MR / mr-shortcut / VAMP-MR 都有).

---

# Introduction 段 5 · Scope 界定 · Multi-Articulated-Robot

**為什麼不叫 multi-arm 或 multi-robot?**

**Multi-articulated-robot** = 每個 agent 有 **kinematic chain** 的多 agent 系統

**適用範圍** (我方法真正可用的邊界):
- ✅ 固定基座手臂 (Panda / xArm)
- ✅ Mobile manipulator (Fetch / TIAGo / Stretch)
- ✅ 人形機器人 (humanoids)
- ✅ 蛇形機器人 / 多指手

**誠實排除**:
- ❌ AGV / quadrotor (單一 rigid body, T3 不適用)
- 但 T1/T2 仍可 generalize

**這個 scope 直接答老師「不只 arm」的 concern**, 又不 overclaim.

---

# 誠實 disclose · 我處理的 4 個洞

在完成 Intro draft 過程中, 我抓出並處理了 4 個 reviewer 會問的洞:

| 洞 | 問題 | 處理 |
|---|---|---|
| **A** | Tier 3 是 `9×9=81` 還是 `8×8=64`? | ✅ 查程式碼確認: 你 code 是 9 links (含 base + 7 joint + flange), **81 正確** |
| **B** | APEX-MR / mr-shortcut / VAMP-MR bibkey 都是 TODO? | ✅ 全部補真實 metadata (三篇都是 Philip Huang CMU 組) |
| **C** | (ii) IL data + (iii) interactive design 沒引用? | ✅ IL 補 4 篇引用, interactive **誠實砍掉** (找不到 paper 不硬撐) |
| **D** | RoboTwin 撐 "digital twin validation" 不完全對? | ✅ 場景改叫「大規模 IL 資料生成」, RoboTwin 對得上主軸 |

---

# 洞 A 詳解 · Tier 3 link 數

**問題**: Intro 寫 "$9 \times 9 = 81$ pairs of individual links", Panda 7-DoF 標準是 8 links (含 base + 7 joint), 那我們是 81 還是 64?

**查證**: `panda_fk.py` 第 65 行明確 return 9 個 3D positions:
```python
return np.array(positions)  # (9, 3)
```
組成: **base + link1..link7 + flange = 9 個 reference point**

**per_link_demo.py** 第 47 / 56 / 61 行也是 `n_links=9`, 雙層 loop `9×9=81`.

**結論**: Intro 的 81 對 pair 正確.

**但要在 §3 Method 補一句解釋**:
> 「我們把每支手臂當作 9 個 reference point (base、7 個 joint、flange), 每個加 capsule margin 0.08 公尺形成 AABB」

避免 reviewer 挑「link 定義」的毛病.

---

# 洞 D 詳解 · RoboTwin 定位修正

**原本錯的寫法**:
> "digital-twin validation, where systems such as RoboTwin generate diverse dual-arm scenarios that must be repeatedly validated"

**問題**: RoboTwin 主軸是 **dual-arm IL data 生成**, 不是 "twin validation".

**修正後**:
> "simulation-based scenario generation for imitation learning, where recent works such as RoboTwin generate diverse dual-arm scenarios, and large-scale IL pipelines rely on thousands of collision-verified trajectory rollouts"

**這樣 RoboTwin 完全對得上它主軸**, reviewer 若真讀 RoboTwin 不會抓 misrepresent.

**同時保留 digital twin 概念**, 只是用「simulation-heavy workflows」總稱, 不特別 attribute 給 RoboTwin.

---

# 目前狀態

**已完成**:
- ✅ Introduction 完整 draft (中英文對照)
- ✅ 4 大洞誠實處理
- ✅ 引用真實化 (14 篇 confirmed, 3 個 baseline metadata 補齊)
- ✅ Scope 界定 (multi-articulated-robot + footnote)
- ✅ Contribution 定案 (3 條, punchy prose 版)

**未做 (下一階段)**:
- §2 Related Work 展開 (現在只有 subsection 標題)
- §3 Method (3 冗餘 formal 定義 + 3 Tier 演算法)
- §4 Experiments 表格
- §5 Discussion (generalization + limitations + future work)
- §6 Conclusion
- Abstract (最後寫)

---

# 想聽老師意見的地方

**Q1**: Multi-articulated-robot 這個 scope 定位老師覺得 OK 嗎?
- 排除 AGV / drone 是 defensive 還是縮太小?

**Q2**: 三個 simulation 場景改成兩個 (IL data + planning-heavy coordination), 拿掉 interactive design, 老師覺得夠嗎?
- 或需要再補第三個場景?

**Q3**: Contribution 3 特別強調「VAMP-MR 已用 SIMD 還能疊加 +29%」— 這個賣點強度夠嗎?

**Q4**: 下一節先寫 §2 Related Work 還是 §3 Method 還是 §4 Experiments?

---

# 附錄 · Intro 完整段落映射

| Intro 段 | 內容 | 主要引用 |
|---|---|---|
| §1 | CD 是 bottleneck + 多機器人二次方 + 我實驗 100% wall-clock | Motes 2026 / Bialkowski 2016 / LaValle / Karaman |
| §2 | 兩個 simulation 場景 | RoboTwin / RT-1 / MimicGen / Mobile ALOHA |
| §3 | 兩條路 + broad-phase 缺口 | VAMP / Motes / Pan GPU / Bialkowski / APEX-MR |
| §4 | 三個結構冗餘 (+ multi-articulated footnote) | 原創洞察 |
| §5 | 冗餘是 problem property + 現有 framework 都直接 FCL | FCL (Pan et al. 2012) |
| §6 | Contributions (First/Second/Third) | 3 個 baseline + KDS |
| §7 | 論文組織 | — |
