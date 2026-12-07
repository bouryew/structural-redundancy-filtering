# AABB Pre-filter — mr-shortcut Port v1

**Date**: 2026/06/22(Week 1 開工)
**Author**: Roy
**Status**: ✅ Code 寫完,**未編譯測試**(待 Docker 環境)

---

## 1. 變動範圍 — 3 個檔案,~140 行新增

| 檔案 | 改動 | 行數 |
|---|---|---|
| `include/instance.h` | 加 `getLinkPositions` virtual + override 宣告 + `<array>` include | +12 |
| `src/instance.cpp` | 實作 `MoveitInstance::getLinkPositions` | +18 |
| `src/tpg.cpp` | 加 `TaskAABB`、`computeTrajectoryAABB`、修改 `findCollisionDeps` + `findCollisionDepsParallel` + log | +110 |

---

## 2. 設計選擇:**Trajectory-level**(不是 task-pair level)

### 為什麼換 granularity?
```
APEX-MR 用 task-pair level AABB:
   每個 robot 有多個 task (LEGO 組裝有 pick / place sub-tasks)
   AABB 對「兩個 task」算 box, 一次過濾一對 task

mr-shortcut 沒有 task 抽象:
   每個 robot 只有「一條連續軌跡」(linked list of nodes)
   沒有 task 可以 pair → task-pair level 不適用

我的選擇: trajectory-level
   每個 robot 一個整條軌跡的 swept AABB
   過濾整個 (i, j) robot pair (一次過濾 N² 個 collision check)
```

### Trade-off
| | Trajectory-level (v1) | Time-windowed (v2) | Per-config (VAMP-MR 風格) |
|---|---|---|---|
| **粗度** | 最粗 | 中等 | 最細 |
| **過濾率上限** | 低 (多臂工作區常重疊) | 中 | 高 |
| **計算成本** | O(N) AABB 算 | O(N×K) | O(N×T) |
| **適配 mr-shortcut 難度** | ✅ 簡單 | 中等 | 困難 |
| **Novelty** | ⚠️ 較弱 | ✅ 強 | ❌ 跟 VAMP-MR 一樣 |

→ **若 v1 過濾率 ≥ 50% 多臂仍 work,直接用**
→ **若 v1 過濾率 < 50%,升級 v2 (time-windowed)**

---

## 3. 程式碼結構

### 元件 ① `TaskAABB` struct(tpg.cpp:22-45)
6 個浮點數的 box + `expand()` + `overlaps(margin)`,**完全照搬 APEX-MR**。

### 元件 ② `computeTrajectoryAABB`(tpg.cpp:48-61)
```cpp
static TaskAABB computeTrajectoryAABB(NodePtr start_node, NodePtr end_node,
                                      std::shared_ptr<PlanInstance> instance);
```
從 start_node 沿 `Type1Next` 走到 end_node,每個 node 算 FK 拿 link positions,膨脹 box。

### 元件 ③ `MoveitInstance::getLinkPositions`(instance.cpp)
```cpp
std::vector<std::array<double,3>> MoveitInstance::getLinkPositions(const RobotPose& pose) {
    // setJointGroupPositions(pose) → updateLinkTransforms()
    // for each link: getGlobalLinkTransform → translation.xyz
}
```
**完全照搬 APEX-MR**,只改 namespace。

### 元件 ④ 過濾插入點(tpg.cpp findCollisionDeps & findCollisionDepsParallel)
```cpp
for (int i = 0; i < num_robots_; i++) {
    for (int j = 0; j < num_robots_; j++) {
        if (i == j) continue;

        // ⭐ NEW: AABB pre-filter
        if (aabb_enabled) {
            TaskAABB box_i = computeTrajectoryAABB(start_nodes_[i], end_nodes_[i], instance);
            TaskAABB box_j = computeTrajectoryAABB(start_nodes_[j], end_nodes_[j], instance);
            if (!box_i.overlaps(box_j, aabb_margin)) {
                g_box_filtered_pairs_++;
                continue;  // 跳過整個 (i,j) robot pair
            }
        }

        // existing checkCollision inner loop ...
    }
}
```

### 元件 ⑤ ROS param(同 APEX-MR)
```bash
roslaunch ... aabb_enabled:=true aabb_margin:=0.05
```

### 元件 ⑥ 統計 + log
file-scope `std::atomic<long>` counters,init 結束時 log:
```
AABB pre-filter: filtered 8 / 12 robot pairs (66.67%)
```

---

## 4. 並行版本的小心眼

`findCollisionDepsParallel` 用 OpenMP `#pragma omp for collapse(2)`。

**問題**: `instance->getLinkPositions` 內部會 `setJointGroupPositions` → 改動 `kinematic_state_`,**不確定 thread-safe**。

**解決**: 在 OMP loop 外**預先算所有 robot 的 trajectory AABB**,存進 `std::vector<TaskAABB> robot_aabbs(num_robots_)`,並行 loop 只讀不寫。

---

## 5. 還沒做的事

```
⏳ 編譯測試 (要在 docker)
⏳ dual_gp4 sanity check (預期 prune rate ≥ 70%)
⏳ panda_two / panda_three / panda_four_bins 多臂測試
⏳ c(N) curve (N=2,3,4,6,8)
⏳ margin sensitivity ablation (m=0.025, 0.05, 0.075, 0.1)
⏳ wall-clock time profile
```

---

## 6. 預期可能踩到的雷

| 風險 | 原因 | 解法 |
|---|---|---|
| 編譯錯誤 | `std::array` 未 include | ✅ 已加 `<array>` |
| 編譯錯誤 | `ros::NodeHandle` 未 include | ✅ 已加 `<ros/ros.h>` |
| 編譯錯誤 | `<atomic>` 未 include | ✅ 已加 `<atomic>` |
| FK 算錯 | `setJointGroupPositions` 用錯 group name | ⚠️ 用 pose.robot_name,需驗證 |
| Thread race | `getLinkPositions` 不 thread-safe | ✅ 並行版預先算 AABB |
| 過濾率太低 | 多臂工作區重疊太多 | ⚠️ 升級到 time-windowed v2 |
| margin 5cm 不夠 | mr-shortcut 場景跟 APEX-MR 不同 | ⚠️ 跑 sensitivity ablation 找新甜點 |

---

## 7. 給老師 6/26 meeting 的 talking points

```
1. ✅ 已實作完整: 3 個檔案改動 ~140 行
2. ⚠️ 設計改變: task-pair → trajectory-level
   (因為 mr-shortcut 沒有 task 抽象)
3. 📝 Novelty 重新定位:
   原: "task-pair level swept-volume AABB"
   新: "trajectory-level swept-volume AABB pre-filter for multi-arm TPG"
   → 補一條: 若過濾率不夠, 升級到 time-windowed (Novelty 升級)
4. ⏳ 下週工作: 編譯 + dual_gp4 sanity + 多臂 c(N) curve
5. 🎯 投稿目標仍待老師決定 (見 SUBMISSION_PLAN.md)
```

---

## 8. Files 改動位置 (diff hint)

```
mr-shortcut/include/instance.h
  +37        #include <array>
  +194-200   PlanInstance: virtual std::vector<std::array<double,3>> getLinkPositions(...) { throw ... }
  +286       MoveitInstance: virtual ... getLinkPositions(...) override;

mr-shortcut/src/instance.cpp
  +102-119   MoveitInstance::getLinkPositions implementation

mr-shortcut/src/tpg.cpp
  +3-5       includes (#include <atomic>, <limits>, <ros/ros.h>)
  +22-65     TaskAABB struct + computeTrajectoryAABB + atomic counters
  +559-568   log AABB stats in TPG::init
  +574-585   findCollisionDeps: read ROS param
  +593-604   findCollisionDeps: AABB pre-filter at (i,j) loop
  +674-690   findCollisionDepsParallel: read ROS param + 預算 AABB
  +713-720   findCollisionDepsParallel: AABB pre-filter at (i,j) loop
```

---

## 9. 下次 commit message (建議)

```
[mr-shortcut] Add trajectory-level AABB pre-filter for multi-arm TPG

- Add getLinkPositions API to PlanInstance / MoveitInstance
- Add TaskAABB struct + computeTrajectoryAABB helper
- Insert AABB pre-filter at (i,j) outer loop in
  findCollisionDeps and findCollisionDepsParallel
- Read aabb_enabled / aabb_margin from ROS param
  (default: enabled=true, margin=0.05m)
- Log prune rate stats in TPG::init

Note: granularity is trajectory-level (not task-pair level)
because mr-shortcut has no Activity/Task abstraction.
```
