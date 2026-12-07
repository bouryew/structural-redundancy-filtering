#!/bin/bash
# ============================================================
# run.sh — 智能 APEX-MR container 啟動腳本
#
# 邏輯:
#   container 在跑 → docker exec(同時開另一個 session 進去)
#   container 停止 → docker start -ai(重啟並 attach)
#   container 不存在 → 新建一個(含 gurobi license 掛載)
#
# 部署位置:WSL 內 ~/APEX-MR/docker/run.sh
# 用法:
#   bash ~/APEX-MR/docker/run.sh
#
# 注意 IMAGE 預設用 apex_mr-image:with-gurobi(commit 過的版本,
# gurobipy 已內建)。如果你還沒做 docker commit,改成 apex_mr-image 即可。
# ============================================================
set -e

LIC_PATH="/mnt/d/APEX-MR/gurobi.lic"
SRC_PATH="$HOME/APEX-MR"   # WSL 端的 code,bind mount 進 container
CONTAINER="apex_mr-container"
IMAGE="apex_mr-image:with-gurobi"

# 允許 X server
if command -v xhost &>/dev/null; then
    xhost +local:docker
fi

# 看 container 在不在
if docker ps -a --format '{{.Names}}' | grep -q "^${CONTAINER}$"; then
    STATE=$(docker inspect -f '{{.State.Status}}' "$CONTAINER")
    if [ "$STATE" = "running" ]; then
        echo "Container 已在跑,attach 進去(會開新的 bash session)..."
        sudo docker exec -it "$CONTAINER" bash
    else
        echo "Container 存在但已停止,啟動並 attach..."
        sudo docker start -ai "$CONTAINER"
    fi
else
    echo "Container 不存在,建立新的..."
    if [ ! -f "$LIC_PATH" ]; then
        echo "ERROR: 找不到 gurobi.lic at $LIC_PATH"
        exit 1
    fi
    sudo docker run -it \
        --gpus all \
        --env="DISPLAY" \
        --env="QT_X11_NO_MITSHM=1" \
        --env="GRB_LICENSE_FILE=/opt/gurobi/gurobi.lic" \
        --volume="/tmp/.X11-unix:/tmp/.X11-unix:rw" \
        --volume="$LIC_PATH:/opt/gurobi/gurobi.lic:ro" \
        --volume="$SRC_PATH:/root/catkin_ws/src/APEX-MR:rw" \
        --name="$CONTAINER" \
        "$IMAGE"
fi
