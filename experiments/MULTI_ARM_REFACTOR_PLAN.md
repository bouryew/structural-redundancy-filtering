# 多臂擴展改造計畫(APEX-MR 從 2 臂擴到 N 臂)

> **目標**: 把 APEX-MR 從硬編碼 2 臂改造為支援 3+ 臂
> **動機**: 教授 0520 親口要求 + 你 0522 簡報 P1 論述的核心驗證
> **預估工作量**: 1-2 週(實際可能 2-3 週,踩坑常見)
> **產出**: 3 臂 / 4 臂版本的 APEX-MR,可量測 AABB 預篩在 N 臂時的真實效益

---

## 0. 為什麼這個改造對碩論至關重要

### 沒做的話會發生什麼

- 你 P1 論述「TPG 建構隨臂數平方爆炸」**永遠是外推估計**,不是實測
- 教授 0520 講「**如果原版不能多臂但改進版可以就是賣點**」這個賣點消失
- AABB 的真實效益(N 越大效益越大)**只能用 cliff 2 臂的數字推測**
- paper 評估只能寫「我們在 2 臂上驗證」,reviewer 會問「為什麼不測更多臂」

### 做成功的話

- Slide 2「N 臂爆炸表」從「推估」變成「實測曲線」
- 證明「**AABB 預篩讓 APEX-MR 從不可用變得可用**」(N=4 時原版 5 分鐘,你的版本 X 秒)
- paper 的 contribution C1 升級成「**scalable spatial pre-filtering**」
- 對教授的賣點:**「原作者沒做到的事,我做到了」**

---

## 1. 整體改造路線圖

```
[Phase 1] 環境準備                           [預估 2-3 天]
  ├─ 1.1 fork 一個 branch 或備份 image(避免改壞)
  ├─ 1.2 找到所有硬編碼處(精準清單)
  └─ 1.3 寫測試:確認 2 臂版改完還能跑(防回歸)

[Phase 2] URDF / MoveIt 改造                  [預估 3-5 天]
  ├─ 2.1 建 triple_gp4_moveit_config(或改現有)
  ├─ 2.2 設第 3 臂 base 位置(避免互撞)
  ├─ 2.3 驗證 MoveIt 能載入 3 臂 robot model
  └─ 2.4 跑空 trajectory 測試(不接 LEGO 任務)

[Phase 3] C++ 程式碼解硬編碼                  [預估 2-3 天]
  ├─ 3.1 setRobotNames hardcode({"left_arm", "right_arm"}) 改動態
  ├─ 3.2 for (int i = 0; i < 2; i++) 改 num_robots_
  ├─ 3.3 kinematic_state_->setJointGroupPositions("left_arm", ...) 改動態
  └─ 3.4 build + 跑 2 臂回歸測試(確保沒退化)

[Phase 4] 設計簡單 3 臂 task                  [預估 2-3 天]
  ├─ 4.1 設計 LEGO assembly task(或借 shortcutting benchmark)
  ├─ 4.2 寫對應的 task config json
  ├─ 4.3 跑 lego_assign(看 ILP 能否解 3 臂)
  └─ 4.4 跑 lego.launch(完整 pipeline 驗證)

[Phase 5] 量測 + 對比                          [預估 1-2 天]
  ├─ 5.1 跑 3 臂任務,有/無 AABB 各一次
  ├─ 5.2 跑 4 臂任務(如果 3 臂順利)
  └─ 5.3 整理對比表 → Slide 2 升級
```

---

## 2. Phase 1:環境準備

### 1.1 備份 — 避免改壞要從頭來

```bash
# 在 container 內
cd /root/catkin_ws/src/APEX-MR
git checkout -b multi-arm-refactor   # 建新 branch
git add -A && git commit -m "snapshot before multi-arm refactor"
```

順便 docker commit 一個保險 image:

```bash
# WSL host
docker commit apex_mr-container apex_mr-image:before-multi-arm
```

### 1.2 精準找硬編碼處(實驗二已找過,這裡複習)

5 個關鍵位置(實驗二紀錄):

| 檔案:行 | 程式碼 | 改成什麼 |
|---|---|---|
| `lego_node.cpp:114` | `instance_->setRobotNames({"left_arm", "right_arm"});` | 從 launch param 讀 group_name_X 動態生成 |
| `lego_node.cpp:1192` | `setJointGroupPositions("left_arm", poses[0].joint_values);` | for 迴圈遍歷所有 robot |
| `lego_node.cpp:1193` | `setJointGroupPositions("right_arm", poses[1].joint_values);` | 同上 |
| `lego_node.cpp:1888` | `std::vector<std::string> group_names = {"left_arm", "right_arm"};` | 從 launch param 讀 |
| `lego_node.cpp:240, 1889, 2008` | `for (int i = 0; i < 2; i++) {` | 改成 `for (int i = 0; i < num_robots; i++)` |
| `lego_assignment.cpp:66` | `instance_->setRobotNames({"left_arm", "right_arm"});` | 同 lego_node:114 |
| `lego_assignment.cpp:2349` | `std::vector<std::string> group_names = {"left_arm", "right_arm"};` | 同 lego_node:1888 |

### 1.3 寫回歸測試(超重要,別跳過)

改完後一定要跑這個確認沒退化:

```bash
# 在 container 內
roslaunch apex_mr lego_assign.launch task:=cliff
roslaunch apex_mr lego.launch task:=cliff benchmark:=true use_rviz:=false 2>&1 | tee /tmp/cliff_regression.log

# 比對 Type-2 邊應該還是 371
grep "ADG initialized" /tmp/cliff_regression.log
```

如果 Type-2 邊變了或 crash,代表改太多東西,要回頭找原因。

---

## 3. Phase 2:URDF / MoveIt 改造(最難的部分)

### 2.1 找現有的 MoveIt config package

```bash
# WSL host
find ~/ -name "dual_gp4_moveit_config" -type d 2>/dev/null
# 或在 container 內
find / -name "dual_gp4_moveit_config" -type d 2>/dev/null
```

預期找到類似 `~/catkin_ws/src/Robot_Digital_Twin/dual_gp4_moveit_config/` 的路徑。

### 2.2 兩種改造策略

**策略 A:複製成 triple_gp4_moveit_config**(較乾淨,推薦)
- 複製整個資料夾
- 改 SRDF 加第 3 臂
- 改 URDF 加第 3 臂 base + arm
- 改 controllers.yaml 加第 3 個 fake controller

**策略 B:就地改 dual_gp4_moveit_config**(快但破壞性)
- 直接在原檔加東西
- 缺點:改壞無法回到 2 臂測試

**推薦策略 A**。

### 2.3 SRDF / URDF 改造重點

需要在 URDF 加:
- 第 3 個機器人 base joint(設定 x/y/z 位置避免跟前 2 臂互撞)
- 第 3 臂的 link tree(直接複製現有 GP4 link 樹,改 prefix 為 `third_arm_`)

SRDF 需加:
- `<group name="third_arm">` 含所有 third_arm_* 的 joint
- `<group name="triple_arms">` 包含 left + right + third
- self-collision matrix(MoveIt Setup Assistant 可重算)

**用 MoveIt Setup Assistant 半圖形化做最快**:
```bash
# 在 container 內(假設 GUI 通)
roslaunch moveit_setup_assistant setup_assistant.launch
```

開啟後 Load 原本的 dual_gp4 package → Edit URDF 加第 3 臂 → 重新生成 SRDF。

### 2.4 第 3 臂的 base 位置怎麼設

LEGO 桌面大概是 0.4-0.6m 寬。原版 2 臂分別在 r1_base 跟 r2_base(實驗二有看到 `r1_base.txt`、`r2_base.txt`)。第 3 臂的選項:
- **桌面正前方**:y=0,x 比 r1/r2 遠一點
- **桌面側邊**:垂直於 r1-r2 連線方向

新增一個 `r3_base.txt`。座標要避免第 3 臂跟前 2 臂的工作區衝突(否則自我碰撞太多 task 都做不了)。

---

## 4. Phase 3:C++ 程式碼解硬編碼

### 3.1 改 setRobotNames

**原版**(`lego_node.cpp:114`):
```cpp
instance_->setRobotNames({"left_arm", "right_arm"});
```

**改成**(從 launch param 讀 N 個 group_name):
```cpp
std::vector<std::string> robot_names;
int num_robots;
nh.param<int>("num_robots", num_robots, 2);
for (int i = 0; i < num_robots; i++) {
    std::string param_name = "group_name_" + std::to_string(i);
    std::string group;
    nh.param<std::string>(param_name, group, "");
    if (group.empty()) {
        ROS_ERROR_STREAM("Missing param: " << param_name);
        return -1;
    }
    robot_names.push_back(group);
}
instance_->setRobotNames(robot_names);
```

對應 launch 加:
```xml
<arg name="num_robots" default="2" />
<arg name="group_name_2" default="" />  <!-- 第 3 臂 -->

<param name="num_robots" value="$(arg num_robots)" />
<param name="group_name_2" value="$(arg group_name_2)" />
```

### 3.2 改 for (int i = 0; i < 2; i++)

**原版**(多處):
```cpp
for (int i = 0; i < 2; i++) {
    // ... 對每個 robot 做事 ...
}
```

**改成**:
```cpp
for (int i = 0; i < num_robots; i++) {   // num_robots 從成員變數讀
    // ... 對每個 robot 做事 ...
}
```

**注意**:`num_robots` 要在 class 內變成 member,並在 constructor 從 ROS param 讀進來。

### 3.3 改 setJointGroupPositions

**原版**:
```cpp
kinematic_state_->setJointGroupPositions("left_arm", poses[0].joint_values);
kinematic_state_->setJointGroupPositions("right_arm", poses[1].joint_values);
```

**改成**:
```cpp
for (int i = 0; i < num_robots; i++) {
    kinematic_state_->setJointGroupPositions(robot_names[i], poses[i].joint_values);
}
```

### 3.4 build + 回歸測試

```bash
cd /root/catkin_ws
catkin build apex_mr 2>&1 | tail -10

# 用 2 臂跑 cliff,確認沒退化
roslaunch apex_mr lego_assign.launch task:=cliff num_robots:=2
roslaunch apex_mr lego.launch task:=cliff benchmark:=true use_rviz:=false num_robots:=2

# Type-2 邊應該還是 371
```

---

## 5. Phase 4:設計 3 臂 task

### 4.1 兩個選項

**選項 X:借用 shortcutting benchmark 的多臂環境**(快)
- IROS25 那篇 benchmark 有 GP4 Two / Panda Three / Panda Four 等場景
- 重點是「驗證 AABB 在 N 臂的效益」,不是「驗證能不能搭 3 臂 LEGO」
- 推薦:**Panda Three** 或 **Panda Four** 環境

**選項 Y:設計新 LEGO 3 臂任務**(慢但完整)
- 改 config/lego_tasks/assembly_tasks/cliff_3arm.json
- 設計哪些積木分給哪個 robot
- 麻煩,可能不必要

**推薦選項 X**。

### 4.2 怎麼借用 shortcutting benchmark 環境

那 6 個環境的 code 應該在另一個 repo:

```bash
# WSL host
git clone https://github.com/<shortcutting-benchmark-repo> ~/shortcutting_benchmark
# 路徑要看 IROS25 那篇的 GitHub
```

預期他們已經有 N 臂的 URDF 跟 task。**你只要把 AABB 預篩 patch 套用到他們的 TPG 建構流程**,就能量到 N 臂效益。

### 4.3 整合 AABB 到 benchmark code

這是這個 phase 最大不確定性。benchmark 用的 framework 可能跟 APEX-MR 不同(可能用 Drake?),AABB code 不能直接複製,但**演算法邏輯一樣**。

---

## 6. Phase 5:量測 + 對比(預期 Slide 2 升級)

### 5.1 最終要的數據表

| 臂數 N | 任務 | 原版總呼叫 | 原版 TPG (s) | AABB 總呼叫 | AABB TPG (s) | 加速倍數 |
|---|---|---|---|---|---|---|
| 2 | cliff | 977,506 | 16.22 | 217K-704K | 8-17 | 1×-3.5× |
| 3 | ??? | _實測_ | _實測_ | _實測_ | _實測_ | _實測_ |
| 4 | ??? | _實測_ | _實測_ | _實測_ | _實測_ | _實測_ |

### 5.2 預期結果(寫 paper 用)

如果 AABB 在 N 臂越大效益越大(理論預測),你會看到:

| 臂數 | 預期加速 |
|---|---|
| 2 | 3× 左右(現已實測) |
| 3 | 5-8× |
| 4 | 10-20× |

如果實測到這種爆炸性加速,**這就是你 paper 的 hero number**:

> "Our AABB pre-filter reduces TPG construction time by 3× for 2-arm
> systems and 15× for 4-arm systems, demonstrating that the spatial
> redundancy targeted by our method grows with the number of arms."

---

## 7. 風險與緩衝

### 高風險點

| 風險 | 觸發機率 | 緩衝方案 |
|---|---|---|
| MoveIt Setup Assistant GUI 在 WSL container 跑不動 | 中 | 手動編輯 URDF/SRDF |
| 第 3 臂 self-collision matrix 算不對 | 中 | 多次 setup,或用 5x5 binary matrix 手動 fill |
| ILP solver(Gurobi)不能解 3 臂任務 | 低 | task assignment 演算法本身泛用,但可能效率下降 |
| 跑 3 臂時 RRT-Connect 一直 fail | 中 | 調大 `planning_time_limit` 從 5s 到 30s |
| shortcutting benchmark 環境跟 APEX-MR 整合困難 | 高 | 退路:只做 LEGO 3 臂版,不用 benchmark |

### 緩衝時間

**樂觀**: 1.5 週(每天順利)
**現實**: 2.5 週(踩 2-3 個坑)
**悲觀**: 4 週(MoveIt 整個重弄)

如果到第 2 週還沒進展,可以:
- **退路 A**: 只做 3 臂 cliff,放棄 4 臂
- **退路 B**: 用 benchmark 的現成 N 臂環境,完全不動 APEX-MR

---

## 8. 給未來自己的提醒

1. **每改一個檔案就 commit**,踩坑能回滾
2. **保留 2 臂能跑的 binary image**,docker commit 一個 backup
3. **Phase 2 最容易卡**,如果 3 天沒進展,認真考慮退路 B
4. **不要追求完美**,3 臂能跑出有意義的數字就是勝利

---

## 修訂歷史

| 日期 | 變更 |
|---|---|
| 2026-05-22 | 初版建立。基於實驗二的硬編碼調查結果規劃 |
