# 研究進度總表

**最後更新**: 2026-06-09
**目的**: 一份文件看完「我想做什麼 / 我做到哪 / 我卡在哪」

---

# 🎯 研究目標

## 大方向
**多臂 motion planning 加速** — 在 TPG (Temporal Plan Graph) 範式下,
從 algorithmic 層級補 broad-phase 跟 informed sampling 兩個 gap。

## 兩個 contribution

### C1: Task-Level AABB Pre-filter(已有實作)
- 在 TPG construction 之前,用空間 bounding box 篩掉不可能碰撞的 task pair
- Broad-phase filtering(學界經典術語)
- Algorithmic 層級
- 目標:跟 narrow-phase 加速(VAMP-MR / cuRobo)正交,可疊加

### C2: TPG-Topology-Aware Shortcut Sampling(待設計)
- 用 critical path + AABB overlap + Type-2 edge density + robot utilization
  引導 shortcut sampling
- 對打 mr-shortcut paper 的 random sampling(DTS)
- VAMP-MR 完全沒做這塊 — 我的主 niche

## 時程
- 碩二上(現在)→ 碩二下(2027 春)口試畢業
- 1 年內完成 C1 + C2 + 多臂 scalability 實驗 + paper 投稿

## 投稿 target
- **Realistic 主目標**: RA-L、IROS、ICRA
- **Stretch**: RSS、ICAPS
- **Long shot**: T-RO、AAAI
- **Safe(暖身)**: AAAI WoMAPF Workshop

---

# ✅ 已完成

## Phase 1: APEX-MR 上 C1 (AABB) 完整實作 + 驗證

### 1.1 程式碼改動(在 `code_edit/`)
- `adg.cpp::findCollisionDeps()` 加 AABB pre-filter 邏輯
- `adg.h` 加 atomic counter(box_filtered_pairs / col_hit / col_miss / col_total)
- `instance.h/cpp` 加 `getLinkPositions()` 虛擬函數
- `lego.launch` 加 ROS param: `aabb_enabled`, `aabb_margin`

### 1.2 Sensitivity 實驗(4 任務 × 7 margin × seed=1 鎖死)

| 任務 | Type-2 (baseline) | m=0.05 reduction% | 結論 |
|---|---|---|---|
| cliff (12 積木) | 371 | 77.8% | ✅ 完全保留 Type-2 |
| stairs (14 積木) | 518 | 71.0% | ✅ 差 -2.5% 在 RRT 噪音內 |
| bridge (38 積木) | 890 | 73.6% | ✅ 差 -1.2% |
| rss (47 積木) | 1,051 | 77.6% | ✅ 差 -2.0% |

→ 確認 **m=0.05** 是跨任務通用 default

### 1.3 研究方法收穫
- **發現**: OpenMP 多執行緒 RRT 即使 seed=1 仍有 ~3.5% 隨機性
- **方法論貢獻**: rigorous same-seed control 才能 isolate algorithm effects from RRT noise
- 這個發現本身可寫進 paper 當方法論貢獻

### 1.4 完整文件
- `experiments/EXPERIMENT_LOG.md` §1-3.5(完整實驗紀錄)
- `meetings/RESEARCH_FRAMING.md`(P1/P2/C1/C2 framework 升級)
- `meetings/RELATED_WORK.md`(8 篇 relevant paper 對照)
- `meetings/NEXT_MEETING_SLIDES.md`(報告 slide markdown)

---

## Phase 2: mr-shortcut Framework 接上(本週新增)

### 2.1 環境建置
- ✅ git clone + Docker build(`mr-shortcut-image`)
- ✅ Container 啟動(`mr_shortcut1` @ c66b9c5a09f5)
- ✅ catkin build 8 個 package 成功
- ✅ 解壓完整 paper-grade dataset(156 MB,6 環境)

### 2.2 跑通的 example

| 環境 | 模式 | 結果 |
|---|---|---|
| dual_gp4(2 臂)demo | 現場 RRT | ✅ TPG: 198 nodes / 38 type-2 / 9.7K col_checks |
| panda_four(4 臂)demo | 現場 RRT | ✅ TPG: 1188 nodes / 228 type-2 / 527K col_checks |
| dual_gp4 `build_tpg=true` | 自建 TPG | ✅ 多個 pose pair,最大 198/27/9702 |
| benchmark.py(`load_tpg=true`)| 讀預計算 TPG + shortcut | ✅ 跑通 dual_gp4 5 個 method,~8.5% makespan↓ |
| panda_four_bins demo | 現場 RRT | ❌ RRT 在 2 秒 time limit 內失敗 |

### 2.3 重大發現
- **codebase 跟 APEX-MR 90% 相同**(`findCollisionDeps()` 同名同位置 tpg.cpp:501)
- **AABB 移植難度低**:在 tpg.cpp:504 之後插 ~15 行就能完成
- mr-shortcut 的 TPG 是 per-trajectory(不是 per-task),AABB granularity 要從 task-level 改成 trajectory-level
- 這個 granularity 變化反而**更乾淨支持 c(N) scalability story**
- 程式碼已有 `biased_sample` / `subset_shortcut` flag → 我 C2 可以接這兩個 interface

### 2.4 2 vs 4 臂 scaling 數字(已驗證 super-linear)

| 指標 | dual_gp4 (2 臂) | panda_four (4 臂) | 增長 |
|---|---|---|---|
| ADG nodes | 198 | 1,188 | 6× |
| Type-2 edges | 38 | 228 | 6× |
| Collision checks | 9,702 | 527,459 | **54×** ⚠️ |
| TPG 建構時間 | 0.48 s | 54.05 s | **113×** ⚠️ |

→ 多臂時 broad-phase filter leverage 暴漲,paper hero figure 的根據

---

# ⚠️ 遇到的問題

## P1: VAMP-MR scoop risk(已評估)
- **狀況**: 同 lab(Jiaoyang Li / Philip Huang)出 VAMP-MR @ AAAI 2026 WoMAPF
- **威脅**: 用 SIMD 把 RSS LEGO TPG 建構從 43s 降到 5.3s(8×),贏我 AABB 估算 4 倍
- **處理**:
  - C1 重新定位:不再賣「我比 VAMP-MR 快」,改賣「broad-phase 跟 narrow-phase 正交可疊加」
  - C2 升為主貢獻(VAMP-MR 沒做 informed sampling)
  - 多臂時 AABB 過濾率 c(N) 隨 N 上升,VAMP-MR 不隨 N 變(待驗證)
- **狀態**: ✅ 重新 framing 完成,寫進 Slide 5.6-5.10 + EXPERIMENT_LOG §3.5

## P2: panda_four_bins demo 跑不通
- **狀況**: 4 臂 + bins + 2 秒 RRT time limit 規劃失敗
- **影響**: 拿不到 4 臂 + 障礙環境的 demo 數字
- **目前 workaround**:
  - 用 panda_four(4 臂無障礙)替代,先拿 2 vs 4 scaling 數字
  - 用 build_tpg=true + planning_time_limit:=15 試,可能可行
- **狀態**: ⏳ 待嘗試 planning_time_limit:=15 的 panda_four_bins build_tpg

## P3: mr-shortcut benchmark.py 有 bug
- **狀況**: line 210 `add_planner_processes()` 函式簽名錯,4 args + keyword `id` 衝突
- **影響**: benchmark.py 跑到 panda_two 就 crash,後面 5 環境跑不到
- **修法**: 簡單,把那行多餘的 2 args 移掉
- **狀態**: ⏳ 等需要時再修

## P4: avg.csv 沒記錄 n_type2_pre / n_colcheck_pre
- **狀況**: benchmark.py 的 load_tpg=true 模式不會 record 這兩個 metric
- **原因**: load_tpg=true 跳過 TPG construction → 沒 build → 不計入 col_check
- **解法**:
  - 我 AABB sensitivity 不能用 benchmark.py,要用 build_tpg=true 的 launch 直接跑
  - 像 APEX-MR margin_sensitivity.sh 那種 workflow,自己寫 bash
- **狀態**: ✅ workflow 已釐清

---

# 📋 下一步計畫

## Week 1-2(本週起):AABB 移植到 mr-shortcut

### Task #31: 對照 codebase + 寫 design note
- 看 mr-shortcut tpg.cpp findCollisionDeps(已知在 line 501-573)
- 對照 APEX-MR adg.cpp 720 行附近的 AABB 插入位置
- 寫 1 頁 design note 記錄移植點

### Task #32: 移植 AABB pre-filter
- 在 mr-shortcut tpg.cpp:504 加 robot-trajectory AABB 邏輯
- instance.h/cpp 加 getLinkPositions()(若沒)
- 改 launch file 加 `aabb_enabled` / `aabb_margin` 兩個 arg
- 在 dual_gp4 build_tpg 模式驗證:Type-2 邊不變(safety)+ col_check 下降

## Week 3-4:6 環境 sensitivity + c(N) curve

### Task #33: 跑 c(N) scalability 實驗
- 6 環境(dual_gp4, panda_two, panda_two_rod, panda_three, panda_four, panda_four_bins)
- × 5 margin(0.0, 0.05, 0.10, 0.15, 0.20)
- × seed=1 鎖死
- 收集 reduction% by (N, env, margin)
- 畫 hero figure: reduction% vs N(預期隨 N 上升)
- **若 c(N) 隨 N 下降明顯** → C1 故事撐住
- **若沒下降** → AABB 賣點縮小,火力轉 C2

## Week 5+:C2 設計階段

### Task #34: 設計 Topology-Aware Shortcut Sampling
- Sampling 加權函數設計(用 4 種拓樸資訊)
- 接 mr-shortcut 的 `biased_sample` interface
- 對打 DTS / RR baseline
- 預期 makespan 改善 2-3× 於 random

## Week 5+(平行):投稿準備

### Task #35: 查證 ⚠️ paper 引用 venue
- cuRobo ICRA 2023 ✅ 確認
- VAMP ICRA 2024 ✅ 確認
- 剩下: 國內場域具體 paper(已決定不放)

---

# 🗂️ 重要文件位置

## 程式碼
- `D:\APEX-MR\code_edit\` — APEX-MR 上的 AABB 改動(adg.cpp/h, instance.cpp/h, lego.launch)
- `D:\mr-shortcut\` — mr-shortcut clone(Docker container 內 mount 為 src/mr-shortcut)
- Container: `apex_mr-container`(原 APEX-MR)+ `mr_shortcut1`(新增)

## 實驗紀錄
- `D:\APEX-MR\experiments\EXPERIMENT_LOG.md`
  - §1: 4 任務 baseline
  - §2: 方向 A/B 設計
  - §3.1-3.4: AABB 實作 + sensitivity
  - §3.5: 文獻調查 + 重新定位 + mr-shortcut 安裝

## 研究論述
- `D:\APEX-MR\meetings\RESEARCH_FRAMING.md` — P1/P2/C1/C2 framework
- `D:\APEX-MR\meetings\RELATED_WORK.md` — 8 篇 paper 對照 + 寫作 template
- `D:\APEX-MR\meetings\NEXT_MEETING_SLIDES.md` — 簡報 markdown

## 工具
- `D:\APEX-MR\scripts\margin_sensitivity.sh` — APEX-MR 的 sensitivity 腳本(待 fork 給 mr-shortcut)

---

# 🛠️ 技術環境

## OS / Tools
- WSL Ubuntu 24.04 on Windows 10
- Docker 29.1.3
- ROS Noetic + MoveIt + catkin tools
- GPU: NVIDIA 1080 Ti

## 兩個 Container
- `apex_mr-container`(3aa02732017a)— APEX-MR LEGO assembly
- `mr_shortcut1`(c66b9c5a09f5)— mr-shortcut 多臂 benchmark

## Path Mapping
- `/mnt/d/APEX-MR/` ↔ `D:\APEX-MR\`(主研究)
- `/mnt/d/mr-shortcut/` ↔ `D:\mr-shortcut\`(framework)
- Container 內: `/root/catkin_ws/src/mr-shortcut/`

---

# 📊 關鍵數字記憶

```
APEX-MR LEGO sensitivity(已完成):
  cliff:  Type-2 371,  col_check 977K → AABB 砍 77.8%
  stairs: Type-2 518,  col_check 843K → AABB 砍 71.0%
  bridge: Type-2 890,  col_check 3.0M → AABB 砍 73.6%
  rss:    Type-2 1051, col_check 3.9M → AABB 砍 77.6%

mr-shortcut 2→4 臂 scaling(已驗證):
  col_check: 9.7K → 527K  = 54× 增長
  TPG 時間: 0.48s → 54s    = 113× 增長

VAMP-MR 在 RSS LEGO(對手數字):
  TPG 建構: 43s → 5.3s = 8× 加速(SIMD)
  我估算 AABB: 43s → ~23s = 2× 加速
  → 速度上我輸 VAMP-MR
  → 但 broad-phase × narrow-phase 可疊加(待 combined 實驗)
```

---

# 🎬 對應到 paper structure

```
Introduction:
  - Multi-arm motion planning 需求增加
  - TPG 範式 + 兩個 scalability bottleneck (P1, P2)
  - 我們 C1 + C2 對應

Related Work:
  - Implementation acceleration: VAMP / cuRobo / VAMP-MR(narrow-phase)
  - MAPF TPG: BTPG / Streamlining ADG
  - Multi-arm assembly: Hartmann / APEX-MR
  - Shortcut benchmarks: mr-shortcut

Method:
  Section 3: C1 — Task-Level AABB Pre-filter
  Section 4: C2 — Topology-Aware Shortcut Sampling

Experiments:
  - 4 LEGO 任務(APEX-MR base)— sensitivity + scaling
  - mr-shortcut 6 多臂環境 — c(N) scalability curve
  - 與 VAMP-MR / DTS 對比(combined speedup)

Conclusion:
  - 我們補完 algorithmic broad-phase 跟 informed shortcut 兩個 gap
  - Future work: Real-time / Online incremental TPG
```
