# Dynamic Direction · Scope 提案 (v3 — 名詞修正版)

**日期**: 2026-09-02
**目的**: 回應老師 8/5 feedback #3
**Meeting 討論**: 9/3

**⚠ v1 (obstacle replan) + v2 (async execution) 都有名詞/概念錯誤, 這是修正版**

---

## 🔴 v1/v2 的錯誤 — 我把 sync 跟 async 記反了

### 名詞正確定義

**Sync (同步, synchronous)**
- 有 stage 邊界
- 每個 stage 結束, **所有 arm 互等**, 一起進下一 stage
- 例: arm A 做完 activity 1 → 等 arm B 也做完 activity 1 → 兩人一起進 stage 2

**Async (非同步, asynchronous)**
- 沒 stage 邊界
- **各自跑**, 只在必要 dep (collision/task 順序) 時等
- 例: arm A 做完 activity 1 → 若不撞就繼續 activity 2, arm B 慢慢做自己的

---

### 我之前 v1/v2 的錯

**v2 白話段寫過**:
```
現有 TPG (同步執行)  ← ❌ 這是錯的
  arm A 做完 activity 1 → 等 arm B 也做完 activity 1
```

**實際上**:
- **APEX-MR (RSS 2025) 本身就是 async 執行框架**
- 論文標題就有 "Asynchronous Planning and Execution"
- Paper 報告 **async 比 sync 快 36%** (paper §V results)
- APEX-MR pipeline 第 5 步就是「依 ADG 拓樸非同步執行」(見 ADG_TECHNICAL_BRIEF.md §1)

**所以我 v2 提的「加 async」根本 redundant** — APEX-MR 已 async.

---

## 🎯 8/31 preview 實驗結果 (數據修正 interpretation)

### 實驗做的事
- Parse 10 個 lego task 的 `adg.dot` (real ADG)
- Python topological simulator 算 2 種 makespan:
  - **「Sync sim」(我 v2 誤稱)** = 保留全部 type-2 deps → **實際 = APEX-MR 現有 async 執行時間**
  - **「Async 100% skip」(我 v2 誤稱)** = 移除全部 deps → **實際 = 犧牲 collision safety 的無約束執行**

### 修正後的解讀

| 我 v2 講法 | 修正後正確意義 |
|-----------|--------------|
| 「Sync makespan」172.20s | **APEX-MR 現有 async 執行時間** (respect deps) |
| 「Async makespan」169.30s | **忽略 collision safety 的天花板** (實務會撞) |
| 「Async 上限 6.6%」 | **APEX-MR async 已距 unsafe 上限 <7%** — 表示 async 執行**已近優化極限** |

**結論**: **APEX-MR 現有 async 執行離「不管 safety 的上限」只差 6.6%**.
**任何在此上額外的 async 優化 ceiling 都 <7%, 且需要犧牲 collision safety**.

---

## 🎯 老師 8/5 講的 "dynamic" 3 種可能 interpretation

老師原話:
> **「不用等大家同階段的任務做完才做下一個」**

### **Interpretation A: 老師以為 APEX-MR 是 sync, 想推 async**
- 若這是意思 → **redundant**, APEX-MR 已 async
- **不做**

### **Interpretation B: 老師知道 APEX 是 async, 想我加 sync baseline 做對比** ⭐
- **意思**: 「你去做看看**若強迫 sync 執行 (stage sync)**, KDS 對 sync 幫多少? 對 async 幫多少? 有差別嗎?」
- **paper value**:
  - APEX-MR paper 有 async vs sync 對比 (36% gap)
  - **你 extend 到 KDS-enhanced case**: 「KDS 對 sync 提升 X%, 對 async 提升 Y%」
  - §5.8 加一節「Sync vs Async under KDS」
- **5 週實作**:
  - Week 1-2: 實作 sync executor (強迫 stage-sync)
  - Week 3: KDS 接進 sync executor
  - Week 4: 比較 KDS-sync vs KDS-async, 對比 APEX-MR baseline
  - Week 5: write-up

### **Interpretation C: 老師講的 dynamic = 別的意思**
- Obstacle replan (v1 原本方向)
- Task re-assignment (arm A 幫 arm B)
- Mid-execution dynamic something

---

## 🎯 Meeting 上先 clarify, 再談 scope

**開場 (誠實 + 尊重)**:
```
老師, 我 8/5 後回去仔細研究了 APEX-MR pipeline,
發現我當時對 sync/async 的理解有些混淆, 想跟您 confirm.

我當時把「等 stage 才進下一個」講成 async, 但正確名詞是 **這個叫 sync**.
Async 是「各自跑, 只在必要 dep 才等」, 而 APEX-MR paper 明講它就是 async.
Paper 報告 async 比 sync 快 36%.

我做了 preliminary sim, 發現 APEX-MR 現有 async 距 unsafe 上限只差 6.6%.
意思是「再優化 async」空間 <7% 而且要犧牲 safety.

所以您 8/5 講「不用等同階段」, 我想 confirm direction 是:
  (A) 您以為 APEX 是 sync — 想推我加 async (但 APEX 已 async)
  (B) 您知道 APEX 是 async — 想我加 sync baseline, 對比 KDS 對 sync/async 效果
  (C) 別的 dynamic 意思 (obstacle replan, work re-assignment...)

我推 (B), 因為對齊 APEX-MR paper 的 sync vs async experiment,
且能 rigorously benchmark KDS 貢獻.
```

---

## 📋 若老師 confirm (B) — 5 週 scope

### Week 1-2: 實作 sync executor
- [ ] Fork APEX-MR TPG executor
- [ ] 加 stage-sync mode: 每 stage 邊界所有 arm 互等
- [ ] Baseline: sync (無 KDS) vs async (原 APEX-MR, 無 KDS)
- [ ] 驗證: sync 應該比 async 慢 ~36% (對齊 APEX-MR paper)

### Week 3: KDS 接進兩種 executor
- [ ] KDS-enhanced sync
- [ ] KDS-enhanced async (等於 Route B/C 已做)
- [ ] Broad-phase filter 對兩種 mode 都可用

### Week 4: Benchmark + 分析
- [ ] 11 個 lego task × 3 seeds × 4 modes (sync, async, KDS-sync, KDS-async)
- [ ] 分析: KDS 對 sync 幫 X%, 對 async 幫 Y%
- [ ] Hypothesis: sync 有更多 conservative wait 可 save → KDS 幫更多?

### Week 5: Write-up + slide
- [ ] 論文 §5.8: Sync vs Async under KDS
- [ ] Meeting slide 更新

---

## 📊 評估 metric (若走 B)

### 主指標
- **Makespan**: 4 個 mode 比較 (sync/async × with/without KDS)
- **KDS 相對貢獻**: sync 下 vs async 下

### 副指標
- Sync 的等待時間 breakdown
- KDS event 觸發次數
- Collision-free correctness

---

## ⚠ Risk + 應變

### Risk 1: 老師其實不是 B, 是別的意思
**應變**: Meeting 開場**先 clarify**, 別自己硬走

### Risk 2: Sync executor 實作複雜
**應變**: 用簡化 sync (依 activity id 順序強制 sync), 不完全 stage-based

### Risk 3: KDS 對 sync 提升可能有限
**應變**: 若 KDS-sync 幫助 < KDS-async, 這本身就是 finding, 論文可寫

---

## 🎤 對老師的 4 個關鍵問題

**Q1**: 我 sync/async 這樣理解對嗎? APEX-MR 是 async 嗎?
**Q2**: 您 8/5 講的 dynamic 是哪個 interpretation (A/B/C)?
**Q3**: 若走 (B), 5 週 timeline 合理嗎?
**Q4**: 論文 §5.8 加「Sync vs Async under KDS」章節可以嗎?

---

## 📋 決策 checklist (meeting 上確認)

- [ ] Sync/async 名詞理解 correct
- [ ] APEX-MR 是 async, 老師確認
- [ ] Direction: A / B / C
- [ ] 若 B: Timeline 5 週
- [ ] 若 B: 論文 §5.8 章節
- [ ] Route C 保持不動 (已完成)

---

## 🔄 v1 → v2 → v3 對照

| | v1 (obstacle replan) | v2 (async execution) | **v3 (sync baseline)** ⭐ |
|---|---|---|---|
| 對 APEX-MR 理解 | 錯 (以為 sync) | 錯 (以為 sync) | **正確 (APEX 已 async)** |
| Sync/async 名詞 | 混淆 | 反了 | **修正** |
| 提案內容 | 加 obstacle replan | 加 async execution (redundant) | **加 sync baseline 做對比** |
| Paper 貢獻 | 動態場景 | 冗餘 | **KDS 對 sync/async 差別分析** |
| 可行性 | 中 | 已 preview 打死 | **高** (加 baseline 直接對比) |

---

## 一句話 summary

**v1/v2 都基於錯誤 assumption (以為 APEX-MR 是 sync)**.
**修正: APEX-MR 已 async, 我提議的 async execution 冗餘**.
**若老師意思是加 sync baseline 做對比 (Interpretation B), 5 週可做, 有 paper value**.
**Meeting 上先 clarify, 再談 scope**.
