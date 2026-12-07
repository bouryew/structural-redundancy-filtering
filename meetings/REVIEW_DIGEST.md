# 外部 Review Digest — 碩論方向

**日期**: 2026-06-09
**用途**: 把外部 agent 的 review 整理成可執行清單,定期回看
**核心訊息**: 別換題目,但接下來 6 週要先打死兩個 hypothesis 殺手實驗,
否則所有策略決策都是在猜

---

# 🎯 核心結論(60 秒讀完版)

```
我的 reframe(broad ⊥ narrow, 可疊加)是「強論述」不是 cope。
但 hypothesis 有兩個會死的點,必須先 6 週內排除。

別換題目:VAMP-MR 只 scoop 我「速度排行榜」這個本來就贏不了的維度。
反過來看,他們替我清了場 — narrow-phase 被壓到 1μs 後,
這領域剩下的加速空間只剩 algorithmic。

最大風險:不是 VAMP-MR,是「在沒有 profiling + c(N) 兩個關鍵數字
之前,繼續做方向性決策」。
```

---

# 🔪 兩個 Hypothesis 殺手(必須先排除)

## 殺手 #1: Amdahl Ceiling

```
VAMP-MR 把 RSS 任務 TPG 建構壓到 5.3s。
關鍵問題:5.3s 裡 collision check 還佔多少?

  若只剩 30%(CC 已不是 bottleneck):
    AABB 砍 77% CC → 整體只快 1.3×  ← paper 死

  若仍佔 80%+(CC 還是 bottleneck):
    AABB 砍 77% CC → 整體 2.5-4× multiplicative  ← paper 活
```

**這是 profiling 實驗,2 週內能做完,必須排第一**。

## 殺手 #2: 擁擠工作區的 c(N)

```
我的 hypothesis 隱含「N 越大,越多 pair 空間不重疊」。
這在 spatially distributed workcell 成立,但在 LEGO 那種所有手臂
擠同一塊板的場景可能不降反平。

對策:不要賭,把「何時有效」本身做成 contribution
  → 跑 workspace overlap ratio vs filter rate 的 characterization
  → 擁擠場景的弱結果不是失敗,是分析
```

## Bonus: 我的 2→4 臂數據(54× / 113×)是強 Figure 1

```
check 數成長 54×,TPG 建構成長 113×,遠超 nodes 數的 6×。
這顯示瓶頸是 superlinear 的,而 narrow-phase 加速只是常數。
→ 留著當 paper Figure 1 的 motivation
```

---

# 📝 重新定位:統一的 Thesis Statement

## ❌ 弱敘事(現在)
> 「TPG 兩個瓶頸 → 兩個修補(C1 + C2)」
> ← 會被讀成兩篇湊一篇

## ✅ 強敘事(新版)
> **「TPG-based 多臂規劃浪費大量計算,因為它無視自身的結構資訊。
> 我們在兩個階段利用結構 — 空間結構(C1,construction)與拓樸結構
> (C2,shortcut)— 來剪枝。」**

關鍵變化:
- C1 不再是「輸給 VAMP-MR 的次級品」
- C1 跟 C2 變成「同一個 insight 的兩個實例」
- **VAMP-MR 反而變成我的論證素材**:暴力加速不解決 superlinear 的 check 數量成長
- 已做的 C1 實驗一點都不浪費

---

# 🎲 五個決策的重新答案

## D1: C1 vs C2 哪個主貢獻?
**答案**: 都不是,**統一成上面那句 thesis statement**。
等 6 週後的 Decision Gate 結果決定 conference paper 主打哪個,**現在決定是用猜的**。

## D2: 多臂 c(N) 實驗要不要押注?
**問錯問題了**。跑 c(N) 不是「押注」,是花 2-4 週**買資訊**,本來就該做。
真正的押注是「把 hero figure 賭在 c(N) 下降」這個寫作決定,可以等數據再決定。
唯一要改的是**順序**:先做 Amdahl profiling(殺手 #1),再做 c(N)。

## D3: 投稿 venue 瞄多高?
**A 正確**,但有修正:
- ICRA 2027(9 月 deadline)太趕,**先放掉**
- **IROS 2027(約 2027/3)+ RA-L(rolling)是主戰場**,時間軸完美
- RSS 第一篇 + 1 年 + 單一教授,**風險過高**,放掉
- 考慮先投一篇 **workshop paper(如 WoMAPF)當 checkpoint**,
  CMU 那個 lab 就是這樣經營 pipeline

## D4: 要不要聯繫 VAMP-MR 作者?
**聯繫可以,但不是現在,不是談合作**。

正確順序:
1. **先**用他們 [open-source code](https://github.com/vamp-mr/vamp-mr) 做整合
2. 過程問 reproduce 的技術問題完全正常、零風險
3. **等有 combined speedup 初步數字後**,再寄
   「我們在你們的工作上疊了 X,得到 Y,想請教意見」
   → **這時談合作我才有主導權**

正規管道:老師對他們老師,**先跟我老師同步**。

碩士生而言:**first-author 獨立 paper 的價值 > CMU 掛名中間作者**。

## D5: Real-time 留 future work?
**對,但理由要說對**。

❌ 不要說「時程不夠」(像偷懶)
✅ 要說「**scope 論點**」:online replanning 改變問題定義跟整套
   evaluation protocol,塞進來會讓 thesis 沒單一 coherent question。
✅ 寫成 future work + 一段「**C1 的 AABB 結構天然支援 incremental update**」
   的 hook → 顯得有 vision

---

# 🛡️ Reviewer 一定會打的 5 個點 + 防禦

## 1. "Why not just VAMP-MR?"
**唯一有效回答**: combined experiment 的數字,不是哲學論述
- → 整合 VAMP-MR **不是選項,是必要條件**
- → VAMP-MR 必須同時是我的 baseline 跟 substrate

## 2. "AABB 是 engineering 不是 research"
**三層防禦**:
- **(a)** 一個簡單的 soundness lemma(conservative filter ⇒ 保留 completeness)
  → containment argument,2 頁內寫完
  → 不需要我沒有的 formal proof 背景,**但我該花一週學會寫**
- **(b)** c(N) scaling analysis
- **(c)** Characterization(何時有效、何時無效)
→ **把它從 trick 升級成 analyzed method**

## 3. "跟 sweep-and-prune / Dunkel 2024 差在哪?"
**Novelty 不是 AABB 本身**(千萬別 claim 這個)
**Novelty 是「task-pair / trajectory 粒度在 continuous TPG construction
的應用 + 分析」**
→ Related work 主動寫 Dunkel + 劃界:
   「discrete vertex hash(Dunkel)vs continuous trajectory AABB(我們)」

## 4. "C2 打稻草人"
小心:**DTS 不是 pure random,是 multi-armed bandit / adaptive**
- ❌ 不要寫「對打 random sampling」
- ✅ 要寫「**TPG 結構先驗 vs 純 online learning**」

另外 C2 我設計了三個 heuristic(critical path + edge density + AABB depth)
→ **ablation 地獄**
→ 選一個最簡單有效的,**砍掉其他兩個**

## 5. "所有 benchmark 都來自同一 lab"
→ **至少加一個非 LEGO/mr-shortcut 的場景**,或明寫 limitation

---

# 🤔 為什麼不換題目?(3 個理由)

1. 我被 scoop 的**只有「速度排行榜」這個本來就贏不了的維度**;
   VAMP-MR 反而驗證問題重要性、給我現成的強 baseline 跟 open-source substrate

2. 我有 **12 個月 + 已驗證的 C1**,任何新題目都要重付 3 個月 setup 成本

3. 結構性利多:**narrow-phase 被壓到 1μs 之後,這領域剩下的加速空間
   只剩 algorithmic** — VAMP-MR 等於替我清場

**被 scoop 的正確讀法**: 無聊的路被堵死了,我被迫走有趣的路 ✨

---

# 📅 接下來 8 週嚴格 plan

```
Week 1-2  ▸ 整合 VAMP-MR + profile 它 5.3s 的時間分布
            目標:判殺手 #1(Amdahl ceiling)
            
Week 3-6  ▸ 跑 c(N) curve,含擁擠 + 分散兩種 regime
            目標:判殺手 #2(workspace overlap)
            
Week 6    ▸ Decision Gate
            ✅ 兩個都活 → C1 主打 + C2 第二貢獻,照 D1 統一敘事
            ❌ 殺手 #1 成立 → pivot 到 C2 主打,
                              C1 降為 construction-stage 補充分析
            
Week 7-8  ▸ 根據 gate 決定的方向開始 paper drafting
```

**最大風險**: 不是 VAMP-MR,**是我在沒這兩個數字下繼續做方向性決策**。

---

# ⚠️ 立刻改變的東西

## 任務 priority 翻轉

```
原本順序(錯的):
  1. 移植 AABB 到 mr-shortcut
  2. 跑 6 環境 c(N) sensitivity
  3. 設計 C2 topology-aware shortcut

新順序(對的):
  1. 整合 VAMP-MR + profile RSS 5.3s 時間分布 ← 必須最先,2 週內
  2. (殺手 #1 活)→ 跑 c(N) curve 在 mr-shortcut
                    重點:擁擠 vs 分散兩種 regime,不能只跑一種
  3. (Week 6 gate)→ 根據結果決定 C1 主打 or C2 主打
  4. 設計 C2(視 gate 結果決定範圍)
```

## C2 設計縮減

原本想用 4 個 heuristic(critical path / AABB overlap / edge density / robot util)
→ 改成**選 1 個最簡單有效的**,砍掉其他 → 避免 ablation 地獄

## 不要做的事

- ❌ 現在寄 cold email 給 Philip Huang(等有 combined speedup 數字再說)
- ❌ 把 c(N) 跟 AABB porting 當 routine 工作做(它們是要判 hypothesis 死活)
- ❌ ICRA 2027 投稿(時程不對),改 IROS 2027 + RA-L
- ❌ 改 thesis 主題(被 scoop 的是維度,不是研究)

---

# 🎯 對應到我的研究 storyline

```
Introduction:
  - Multi-arm motion planning superlinear bottleneck(我的 54×/113× Figure 1)
  - VAMP-MR 證明 narrow-phase 加速是常數 → algorithmic 是剩下空間
  
Related Work:
  - Implementation-level: VAMP / cuRobo / VAMP-MR(narrow-phase)
  - MAPF-side algorithmic: BTPG / Streamlining ADG
  - 我跟他們的劃界:continuous trajectory + TPG 兩階段結構利用

Method:
  Section 3: Structure-aware pruning for TPG-based multi-arm
    Section 3.1: Spatial structure (C1: AABB pre-filter)
    Section 3.2: Topology structure (C2: informed shortcut sampling)

Experiments:
  - Combined with VAMP-MR(killer experiment — 答 Why not just VAMP)
  - c(N) characterization across crowded/distributed regimes
  - APEX-MR 4 LEGO + mr-shortcut 6 環境 + 1 個外部 scene(避免單 lab 偏倚)

Theoretical:
  - Soundness lemma(2 頁,我花 1 週學寫)

Conclusion:
  - VAMP-MR's 100× × my filter's c(N) = multiplicative speedup at scale
  - Future work: incremental TPG update via AABB locality
```

---

# 📌 Decision Gate 的判別準則(Week 6)

```
Profile 結果(RSS 任務 5.3s 內 CC 佔比):
  ≥ 70% → 殺手 #1 死,AABB 在 VAMP 之上仍有 multiplicative gain
  ≤ 30% → 殺手 #1 活,Amdahl ceiling 殺死 paper

c(N) 結果(LEGO + Panda Bins 兩種 regime):
  分散場景 c(N) 隨 N 下降 → hypothesis 至少在這 regime 活
  擁擠場景 c(N) 平 → 改成 characterization story,描述「何時有效」

兩個都活 → C1 升回主貢獻
殺手 #1 活 → C2 升主,C1 變 construction-side 工具
兩個都死 → 重新評估(但機率低,因為 VAMP-MR 沒覆蓋 broad-phase)
```

---

# 🔗 Sources(從 review 引的)

- [VAMP-MR (OpenReview)](https://openreview.net/forum?id=ePPOoz8KKp)
- [vamp-mr GitHub](https://github.com/vamp-mr/vamp-mr)
- [VAMP: Motions in Microseconds (arXiv)](https://arxiv.org/abs/2309.14545)
- [KavrakiLab/vamp](https://github.com/KavrakiLab/vamp)
- [APEX-MR (arXiv)](https://arxiv.org/pdf/2503.15836)
