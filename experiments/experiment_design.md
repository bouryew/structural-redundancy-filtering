# 實驗設計:三個小實驗

> 來自 meeting 後的任務說明書(2026-05-13 收到)。
> 工作區進度見 [`STATUS.md`](./STATUS.md),baseline 數字見 [`baseline_results.md`](./baseline_results.md)。

---

## 實驗一:Baseline 數據收集
**何時做:** 現在,這週內完成
**需要:** Docker 環境、APEX-MR 已能跑

### 步驟

在 Docker 裡依序跑以下四個任務:

```bash
# 每個任務都要跑這兩個指令
roslaunch apex_mr lego_assign.launch task:=cliff
roslaunch apex_mr lego.launch task:=cliff

roslaunch apex_mr lego_assign.launch task:=branched_stairs
roslaunch apex_mr lego.launch task:=branched_stairs

roslaunch apex_mr lego_assign.launch task:=bridge
roslaunch apex_mr lego.launch task:=bridge

roslaunch apex_mr lego_assign.launch task:=RSS
roslaunch apex_mr lego.launch task:=RSS
```

### 要記錄的數字

從 log 找這幾行:

```
Adg init total XXXXXX collision checked         ← 碰撞次數
ADG initialized ... in XX.XXs                   ← TPG 建構時間
Makespan: XXX Wait Time XXX                     ← 執行時間
TPG after finding shortcuts: makespan XXX s     ← shortcut 後
```

### 結果表格

| 任務 | 積木數 | 碰撞次數 | TPG 建構時間 | Makespan(前)| Makespan(後)|
|---|---|---|---|---|---|
| cliff | 11 | | | | |
| branched_stairs | 14 | | | | |
| bridge | 38 | | | | |
| RSS | 47 | | | | |

---

## 實驗二:確認支援幾臂
**何時做:** 跑完實驗一之後
**需要:** 看 APEX-MR 的設定檔

### 步驟

```bash
# 在 Docker 裡看設定
ls ~/catkin_ws/src/APEX-MR/config/lego_tasks/robot_properties/
cat ~/catkin_ws/src/APEX-MR/launch/lego.launch
grep -r "num_robot\|n_robot\|robot_num" ~/catkin_ws/src/APEX-MR/src/
```

### 要回答的問題

- APEX-MR 目前最多支援幾臂?
- 設定檔裡有沒有可以改的 robot 數量參數?
- 如果改成 3 臂,系統會 crash 還是能跑?

---

## 實驗三:方向 B 最小實作
**何時做:** 實驗一完成之後
**需要:** 找到 Algorithm 1 的碰撞掃描程式碼

### 目的
驗證「任務層級包圍盒預篩」有沒有效果,不需要做得很完整,只要能量出碰撞次數有沒有降低。

### 要找的程式碼位置

```bash
# 找 TPG 建構的主要程式碼
find ~/catkin_ws/src/APEX-MR/src -name "*.cpp" | xargs grep -l "collision"
```

找到之後,定位 Algorithm 1 的雙重迴圈,大概長這樣:

```cpp
for (int i = 0; i < num_robots; i++) {
    for (int i2 = 0; i2 < num_robots; i2++) {
        if (i == i2) continue;
        for (int n ...) {
            for (int n2 ...) {
                // 碰撞檢查在這裡
            }
        }
    }
}
```

### 要加的邏輯

在進入節點迴圈之前加:

```cpp
// 計算任務 i 的所有路徑點的 bounding box
double xmin_i = INF, xmax_i = -INF;
double ymin_i = INF, ymax_i = -INF;
double zmin_i = INF, zmax_i = -INF;
// 遍歷任務 i 的所有路徑點,更新 min/max

// 計算任務 i2 的 bounding box(同上)

// 判斷有沒有交集
if (xmax_i < xmin_i2 || xmin_i > xmax_i2) continue;  // x 方向不重疊
if (ymax_i < ymin_i2 || ymin_i > ymax_i2) continue;  // y 方向不重疊
if (zmax_i < zmin_i2 || zmin_i > zmax_i2) continue;  // z 方向不重疊

// 有交集才進入節點迴圈
```

### 結果表格

| 任務 | 原版碰撞次數 | 改進後碰撞次數 | 降低幅度 | Type-2 邊數量(要一樣)|
|---|---|---|---|---|
| cliff | | | | |
| RSS | | | | |

---

## 三個實驗的優先順序

```
實驗一(Baseline) → 實驗二(幾臂) → 實驗三(方向 B)
```

實驗一是最重要的,下次 meeting 最少要有實驗一的數字。
