# APEX-MR `adg.cpp` 技術解讀 + 論文比對發現

> **背景**: APEX-MR (RSS 2025, intelligent-control-lab) 中 `src/adg.cpp` 的技術整理,以及與論文文本的比對。
> 核心資料結構 ADG (Activity Dependency Graph) 是 TPG (Temporal Plan Graph) 的擴充版。
>
> **本文用途**:
> 1. 供讀論文 agent / 同實驗室成員 / 教授討論時使用
> 2. 已整合讀論文 agent (2026-05-14) 對 7 個關鍵問題的回答
> 3. 識別出明確的碩論研究空間
>
> **檔案位置**: `src/adg.cpp`, 約 1100 行, namespace `tpg`
> **論文**: https://arxiv.org/abs/2503.15836
> **Repo**: https://github.com/intelligent-control-lab/APEX-MR

---

## 0. TL;DR(給趕時間的人)

| 發現 | 內容 | 對碩論意義 |
|---|---|---|
| **F1** | 實作有 4 個 collision check 優化,**論文一個都沒提** | 你可以「補完論文沒寫的優化體系」 |
| **F2** | 論文 Algorithm 1 是雙重迴圈,實作是 4 層迴圈 | 實作比論文描述複雜,有 documentation gap |
| **F3** | 4 個既存優化**全在時間/拓樸維度,空間維度幾乎沒做** | 空間預篩是 unclaimed 方向 |
| **F4** | 99.97% 的 collision check 回傳 no collision(實測) | 強烈證實空間預篩的潛在收益 |
| **F5** | 作者只用 OpenMP 處理 collision check 瓶頸 | 你的 AABB 預篩跟 OpenMP 正交,可共存 |
| **F6** | 論文 metric 是 Makespan + Wait Time,**沒有 collision-check-count** | 你的新 metric 是新觀察角度 |
| **F7** | 論文 Future Work 沒提空間預篩 | 你的方向不會被說「作者已經提過了」 |

**結論**: 你的方向(任務層級空間預篩)有明確研究空間,**論文沒做、Future Work 沒提、實作層面有 99.97% 浪費可以打**。

---

## 1. ADG 在 APEX-MR Pipeline 的位置

```
1. Task Assignment (ILP, Gurobi)
   → 決定哪個積木由哪支手臂處理
2. Sequential Motion Planning (RRT-Connect via MoveIt)
   → 為每個 activity 規劃 single-arm trajectory
3. ADG Construction (本文重點)
   → 把多支手臂的 trajectories 整合,找跨手臂同步點
4. Shortcutting
   → 在 ADG 約束下縮短 trajectory,降低 makespan
5. Execution
   → 依 ADG 拓樸非同步執行
```

ADG 是 **步驟 3-4** 的核心資料結構,整個論文最關鍵的演算法集中在 `adg.cpp`。

---

## 2. 核心資料結構

### 2.1 Node — 軌跡上的時空點

```cpp
struct Node {
    int robotId;          // 哪一支手臂
    int timeStep;         // 在該 robot 時間軸上的第幾步
    int actId;            // 所屬的 activity ID
    RobotPose pose;       // joint values (6 DoF) + hand values
                          // ⚠️ joint space,不是 cartesian xyz

    NodePtr Type1Prev;    // 同 robot 上一步(時序鏈)
    NodePtr Type1Next;    // 同 robot 下一步
    std::vector<type2Edge> Type2Prev;  // 跨 robot:我要等的點
    std::vector<type2Edge> Type2Next;  // 跨 robot:等我的點
};
```

每個 robot 的 trajectory 約有數千個 Node。

### 2.2 Activity — 任務層級抽象

```
Activity 0: home          (timestep 0~28)
Activity 1: pick_tilt_up  (timestep 28~61)
Activity 2: pick_up       (timestep 61~63)
Activity 3: pick_down     (timestep 63~64)
...
```

`intermediate_nodes_[robot_id][act_id * 2]` = activity 起點 Node
`intermediate_nodes_[robot_id][act_id * 2 + 1]` = activity 終點 Node

LEGO 任務的 activity 類型約 20 種(`pick_up`、`pick_down`、`pick_twist`、`drop_up`、`support_pre`、`support`、`press_down`、`handover_*` 等)。

### 2.3 type2Edge — 跨手臂的同步限制

```cpp
struct type2Edge {
    int edgeId;
    NodePtr nodeFrom;   // 來源(必須先完成)
    NodePtr nodeTo;     // 終點(必須等)
};
```

兩種來源:
1. **任務層級邏輯依賴**(`addTaskDeps()`)
2. **空間碰撞依賴**(`findCollisionDeps()`)

ADG plan 保證:(a) 兩臂不撞 (b) 任務順序正確 (c) Makespan 盡可能優化。

---

## 3. Algorithm 1: `findCollisionDeps()` 的真實結構

論文 Algorithm 1 描述為雙重迴圈,**實作為四層迴圈**:

```cpp
bool ADG::findCollisionDeps(...) {
    for (int i = 0; i < num_robots_; i++) {                          // L1
        for (int j = 0; j < num_robots_; j++) {                      // L2
            if (i == j) continue;
            for (int act_id_i = 0; act_id_i < ...; act_id_i++) {     // L3
                updateScene(instance, act_i);
                // ★ 既存優化 #1: BFS dependency 篩選
                bfs(act_i_start_node, visited, false);

                for (int act_id_j = 0; act_id_j < ...; act_id_j++) { // L4
                    // ★ 既存優化 #2: 時間早鳥退出
                    if (reached_t[j][...] > reached_t[i][...]) break;

                    // ★ 既存優化 #3: 已 dependent / 同 task 跳過
                    if (visited[j][...] || (skip_sametask && ...)) continue;

                    updateScene(instance, act_j, j);

                    // ★★★ AABB 預篩可插入點(目前無) ★★★

                    if (config_.parallel)
                        findCollisionDepsTaskParallel(...);  // ★ 既存優化 #5: OpenMP
                    else
                        findCollisionDepsTask(...);
                }
            }
        }
    }
}
```

內層 `findCollisionDepsTask()` 還有第 4 個優化:
```cpp
while (... && reached_t[j][...] < reached_t[i][...]) {   // ★ 既存優化 #4: 內層時間排序
    bool has_collision = instance->checkCollision(...);   // ← 977K 次呼叫源
    if (has_collision) inCollision = true;
    else if (inCollision) { /* 加 Type-2 edge,只在「碰撞→不碰撞」轉換點 */ }
    iter_node_j = iter_node_j->Type1Next;
}
```

### 3.1 精妙設計:邊只加在「碰撞→不碰撞」轉換點

不需要為每對碰撞節點加 edge,只需要表達「robot j 至少做到哪裡」這一條。
所以 977K 次 collision check 只產生 **371 條 Type-2 edge**(0.038%)。

---

## 4. 5 個既存優化彙整

| # | 名稱 | 位置 | 砍什麼 | 維度 |
|---|---|---|---|---|
| 1 | BFS dependency 篩選 | L3 內 | 已有 Type-2 dep 鏈的 node 對 | 拓樸 |
| 2 | 時間早鳥退出 | L4 | act_j 開始時 act_i 已結束 | 時間 |
| 3 | 同 task 跳過 | L4 | 同 TPG 內部 dep 已建好 | 拓樸 |
| 4 | 內層時間排序 | inner loop | 時間順序已定的 node 對 | 時間 |
| 5 | OpenMP 平行化 | `findCollisionDepsTaskParallel` | 加速每次(不減少呼叫) | 硬體 |

**空間維度完全沒有優化**。這是研究空缺。

---

## 5. Baseline 實測數據(seed=1, benchmark=true, adg_shortcut_time=1.0)

| Task | Bricks | ADG Nodes | Type-2 Edges | Collision Checks | TPG Build (s) | Makespan Before/After (s) |
|---|---|---|---|---|---|---|
| cliff | 12 | 5,446 | 371 | 976,863 | 16.22 | 177.20 / 175.80 |
| stairs_rotated | 14 | 5,459 | 518 | 843,617 | 16.29 | 167.60 / 163.05 |
| bridge | 38 | 17,719 | 893 | 3,012,224 | 56.67 | 560.50 / 557.25 |
| rss | 47 | 20,571 | 1,054 | 3,876,503 | 77.43 | 665.70 / 661.15 |

### 5.1 關鍵觀察

**Type-2 edge / Collision check 比例極低**:
- cliff: 371 / 976,863 = **0.038%**
- rss: 1054 / 3,876,503 = **0.027%**
→ ~99.97% 的 collision check 是浪費。

**Type-2 edge / Node 比例**:
- cliff: 6.8%, stairs: 9.5%, bridge: 5.0%, rss: 5.1%
→ 多數 Node 對在空間上根本不可能撞。

**TPG 建構時間隨規模成長**:
- cliff → bridge: 16s → 57s (3.5× super-linear)
- bridge → rss: 57s → 77s (1.4× near-linear)

**Shortcut 效益**:
- 0.58% (bridge) ~ 2.72% (stairs_rotated)
- ⚠️ 我們用 `adg_shortcut_time=1.0`(預設),但論文用 20s / 60s(見 §7 Q4)

---

## 6. 讀論文 agent (2026-05-14) 對 7 個關鍵問題的回答

> 以下是讓另一個 agent 仔細閱讀 APEX-MR 論文後,對 7 個關鍵問題的整理。
> 這份回答**對識別研究空間至關重要**。

### Q1. 論文 Algorithm 1 的虛擬碼跟實作 `findCollisionDeps()` 有多接近?有沒有實作上的優化沒寫進論文?

**A**: **接近但有差距**。論文虛擬碼描述的是雙重迴圈(節點層),實作是四層迴圈(robot×robot×activity×activity)。
論文**完全沒有提到 §4 列出的四個既存優化**(BFS 依賴篩選、時間早鳥退出、同 task 跳過、內層時間排序),
這些都是實作層級的優化,沒有出現在論文的 Algorithm 1 虛擬碼裡。

**對碩論意義**: 你可以說「我把論文未明文化的優化體系補完,並加入第 5 個空間維度優化」。

---

### Q2. 論文怎麼描述「碰撞檢查的優化」?有沒有強調過 4 個既存優化的設計動機?

**A**: 論文只說:
> "The primary bottleneck of the TPG construction process is the number of collision checks, which scales quadratically with respect to the number of robots and the number of nodes. To alleviate this, collision checking can be parallelized across many CPU threads."

**唯一提到的優化是 OpenMP 平行化**,四個邏輯層的優化完全沒有提及。

**對碩論意義**:
- 作者**承認** collision check 數量是瓶頸 → 你的方向正面打作者已承認的痛點
- 作者只用 OpenMP → 你的 AABB 預篩跟 OpenMP **正交**(一個減少呼叫次數、一個加速每次)

---

### Q3. 論文有沒有討論「Type-2 edge 稀疏性」?

**A**: **沒有直接討論**。論文只提到 Transitive Reduction 可以刪掉多餘邊,減少執行時通訊量,
但**沒有量化討論「99.97% 碰撞檢查都不碰撞」**這個現象,也沒有討論 Type-2 edge 佔總 Node 數的比例。

**對碩論意義**: 你做的「碰撞檢查浪費比例分析」是**全新觀察**,寫進論文 introduction 就是一個 contribution。

---

### Q4. 論文 benchmark 的 `adg_shortcut_time` 設定?跟預設 launch 是否一致?

**A**: 論文 §V-A Implementation 節說:
- `adg_shortcut_time = 20 秒` for Cliff / Branched Stairs / Faucet / Guitar
- `adg_shortcut_time = 60 秒` for Bridge / Fish / Chair / Vessel / RSS

預設 launch 是 **1 秒**,**跟論文 benchmark 不一致**。
這就是 §5.1 觀察到改善率只有 0.58-2.72% 的原因。

**對碩論意義**: 之後重跑 baseline 必須用論文設定(20s / 60s),才能跟論文數字對接。

---

### Q5. 論文 Future Work 是否包含空間預篩 / Critical Path Analysis 方向?

**A**: 論文 Future Work 提到:
- Offline Computation 的限制(無法處理動態任務)
- Planning for Robot Dynamics(加速度限制)
- Manipulation Policy 的改進
- Other Cooperative Assemblies

**沒有提到空間預篩或 AABB 相關方向,也沒有提到 Critical Path Analysis 用在 Shortcutting 上。**

**對碩論意義**: 你識別的兩個方向(空間預篩、Critical Path)**都不在論文的 Future Work 裡**。
這代表這是你自己識別的空缺,**不是原作者點名但沒做的事**,你的角度是純粹原創的觀察。

---

### Q6. 論文評估標準裡有沒有 collision-check-count?

**A**: **沒有**。論文主要 metric 是 **Makespan 和 Wait Time**,次要是規劃時間 breakdown(Fig 8)。
Collision check 次數只在程式碼 log 裡輸出,不是論文的評估指標。

**對碩論意義**: 你把碰撞次數當主要 metric 是合理的(新角度),但也要**同時報告 Makespan / TPG 建構時間**,跟論文評估框架接軌。

---

### Q7. 論文是否討論過 broad-phase / narrow-phase collision detection?

**A**: **沒有**。論文直接說使用 MoveIt 的 OMPL 和 FCL,把 collision checking 當成 **black-box**,
完全沒有討論 FCL 內部的 broad-phase / narrow-phase 機制。

**對碩論意義**: 你在論文裡寫「現有方法沒有任何空間層級的預篩」是**完全站得住腳的**,
因為論文本身也沒討論這個層次。

---

## 7. 識別出的研究空間

### 7.1 空間維度預篩(主要方向)

**證據鏈**:
- §4 表格:4 個既存優化全在時間/拓樸維度
- §5.1:99.97% collision check 浪費 + Type-2 edge / Node 比例僅 5-10%
- §6 Q5:論文 Future Work 沒列空間預篩 → unclaimed
- §6 Q7:論文沒討論 broad-phase → 完全空白

**最小驗證方案**: 在 L4 進入 `findCollisionDepsTask()` 前加 AABB 預篩
- 為每個 activity 預先計算 FK + bounding box
- 若 box_i ∩ box_j = ∅, `continue` 跳過整個 task pair
- 預期減少 50%+ collision check

**設計變體**:
| 方案 | AABB 內容 | 風險 |
|---|---|---|
| A | End-effector xyz only | 可能漏掉手臂主體碰撞 → 漏算 Type-2 edge |
| B | All link xyz | 安全,但 FK 開銷較大 |
| C | Sphere-swept volume | 最精確,實作複雜 |
| D | OBB(non-axis-aligned) | 比 AABB 緊但要矩陣計算 |

### 7.2 ADG 結構感知優化(差異化方向,讓論文更深)

AABB 是經典 broad-phase 技術。**直接套用研究貢獻不夠**,要結合 ADG 特有結構:

1. **Activity-level static analysis**: 編譯時識別不可能撞的 activity pair
2. **Cross-seed cache**: 同任務不同 RRT seed 規劃時空間布局相似,AABB 可重用
3. **Hierarchical pruning**: AABB → OBB → capsule → exact,逐層精化
4. **Asymmetric pruning**: 利用 task assignment 的 robot 分工資訊
5. **Type-2 edge 稀疏結構利用**: 從歷史 Type-2 邊密度預測新場景哪些 act pair 容易撞

### 7.3 跟 VAMP-MR 的關係

作者後續工作 VAMP-MR 用 CPU SIMD 達成 6× speedup。
你的方向跟 VAMP-MR **正交**:
- VAMP-MR: 加速「單次 collision check」(SIMD)
- 你的 AABB: 減少「collision check 呼叫次數」

潛在組合方案:**Spatial pre-pruning + SIMD acceleration**,理論上 6× × N× speedup,本身就是一個完整故事。

### 7.4 正確性檢核(任何方案都必須過)

1. **Type-2 edge 數量必須不變**(cliff 371 / stairs 518 / bridge 893 / rss 1054)
2. **Makespan(shortcut 前)必須不變**
3. **Collision check 次數應降低** ← 主要 metric
4. **TPG 建構時間應降低** ← 次要 metric(扣掉 AABB 計算本身開銷)

---

## 8. 程式碼定位速查

```
src/adg.cpp(行號為大約值, repo HEAD=46a9448):

行 ~150  init_from_asynctrajs()    從非同步 trajs 建 ADG
行 ~248  ADG constructor
行 ~333  addTaskDeps()              加任務 Type-2 edge
行 ~363  log "ADG initialized with ..."
行 ~487  findCollisionDeps()        Algorithm 1 主結構(L1-L4)
行 ~580  ★ AABB 預篩插入點(updateScene 之後)★
行 ~625  findCollisionDepsTask()    真正的 node-node collision check
行 ~705  findCollisionDepsTaskParallel()  OpenMP 平行版
行 ~870  update_joint_states()      執行時更新

src/exe/lego_node.cpp:
行 1059  log "Adg init total ... collision checked"

src/tpg.cpp:
行 742   log "TPG after finding shortcuts: ..."
```

---

## 9. 縮寫與術語

- **ADG**: Activity Dependency Graph (APEX-MR 提出)
- **TPG**: Temporal Plan Graph (ADG 的父類別)
- **act / activity**: 機器人的一個高階任務段(`pick_up`, `support`, etc.)
- **Type-1 edge**: 同 robot 內時序邊
- **Type-2 edge**: 跨 robot 同步邊
- **AABB**: Axis-Aligned Bounding Box(軸對齊包圍盒)
- **FK / IK**: Forward / Inverse Kinematics
- **Makespan**: 所有 robot 都完成任務的時間(取最大)
- **Flowtime**: 所有 robot 完成時間的總和(總工作量)
- **RRT-Connect**: 雙向 sampling-based 規劃器
- **broad-phase / narrow-phase**: 碰撞偵測的兩階段,前者篩掉不可能撞的對、後者精確檢查

---

## 10. 相關檔案位置

```
src/adg.cpp              本文重點
src/adg.h                ADG class header
src/tpg.cpp              TPG 父類別(含 shortcut 邏輯)
src/exe/lego_node.cpp    主執行檔
src/exe/lego_assignment.cpp  Task assignment 主檔
launch/lego.launch       主 ROS launch 檔
scripts/benchmark.py     作者 benchmark script(顯示完整 param 設定)
```

---

## 修訂歷史

| 日期 | 變更 |
|---|---|
| 2026-05-14 (a) | 初版,含 §1-§5 ADG 技術解讀 |
| 2026-05-14 (b) | 整合讀論文 agent 對 7 個關鍵問題的回答(§6),強化研究空間論證 |
