# Async TPG Preview · 使用說明

## ⚠️ 2026-09-02 修正: sync/async 名詞錯誤

**先前這份文件把 sync/async 名詞用反了**. 修正:

| 之前寫的 | 實際意義 |
|---------|---------|
| 「Sync 執行時間」 | **APEX-MR 現有 async 執行時間** (respect ADG type-2 deps) |
| 「30/50/70/100% skip」 | 移除 conservative deps 的比例 (**100% skip = 忽略 collision safety, 實務會撞**) |
| 「speedup」 | 比較的是「保留全部 deps vs 移除部分/全部 deps」, **不是 sync-mode vs async-mode 的比較** |

**APEX-MR 本來就是 async 執行框架** (paper 明講, ADG_TECHNICAL_BRIEF.md §1 也記錄).
Paper 報告 async 比 sync 快 36%. 這份 preview 沒實作 sync executor, 沒法直接對比.

**若老師 direction 是「加 sync baseline 做對比」, 這份 preview 只做了一半** — 只 model APEX-MR async 的 dep 移除潛力, 沒 model sync 執行本身.

**詳見**: `meetings/DYNAMIC_REPLAN_SCOPE_PROPOSAL.md` v3.

---

## 🎯 目的
2-3 天內產出 **preliminary speedup estimate**, 帶去 9/3 meeting 給老師 approve scope.  
**不動 APEX-MR / mr-shortcut / VAMP-MR 原本任何 code**.

---

## 📋 3 步流程

### Step 1: **測試 script 能跑** (5 分鐘)

```bash
python async_tpg_analyzer.py
```

會自動生 synthetic data + demo. 應看到:
```
=== Async TPG Preview: /tmp/synthetic_schedule.csv ===
Sync 執行時間: 20658.0 ms
30% skip → 1.07x speedup
50% skip → 1.12x speedup
70% skip → 1.17x speedup
```

若能跑 → 進 Step 2.

---

### Step 2: **拿真實資料** (半天到一天)

#### 方法 A: 從 docker container 抓 log (推薦)

在你 docker 內 (不動 code):
```bash
# 若 APEX-MR 執行時已有 log:
grep -E "activity|start|end" /root/catkin_ws/logs/*.log

# 若沒 log, 加 minimal echo (in launch script, not core code):
roslaunch apex_mr lego.launch task:=cliff seed:=1 \
    2>&1 | grep "activity\|arm.*start\|arm.*end" > /tmp/cliff_run.log
```

**你要抓的資料**:
- 每個 activity 的 arm, id, duration
- Type-2 dependencies (哪些 activity 要 sync)

#### 方法 B: 若 log 沒細節, 用 wall-clock 估

```bash
# 每 task 執行時, 記 arm A / arm B 分別忙碌時間
# 兩 arm 忙碌時間差 = 「等對方」時間 ≈ sync overhead
```

---

### Step 3: **產 activity_schedule.csv** (半天)

**格式**:
```csv
arm_id, activity_id, duration_ms, dep_activity_id
A, A1, 1000, 
A, A2, 800, B1
B, B1, 1200, 
B, B2, 900, A2
```

**每 row**:
- arm_id: 哪支 arm (A / B / ...)
- activity_id: 動作 ID (唯一)
- duration_ms: 執行時間 (毫秒)
- dep_activity_id: type-2 依賴 (要等的 activity ID, 若無填空)

**建議先做 3 個 task**: cliff, bridge, R

---

### Step 4: **跑分析** (5 分鐘)

```bash
python async_tpg_analyzer.py activity_schedule_cliff.csv
python async_tpg_analyzer.py activity_schedule_bridge.csv
python async_tpg_analyzer.py activity_schedule_R.csv
```

**輸出**:
```
Task     Sync time    30% skip  50% skip  70% skip
cliff    5.0s         1.10x     1.20x     1.35x
bridge   20.0s        1.15x     1.30x     1.50x
R        7.0s         1.05x     1.12x     1.20x
```

---

## 🎯 Meeting 用途

**跟老師講**:
> 「老師, 我做了 preliminary simulation:
>  - 3 個 task 平均 sync-wait 佔 XX%
>  - 若 KDS 能 skip 50% 假 sync, 預估加速 1.2-1.5×
>  - 這是 preliminary estimate, 5 週實作驗證會有真實數字」

---

## ⚠️ 重要 disclaim

**這是模擬, 不是實作**:
- ✅ 驗證 direction 可行
- ✅ 加速預估的量級
- ✅ Meeting 上讓老師 approve scope
- ❌ 不是論文可用的最終數字 (需 5 週實作)

**Meeting 上用「preliminary estimate」、「上限預估」等字眼**, 別 overclaim.

---

## 🚨 若 log 抓不到

**backup**: 用**手動估算**填 CSV
- 大概記 cliff task 中每個動作花多久
- 用 stopwatch 觀察執行 log
- 或看 output/lego/*/progress.csv (若有)

**手動估算也可用**, meeting 上明講「用觀察值估」即可.

---

## 📅 3 天時間分配

- **Day 1**: 測 script + 抓 log (若能)
- **Day 2**: 產 3 個 task 的 activity_schedule.csv
- **Day 3**: 跑分析 + 產出 1 頁 preview slide

**總 6-8 小時**, 週末 + 一晚就夠.

---

## 🎯 若時間真不夠

**直接用 synthetic**:
- 執行 `python async_tpg_analyzer.py` 就有數字
- Meeting 上明講「synthetic upper-bound estimate」
- 老師會理解, 因為時間短

**Better than nothing** — 有個模擬 baseline 總比空談強.
