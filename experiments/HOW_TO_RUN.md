# 跑實驗一的標準操作流程(SOP)

> 一步一步來,跑完一個任務貼 log 給 Claude,我幫你抓數字、填表格。
> Container 已驗證可用、Gurobi 已通,可以直接開工。

---

## 開工準備(每次 session 都做一次)

### 1. 進 WSL,啟動 container

打開 Windows Terminal,跑:

```bash
wsl
bash ~/APEX-MR/docker/run.sh
```

成功後 prompt 變成 `root@<hash>:~/catkin_ws#`。

> 如果 `run.sh` 報錯找不到 `apex_mr-image:with-gurobi`:
> 代表你還沒做 `docker commit`(見 D:\APEX-MR\INSTALL.md §10)。
> 暫時改用 `bash launch_with_gurobi.sh` 或 `docker start -ai apex_mr-container`。

### 2.(在 container 內)確認 gurobipy 有裝

```bash
python3 -c "import gurobipy; print('gurobipy', gurobipy.__version__)"
```

看到版本號就 OK。沒裝就 `pip3 install gurobipy==11.0.3`。

---

## 跑一個任務的流程(以 cliff 為例)

### 步驟 1:跑 task assignment(ILP)

在 container 內:

```bash
roslaunch apex_mr lego_assign.launch task:=cliff 2>&1 | tee /tmp/cliff_assign.log
```

> `tee` 是邊看 log 邊存檔。`/tmp/...` 是 container 內路徑,結束後再複製出來。

**等待**:看到 `Task Assignment is feasible` + `Saved task assignment to .../cliff_steps.csv` 就成功。
之後它會卡住等其他節點,**按 Ctrl+C** 中止 roslaunch。

### 步驟 2:跑 motion planning + TPG(關鍵數字在這裡)

```bash
roslaunch apex_mr lego.launch task:=cliff 2>&1 | tee /tmp/cliff_plan.log
```

**等待**:這個會比較久(可能 1~10 分鐘,看任務大小)。
看到 `Planning completed successfully` 或 `Execution completed: SUCCEEDED` 就成功。

跑完之後可能會自動退出(因為節點都結束了),也可能要 Ctrl+C。

### 步驟 3:把 log 從 container 複製到 Windows 端

**在 container 內**:
```bash
# log 已經在 /tmp,但 /tmp 在 container 重啟就沒了,先複製到掛載的位置
# 但我們沒掛 /mnt/d 進 container,所以要先複製到 catkin_ws 然後從 host 端再撈
cp /tmp/cliff_plan.log /root/catkin_ws/
```

實際上更簡單:**不用複製**。我幫你抓數字只需要你**用滑鼠選 terminal 的 log 文字貼給我**就好。

如果要存到 `D:\APEX-MR\experiments\logs\cliff.log`,在 WSL host(另開一個 terminal)跑:

```bash
docker cp apex_mr-container:/tmp/cliff_plan.log /mnt/d/APEX-MR/experiments/logs/cliff.log
```

### 步驟 4:貼 log 給 Claude,我幫你抓數字

把 `lego.launch` 跑出來的 log **後面 100~200 行**貼給我就好。
四個關鍵數字會在裡面,我用 grep 撈出來,填進 `baseline_results.md`。

---

## 4 個任務的完整指令清單

按順序,從小到大:

```bash
# 任務 1: cliff (11 積木) — 預估快
roslaunch apex_mr lego_assign.launch task:=cliff
roslaunch apex_mr lego.launch task:=cliff

# 任務 2: branched_stairs (14 積木)
roslaunch apex_mr lego_assign.launch task:=branched_stairs
roslaunch apex_mr lego.launch task:=branched_stairs

# 任務 3: bridge (38 積木) — 開始慢
roslaunch apex_mr lego_assign.launch task:=bridge
roslaunch apex_mr lego.launch task:=bridge

# 任務 4: RSS (47 積木) — 最慢,可能 20+ 分鐘
roslaunch apex_mr lego_assign.launch task:=RSS
roslaunch apex_mr lego.launch task:=RSS
```

---

## 卡關 / 不正常時

- **看不到「Task Assignment is feasible」**:可能 Gurobi license 失效。在 container 內測 `python3 -c "import gurobipy as gp; m=gp.Model('t'); m.addVar(); m.optimize()"`,看有沒有 `Optimal objective`。
- **lego.launch 卡很久不動**:正常。motion planning 是 RRT-Connect,大任務確實會慢。等就好。
- **roslaunch 退出但沒看到成功訊息**:可能某個節點 crash。把最後 50 行貼給 Claude。
- **Rviz 視窗一直跳出來擋畫面**:可以把 Rviz 視窗縮小或丟到另一個 desktop,不影響規劃。

---

## 進度追蹤

跑完一個就在 `baseline_results.md` 的「收集進度」表格打勾。
跑完 4 個 = 實驗一完成 = meeting 數字有了。
