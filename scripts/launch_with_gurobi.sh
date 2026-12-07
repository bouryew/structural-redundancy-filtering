#!/bin/bash
# ============================================================
# launch_with_gurobi.sh
# 第一次建立 APEX-MR container 用。之後重連請用 run.sh。
#
# 跟作者原版 launch.sh 的差別:
#   1. 把 Windows 端的 D:\APEX-MR\gurobi.lic 掛進 container
#   2. 設好 GRB_LICENSE_FILE 環境變數
#
# 部署位置:WSL 內 ~/APEX-MR/docker/launch_with_gurobi.sh
# 用法:
#   cd ~/APEX-MR/docker
#   bash launch_with_gurobi.sh
# ============================================================
set -e

# 1. 允許 X server(讓 Rviz / Gazebo 能跳視窗)
xhost +local:docker

# 2. 找 gurobi.lic(放在 D:\APEX-MR\gurobi.lic,WSL 路徑是 /mnt/d/APEX-MR/...)
LIC_PATH="/mnt/d/APEX-MR/gurobi.lic"
if [ ! -f "$LIC_PATH" ]; then
    echo "ERROR: 找不到 gurobi.lic at $LIC_PATH"
    echo "請確認 D:\\APEX-MR\\gurobi.lic 存在(WLS Academic License 版)"
    exit 1
fi

# 3. 啟動 container
sudo docker run -it \
    --gpus all \
    --env="DISPLAY" \
    --env="QT_X11_NO_MITSHM=1" \
    --env="GRB_LICENSE_FILE=/opt/gurobi/gurobi.lic" \
    --volume="/tmp/.X11-unix:/tmp/.X11-unix:rw" \
    --volume="$LIC_PATH:/opt/gurobi/gurobi.lic:ro" \
    --name=apex_mr-container \
    apex_mr-image
