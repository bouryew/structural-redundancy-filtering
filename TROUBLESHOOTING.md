# APEX-MR 踩過的坑與解法

> 安裝過程(2026-05-11)實際遇到的問題彙整。
> 環境:Windows 11 + WSL2 + Ubuntu 24.04(顯示 22.04 但實際 24.04)+ Linux 原生 Docker(非 Docker Desktop)。
>
> 寫給未來重灌、別人接手、或自己忘記時用。

---

## 坑 1:WSL 顯示 Ubuntu-22.04 但裡面是 24.04

**症狀**
```
PS> wsl --list --verbose
  NAME            STATE           VERSION
* Ubuntu-22.04    Running         2
```
但 `cat /etc/os-release` 看到 `VERSION="24.04.4 LTS (Noble Numbat)"`。

**原因**
WSL distro 的「名字」跟「內容」是分開的。原本裝 22.04 後做過 `do-release-upgrade` 升級成 24.04,distro 名字不會自動改。

**影響 APEX-MR 嗎?**
**不影響**。APEX-MR 跑在 Docker container(image 內部是 Ubuntu 20.04 + ROS Noetic),
WSL 這層只是「能執行 Docker 的 Linux 環境」,版本不重要。

**何時要修?**
基本上不用修。要改名只能 `wsl --export` 再 `wsl --import`,折騰且沒實質好處。

---

## 坑 2:`wsl --install -d Ubuntu-22.04` 報 ALREADY_EXISTS

**症狀**
```
具有所提供名稱的發佈已經存在。使用 --name 選擇不同的名稱。
錯誤碼: Wsl/InstallDistro/ERROR_ALREADY_EXISTS
```

**原因**
之前已經裝過了。

**解法**
不用重裝,直接 `wsl` 進去。如果忘記 Linux 帳號密碼:
```powershell
# Windows PowerShell,用 root 身份進 WSL(不需密碼)
wsl -d Ubuntu-22.04 -u root
# 在 root shell 內重設目標使用者的密碼
passwd <你的帳號名>
# 退出再用普通身份進
exit
wsl
```

---

## 坑 3:`bash launch.sh` 第一行 xhost 失敗

**症狀**
```
launch.sh: line 4: xhost: command not found
```

**原因**
Ubuntu 24.04 minimal 安裝不含 `x11-xserver-utils`,而作者的 launch.sh 第一行就要用 xhost。

**影響**
- 不裝 → Rviz / Gazebo **視窗無法顯示**(GUI 起不來)
- 但 `lego_assign`(純計算)即使沒有 xhost 也能跑

**解法**
在 WSL host(container 外)裝:
```bash
sudo apt install -y x11-xserver-utils
```
裝完不用重啟,直接重跑 launch.sh 就會成功。

---

## 坑 4:`--gpus all` 失敗:could not select device driver

**症狀**
```
docker: Error response from daemon: could not select device driver "" with capabilities: [[gpu]]
```

**原因**
WSL 看得到 NVIDIA driver(`/usr/lib/wsl/lib/nvidia-smi` 可以跑),
但 Docker 沒有 nvidia runtime 的橋樑(nvidia-container-toolkit)。

**解法**
在 WSL host 裝 NVIDIA Container Toolkit:
```bash
curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey | \
  sudo gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg

curl -s -L https://nvidia.github.io/libnvidia-container/stable/deb/nvidia-container-toolkit.list | \
  sed 's#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g' | \
  sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list

sudo apt update
sudo apt install -y nvidia-container-toolkit
sudo nvidia-ctk runtime configure --runtime=docker
sudo systemctl restart docker
```

驗證:
```bash
docker run --rm --gpus all ubuntu:22.04 echo OK
```
看到 `OK` 就通了。

---

## 坑 5:Container name 衝突

**症狀**
```
docker: Error response from daemon: Conflict. The container name "/apex_mr-container"
is already in use by container "..."
```

**原因**
作者的 launch.sh 用 `--name=apex_mr-container` 但沒加 `--rm`,
所以即使 container 啟動失敗,殼還是會留下。第二次 launch 就撞名。

**解法**
```bash
docker rm -f apex_mr-container
bash launch.sh   # 重跑
```

**長期解法**
用 `scripts/run.sh`(智能腳本),它會自動判斷:
- 跑中 → exec 開新 session
- 停止 → start -ai 重連
- 不存在 → 重新 run

---

## 坑 6:`ModuleNotFoundError: No module named 'gurobipy'`(關鍵坑)

**症狀**
跑 `roslaunch apex_mr lego_assign.launch task:=cliff` 時,
`stability_server` 節點立刻 die,連鎖把整個 launch 收掉:
```
Traceback (most recent call last):
  File ".../stability_node.py", line 6, in <module>
    from stability_analysis_with_support import stability_score_with_support
  File ".../stability_analysis_with_support.py", line 1, in <module>
    import gurobipy as gp
ModuleNotFoundError: No module named 'gurobipy'
[stability_server-6] killing on exit
```

**原因**
README 寫 Gurobi 是 "optional"(P=1 時可跳過),
但 stability_node.py 還是無條件 import gurobipy。**所以 Gurobi 是必裝**。

**解法**
進 container 後:
```bash
pip3 install gurobipy==11.0.3
```
然後需要一個 Gurobi license(下一坑)。

---

## 坑 7:Gurobi `HostID mismatch`(申請錯 license 種類)

**症狀**
```
gurobipy.GurobiError: HostID mismatch (licensed to xxxxx, hostid is yyyyy)
```

**原因**
申請了 **Named-User Academic License**(綁機器 hostid),
但 Docker container 的 hostid 會變,所以一定 mismatch。

**正確做法**
申請 **WLS Academic License**(Web License Service,給 container/cloud 用)。
申請流程:
1. 到 https://portal.gurobi.com 用 .edu / .edu.tw 信箱註冊
2. Licenses → Request → **選 "WLS Academic"**(不是 "Named-User")
3. 建立 API Key(填 application name = `APEX-MR` 即可)
4. 下載 `gurobi.lic`(內容包含 WLSACCESSID / WLSSECRET / LICENSEID,**沒有** HOSTID)
5. 放到 `D:\APEX-MR\gurobi.lic`

**驗證 license 是 WLS 不是 Named-User**:
```bash
head -5 /opt/gurobi/gurobi.lic
# 應該看到 WLSACCESSID=... 開頭
# 不應該看到 HOSTID=... 或 TYPE=...
```

---

## 坑 8:roslaunch 結尾出現 "REQUIRED process has died"

**症狀**
跑完 demo 後,terminal 最後幾行寫:
```
================================================================================REQUIRED process [lego_assign-8] has died!
process has finished cleanly
log file: /root/.ros/log/.../lego_assign-8*.log
Initiating shutdown!
```

**這不是錯誤**
看下一行 `process has finished cleanly` —— **節點正常做完工作後退出**。
ROS roslaunch 設計成「任一 required 節點結束就把整組 launch 收掉」,
這是預期行為,**不是 bug**。

**判斷方法**
- `process has finished cleanly` → 成功 ✓
- `exit code 1` 或 `exit code 139` + Traceback → 真的 crash ✗

---

## 通用 debug 招式

### 從哪看真錯誤?

1. **最後 30 行 terminal log**,通常會有 Traceback 或 ERROR
2. **節點 log 檔**:`/root/.ros/log/<run_id>/<node_name>*.log`(在 container 內)
3. **catkin build 錯誤**:`/root/catkin_ws/logs/`

### Container 內外搞混?

| Prompt 樣式 | 你在哪 |
|---|---|
| `roy@DESKTOP-...:~$` | WSL host(container 外) |
| `root@<hash>:/...#` | Container 內 |

### 想看現在 container 狀態

WSL host 跑:
```bash
docker ps             # 跑中的
docker ps -a          # 含停止的
docker images         # 所有 image
docker logs apex_mr-container --tail 50    # 看 container 主程序 log
```

### Rviz 視窗不出來

在 container 內:
```bash
echo $DISPLAY                    # 應該是 :0 或類似
ls /tmp/.X11-unix/               # 應該看到 X0 之類的 socket
xeyes &                          # 測試 X11(該安裝 x11-apps 才有)
```

如果 xeyes 跳出兩顆眼睛,X11 通的,問題在 Rviz 設定。
如果 xeyes 跑不出來,先修 X11(回 WSL host 確認 xhost 有跑、WSLg 有啟用)。
