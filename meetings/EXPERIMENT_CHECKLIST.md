# 🧠 實驗前必看 Checklist (Claude 給自己的筆記)

**每次跑實驗、寫 slide、報 number 前都要重讀這個檔**。這是過去被 Roy catch 過的錯誤總集, 別再犯。

---

## 📋 跑實驗前 (Pre-Experiment)

### 1. 檢查所有 tuning flag 才 claim "演算法 fail"
**教訓**: bridge, stairs_rotated 我一度 claim "VAMP INFEASIBLE 是演算法限制", 結果加 `--optimize-poses` 就能解, 差點在 meeting 被打臉。

**Rule**: claim "X framework 不能解" 前, 必須跑至少這些組合:
- default (無 flag)
- default + `--optimize-poses`
- default + `--optimize-poses --no-optimize-brickseq`
- 加長 planning-time (30s → 60s → 120s)
- 換 seed (1, 2, 3)

**Log 讀清楚**: `Status: Infeasible` (ILP 真 fail) vs `Missing steps file` (setup 錯) vs `Goal pose in collision` (goal state 撞, 真限制) vs `Failed to plan` (RRT 沒收斂, 可能只是慢) — **不同錯誤代表不同意義**, 別混淆。

### 2. 確認 code 真的有跑 (counter / env var 檢查)
**教訓**: Phase 2 code 有 wire 好但 counter 從沒 increment (`.fetch_add` 忘寫), 加上 env var `KDS_ENABLED=1 VAMP_KDS_ENV=dual_gp4` 沒設 → code 直接跳過。花了幾週懷疑 "tune 不好", 其實根本沒跑。

**Rule**: 每次改 code 加新 counter 或 optimization:
1. 檢查 counter 有沒 `.fetch_add()` (不是只 `.load()`)
2. 檢查 env var 是否設對 (`env | grep KDS`)
3. 跑一個 minimal test 看 counter > 0
4. 才跑完整 benchmark

### 3. 確認 CSV 資料源 & 欄位對應
**教訓**: Slide 5 用 wall_clock csv (73.8% 平均), Slide 6 用 all_scenes csv (78-83%), 兩個 slide 數字對不起來被 catch。

**Rule**: 
- 每個 slide 標註 CSV 檔名 + 欄位
- 跨 slide 的相同 metric 必須來自同一個 CSV
- 用 grep/awk 驗證 CSV 欄位含義, 別假設

---

## 📊 寫 Slide / 講稿前 (Pre-Slide)

### 4. 每個數字都要能追到 CSV
**教訓**: 我 fabricate 過 85.5% avg / 91.5% big_chair, 完全對不上任何 CSV, Roy 罵 "你他媽的確定好 你這些數字跟簡報的完全不一樣啊"。

**Rule**: 
- **禁止** placeholder number, 禁止 "大概"
- 每個 number 寫進 slide 前, 打開 CSV 手算一次
- 用 `awk` / `python -c` 重算 average, 別靠記憶
- 特別注意 pooled speedup: **總 baseline / 總 KDS**, 不是 speedup 平均

### 5. Speedup 計算方式要對
**教訓**: Route C 1.17× vs 1.29× 兩個數字打架。1.17× 是 per-task speedup 平均, 1.29× 是 pooled (總時間相除)。VAMP-MR 論文用 pooled, 我要跟。

**Rule**: 
```
pooled speedup = sum(baseline_time) / sum(kds_time)
per-task avg speedup = mean(baseline_i / kds_i)
```
兩個不同, 選一個 report, 用哪個要明確。**別混用**。

### 6. Coverage / 分母搞清楚
**教訓**: 我把 4 個 fail 誤讀成 4 個 success, 算出 100% vs 36%, 結果真相是 100% vs 82%。整整弱化了 46 個百分點的優勢差距。

**Rule**: 
- Coverage 分子/分母要顯式寫: "9/11 = 82%"
- 別直接記百分比, 記個數
- 每個 fail 標原因 (INFEASIBLE / PLAN_FAIL / TIMEOUT), 不要一律歸類

---

## 🎯 對 SOTA / 跨 framework 比較前 (Pre-Comparison)

### 7. 對手 framework 也要 tune 過才公平
**教訓**: 我用 APEX+KDS 全 tune, 但 VAMP 用 default 沒開 `--optimize-poses`, 就 claim VAMP 不能解 → 不公平比較。

**Rule**: 
- 對手 framework 至少用它自己 README / paper 建議的 flag 組合
- 別當作 default 就是 SOTA — SOTA paper 的 number 通常是 tune 過的
- 若對手真的比自己好, 也要誠實 report

### 8. 別假設 error message 的意思
**教訓**: 看到 "Missing steps file" 以為是 setup 問題, 實際是前面 ILP infeasible 導致沒 output file。看到 "Failed to plan" 以為是演算法限制, 實際是 goal collision 或 timeout。

**Rule**: 每個 error 都要:
1. 找到 root cause log (通常 error 前 20-30 行)
2. Grep source code 看 error 何時 raise
3. 才 claim "這是 X 原因"

---

## 🔬 論文 / meeting defense 前 (Pre-Defense)

### 9. 每個 claim 準備反駁題
每寫一個 claim (e.g. "VAMP 真 fail 2 個"), 立刻自問:
- 「advisor 會怎麼攻?」
- 「我有沒有測過 counter-example?」
- 「數字來源是不是最新的?」

### 10. 版本標號 & 時間戳
**教訓**: v10 → v37 → v38 反覆改, 容易把舊 slide 帶進 meeting。

**Rule**: 
- Slide 檔名帶版號 (v37, v38)
- 每次改動的重點寫進 meeting notes
- meeting 前一晚重新開最新版檢查一遍

---

## 🚀 特定 experiment quick reference

### VAMP-MR (mr_shortcut1 container)
- **binary**: `mr_planner_lego_assign` (ILP), `mr_planner_lego_plan` (motion)
- **關鍵 flag**: `--optimize-poses`, `--no-optimize-brickseq`, `--planning-time N`, `--shortcut-time N`, `--seed N`
- **container**: mr_shortcut1
- **known infeasible (真)**: fish_high (ILP), faucet (goal in collision)
- **需 --optimize-poses 才能解**: bridge, stairs_rotated

### APEX-MR (apex_mr-container)
- **container**: apex_mr-container (3aa02732017a)
- **Phase 2 env vars**: `KDS_ENABLED=1 VAMP_KDS_ENV=dual_gp4`
- **Phase 2 counter**: `phase2_skipped_waypoints_` (要 `.fetch_add()` 不是只 `.load()`)
- **planning_time_limit**: 30s (LEGO), big_chair 需 60s+
- **timeout**: 200s
- **seeds**: 1, 2, 3
- **LEGO 11 tasks**: cliff, stairs_rotated, bridge, faucet, vessel, R, S, big_chair, fish_high, guitar, rss

### 主要 CSV 資料源 (D:\APEX-MR\meetings\)
- `wall_clock_comparison_2026_07_22.csv` — baseline vs KDS wall-clock (Slide 5)
- `ablation_2026_07_23.csv` — T1/T2/T3 ablation (Slide 6, 7)
- `vamp_lego_apples_to_apples_2026_07_28.csv` — 3-way SOTA (Slide 8)
- `sensitivity_2026_07_29.csv` — capsule radii sweep
- `/tmp/phase2_test_3s/results.csv` (in apex container) — Phase 2 on/off

---

## 🎬 每次開始新 experiment session 的 SOP

1. **開啟這個 checklist**, 從頭讀一次
2. 用 `docker ps` 確認 container 都在跑
3. 用 `env | grep KDS` 確認環境變數
4. 跑 minimal smoke test 確認 code path 有 hit
5. 才 batch 跑完整 benchmark
6. 每個 number 寫進 slide 前, 打開 CSV **手算一次**
7. Slide 生完, 用 python-pptx / libreoffice 重讀確認 layout 沒破

---

**Last updated**: 2026-08-04
**主要教訓來源**: 8/7 meeting prep 過程 (SLIDES_0807 v10 → v38)
