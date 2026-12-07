# APEX-MR 常用指令速查

> 安裝完成後最常用的指令。複製貼上即可。
> 詳細安裝步驟見 [`INSTALL.md`](./INSTALL.md),卡關見 [`TROUBLESHOOTING.md`](./TROUBLESHOOTING.md)。

---

## 環境位置整理

| 東西 | 路徑 |
|---|---|
| APEX-MR 原始碼(在 WSL 內) | `~/APEX-MR` |
| catkin workspace(在 container 內) | `/root/catkin_ws` |
| APEX-MR 在 catkin 裡(container 內) | `/root/catkin_ws/src/APEX-MR` |
| Gurobi license(Windows 端) | `D:\APEX-MR\gurobi.lic` |
| Gurobi license(WSL 路徑) | `/mnt/d/APEX-MR/gurobi.lic` |
| Gurobi license(container 內,掛載點) | `/opt/gurobi/gurobi.lic` |
| 啟動 / 重連腳本 | `~/APEX-MR/docker/run.sh` |
| 第一次啟動腳本(只用一次) | `~/APEX-MR/docker/launch_with_gurobi.sh` |

---

## 進出 container

### 標準啟動(用 run.sh,智能判斷)

```bash
bash ~/APEX-MR/docker/run.sh
```

行為:
- container 跑中 → exec 開新 session
- container 停止 → start -ai 重連
- container 不存在 → 重建(用 `apex_mr-image:with-gurobi`)

### 離開 container

```bash
exit
```

container 不會被刪掉,只是停止。下次 `bash run.sh` 會重新 attach 進去。

### 完全砍掉重來(極端情況)

```bash
docker rm -f apex_mr-container
bash ~/APEX-MR/docker/run.sh    # 重建一個新的
```

---

## WSL2 控制(在 Windows PowerShell)

| 動作 | 指令 |
|---|---|
| 進入 WSL Ubuntu | `wsl` |
| 看安裝的發行版 | `wsl --list --verbose` |
| 完全關閉 WSL(救命用) | `wsl --shutdown` |
| 以 root 進入(忘記密碼用) | `wsl -d Ubuntu-22.04 -u root` |

---

## Docker 速查(在 WSL 內)

| 動作 | 指令 |
|---|---|
| 看 image | `docker images` |
| 看 container(含停止的) | `docker ps -a` |
| 進入正在跑的 container 新 session | `docker exec -it apex_mr-container bash` |
| 重啟停止的 container | `docker start -ai apex_mr-container` |
| 砍掉 container | `docker rm -f apex_mr-container` |
| 看 container 主程序最後 log | `docker logs apex_mr-container --tail 50` |
| 看資源用量 | `docker stats` |
| 清理沒用的 | `docker system prune` (`-a --volumes` 更狠) |

---

## APEX-MR 核心指令(在 container 內)

### Source ROS(如果環境變數沒自動載)

```bash
source /opt/ros/noetic/setup.bash
source /root/catkin_ws/devel/setup.bash
```

> 一般情況下 image build 時已經把這兩行寫進 `~/.bashrc`,
> 進 container 時會自動 source。`echo $ROS_DISTRO` 看到 `noetic` 就是有自動載。

### Task Assignment(ILP 求解,需要 Gurobi)

```bash
roslaunch apex_mr lego_assign.launch task:=cliff
```

成功訊號:`Task Assignment is feasible`

可換的 `task` 名稱:看 `config/lego_tasks/assembly_tasks/` 底下檔案。

### Motion Planning + TPG 建構(會跳 Rviz)

```bash
roslaunch apex_mr lego.launch task:=cliff
```

成功訊號:`Execution completed: SUCCEEDED` + `Planning completed successfully`

#### 常用參數

| 參數 | 預設 | 說明 |
|---|---|---|
| `vmax:=X` | 1 | 最大速度比例 |
| `adg_shortcut_time:=X` | 1 (秒) | TPG shortcutting 時間 |
| `sync_plan:=true` | false | 同步規劃 baseline(對比用) |
| `sync_shortcut_time:=X` | 0.1 (秒) | RRT-Connect shortcut 時間 |

### 跑論文 9 個 benchmark

```bash
cd /root/catkin_ws/src/APEX-MR
python3 scripts/benchmark.py
```

> 結果可能跟論文有小差異(RRT 是隨機的)。
> **做對比實驗時跑多 seed 取平均**。

---

## (可選)Gazebo 視覺化

開兩個 container session(用兩個 WSL terminal):

```bash
# Terminal 1(container 內):啟動 Gazebo
roslaunch robot_digital_twin dual_gp4.launch

# Terminal 2(container 內):跑 motion planning
roslaunch apex_mr lego.launch task:=cliff
```

---

## 改進規劃演算法時會碰到的檔案

> 在 WSL 內路徑是 `~/APEX-MR/<...>`,在 container 內是 `/root/catkin_ws/src/APEX-MR/<...>`

| 區塊 | 大概位置 |
|---|---|
| Task Assignment ILP | `src/python/task_assignment.py`、`src/python/stability_node.py` |
| Motion Planning (C++) | `src/` 底下 .cpp 檔(`DualArmPlanner` 等) |
| TPG / ADG / Shortcut | `include/` 跟 `src/` 含 `tpg`、`adg`、`shortcut` 字串的檔 |
| LEGO 任務描述 | `config/lego_tasks/assembly_tasks/*.json` |
| 環境設定 | `config/env_setup/assembly_tasks/*.json` |
| Launch 參數 | `launch/lego.launch`、`launch/lego_assign.launch` |
| Docker | `docker/Dockerfile`、`docker/build.sh` |

### 改完 C++ 在 container 內重新編譯

```bash
cd /root/catkin_ws
catkin build apex_mr
source devel/setup.bash
```

### 改 Python 不用 build(import 時動態載入)

直接改檔案,重跑 roslaunch 即可。

---

## Gurobi 相關

### 進 container 後驗證 Gurobi 通

```bash
python3 -c "
import gurobipy as gp
m = gp.Model('test'); m.addVar(); m.optimize()
print('Gurobi OK')
"
```

### Gurobi 重灌(萬一持久化失敗)

```bash
pip3 install gurobipy==11.0.3
```

### License 失效 / 過期(學年結束)

回 https://portal.gurobi.com 重新申請,下載新的 gurobi.lic 覆蓋 `D:\APEX-MR\gurobi.lic`,
container 內**不用做任何事**(license 是用 volume 掛載,host 端覆蓋會即時生效)。

---

## VAMP-MR(baseline 對照,還沒裝)

作者新版,號稱比 APEX-MR 快 6 倍,**不需要 ROS**。
寫碩論做對比實驗會用到。

```bash
# 在 WSL host 端,不用進 container
cd ~/research
git clone https://github.com/vamp-mr/vamp-mr.git
# 安裝細節以該 repo README 為準
```

---

## 文件入口

| 文件 | 內容 |
|---|---|
| 上游 docs(在 repo 內) | `docs/01-configuration.md` ~ `docs/04-execution.md` |
| 論文 | https://arxiv.org/abs/2503.15836 |
| 專案主頁 | https://intelligent-control-lab.github.io/APEX-MR/ |
| 新版 VAMP-MR | https://github.com/vamp-mr/vamp-mr |
