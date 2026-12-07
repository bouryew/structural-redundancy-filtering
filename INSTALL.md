# APEX-MR 安裝指南(Windows + WSL2 + Docker)

> 給 Roy 寫碩論用的安裝路徑。本文件根據 **2026-05-11 實際完成安裝的紀錄**改寫,
> 已驗證可以跑通 `lego_assign` 跟 `lego.launch`(Rviz 可顯示雙手臂規劃)。
>
> **不是教學書,是 reproducible 的步驟**。卡關時對照 [`TROUBLESHOOTING.md`](./TROUBLESHOOTING.md)。

---

## 0. 架構說明

```
Windows 11
 └─ WSL2 (Ubuntu 22.04 名字,實際 24.04)
     └─ Linux 原生 Docker (apt 裝的 docker.io,不是 Docker Desktop)
         └─ apex_mr-image (Ubuntu 20.04 + ROS Noetic + MoveIt)
             └─ APEX-MR + Gurobi
```

**核心觀念**:WSL 版本不重要(只要能跑 Docker),
真正的執行環境在 Docker image 內,固定是 Ubuntu 20.04 + ROS Noetic。

---

## 1. WSL2 + Ubuntu

### 1.1 如果完全沒裝過

開 **PowerShell(系統管理員)**:

```powershell
wsl --install -d Ubuntu-22.04
```

重開機後 Ubuntu 會跳出來要你設帳號密碼。**密碼一定要記住**(sudo 會用)。

### 1.2 如果裝過但忘記密碼

```powershell
# 一般 PowerShell 即可
wsl -d Ubuntu-22.04 -u root
# root 進去後重設密碼(下面 roy 改成你的帳號)
passwd roy
exit
```

### 1.3 確認 WSL 跟 GPU 通

進 WSL:
```powershell
wsl
```

在 WSL 內:
```bash
cat /etc/os-release | head -3          # 看版本
/usr/lib/wsl/lib/nvidia-smi | head -3  # 看 GPU driver
```

預期看到 Ubuntu 版本資訊 + NVIDIA driver 表頭。

---

## 2. WSL 內基礎工具

```bash
sudo apt update
sudo apt install -y git curl wget build-essential x11-xserver-utils
```

> ⚠️ `x11-xserver-utils` **必裝**,作者的 launch.sh 第一行就要 `xhost`,
> Ubuntu 24.04 minimal 預設沒這個。

---

## 3. Docker(Linux 原生版,不是 Docker Desktop)

> 我們直接用 apt 裝 Linux 原生 Docker,**不裝 Docker Desktop**。
> 理由:不需要 GUI、不吃資源、不會被授權變動影響。

```bash
sudo apt install -y docker.io
sudo systemctl enable docker
sudo systemctl start docker

# 把自己加進 docker group,免每次 sudo
sudo usermod -aG docker $USER
```

**加完 group 之後要重開 WSL** 才會生效:
```powershell
# 在 Windows PowerShell
wsl --shutdown
wsl
```

驗證:
```bash
docker run --rm hello-world
```
看到 "Hello from Docker!" 就 OK。

---

## 4. NVIDIA Container Toolkit(讓 Docker 用得到 GPU)

WSL 看得到 GPU 不代表 Docker 能用,需要這個橋樑。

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
docker run --rm --gpus all ubuntu:22.04 echo "GPU OK"
```
看到 `GPU OK` 且**沒有錯誤訊息**,才算通。

---

## 5. Clone 並 build APEX-MR

```bash
cd ~
git clone https://github.com/intelligent-control-lab/APEX-MR.git
cd APEX-MR/docker
bash build.sh
```

預估 30~60 分鐘(視網速)。中斷不要緊,重跑會接著做。

成功後:
```bash
docker images | grep apex_mr
# 應該看到 apex_mr-image:latest
```

---

## 6. Gurobi WLS 學術授權(**必裝**,不是可選)

### 6.1 為什麼必裝

README 寫 Gurobi 是 "optional"(P=1 時可跳過),
**但實測 stability_node.py 會無條件 import gurobipy,沒裝會 crash**。

### 6.2 申請 WLS Academic License

**注意要選對種類**:必須是 **WLS Academic**(可在 container 用),不是 Named-User。

1. https://portal.gurobi.com 用 .edu / .edu.tw 信箱註冊
2. 信箱驗證
3. Licenses → Request → 選 **"WLS Academic"**
4. 建立 API Key,application name 隨便填(例如 `APEX-MR`)
5. 下載 `gurobi.lic`(內容應該有 `WLSACCESSID=` 開頭的行)
6. 放到 **`D:\APEX-MR\gurobi.lic`**(在 WSL 內路徑是 `/mnt/d/APEX-MR/gurobi.lic`)

### 6.3 驗證 license 格式

```bash
grep -E "^(WLSACCESSID|HOSTID)" /mnt/d/APEX-MR/gurobi.lic
```
- 看到 `WLSACCESSID=...` → ✓ 正確的 WLS license
- 看到 `HOSTID=...` → ✗ 申請錯成 Named-User,要重新申請

---

## 7. 第一次啟動 container

把 `scripts/launch_with_gurobi.sh` 複製到 WSL 內:

```bash
cp /mnt/d/APEX-MR/scripts/launch_with_gurobi.sh ~/APEX-MR/docker/
chmod +x ~/APEX-MR/docker/launch_with_gurobi.sh

# 啟動
bash ~/APEX-MR/docker/launch_with_gurobi.sh
```

成功會進到 container,prompt 變成 `root@<hash>:~/catkin_ws#`。

---

## 8. Container 內裝 gurobipy 並驗證

```bash
# 在 container 內(root@... prompt)
pip3 install gurobipy==11.0.3

# 驗證 license 通
python3 -c "
import gurobipy as gp
m = gp.Model('test')
m.addVar(name='x')
m.optimize()
print('Gurobi license OK')
"
```

預期看到 `Academic license ... - registered to <你的信箱>` 跟最後 `Gurobi license OK`。

---

## 9. 跑兩個 demo 驗證安裝

### 9.1 Task Assignment(ILP 求解)

```bash
# 在 container 內
roslaunch apex_mr lego_assign.launch task:=cliff
```

成功訊號:
- 看到 `Task Assignment is feasible`
- 看到 `Saved task assignment to .../cliff_steps.csv`
- 最後 `process has finished cleanly`(不是 crash)

Ctrl+C 結束。

### 9.2 Motion Planning + Rviz

```bash
roslaunch apex_mr lego.launch task:=cliff
```

成功訊號:
- **Rviz 視窗跳出來**,看到雙手臂機器人 + LEGO 板
- 機器人在 Rviz 內動(pick / place / press / home)
- 最後 `Execution completed: SUCCEEDED` + `Planning completed successfully`

Ctrl+C 結束。

---

## 10. 持久化(讓 gurobipy 不會因為重建 container 而消失)

**確保 container 還在跑**(`docker ps` 看得到),
然後**另開一個 WSL terminal**(視窗 B),在 host 端做 commit:

```bash
docker commit apex_mr-container apex_mr-image:with-gurobi
```

之後改用 `scripts/run.sh` 啟動:

```bash
cp /mnt/d/APEX-MR/scripts/run.sh ~/APEX-MR/docker/
chmod +x ~/APEX-MR/docker/run.sh

# 之後啟動只要這一行(智能腳本)
bash ~/APEX-MR/docker/run.sh
```

`run.sh` 行為:
- container 在跑 → `docker exec`(開新 session)
- container 停止 → `docker start -ai`(重連)
- container 不存在 → 用 `apex_mr-image:with-gurobi` 重建(已含 gurobipy)

---

## 11. 後續

跑通後,正式開始研究前建議:

1. **跑 9 個 benchmark**:`python3 scripts/benchmark.py`(container 內)
2. **讀文件**:`docs/01-configuration.md` 到 `docs/04-execution.md`
3. **裝 VAMP-MR baseline**:作者新版,寫碩論時對比用
4. **規劃要改進什麼**:TPG shortcut 演算法?ILP 任務分配?碰撞檢測加速?

詳細指令見 [`CHEATSHEET.md`](./CHEATSHEET.md)。
卡關見 [`TROUBLESHOOTING.md`](./TROUBLESHOOTING.md)。
