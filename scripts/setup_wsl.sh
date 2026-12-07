#!/usr/bin/env bash
# ============================================================
# setup_wsl.sh
# 在 WSL2 Ubuntu 22.04 內一鍵安裝 APEX-MR 開發環境需要的基礎工具。
# 用法:在 WSL 內執行
#   bash /mnt/d/APEX-MR/scripts/setup_wsl.sh
# ============================================================

set -euo pipefail

YELLOW='\033[1;33m'
GREEN='\033[0;32m'
NC='\033[0m'

step() { echo -e "\n${YELLOW}>>> $1${NC}"; }
done_msg() { echo -e "${GREEN}✓ $1${NC}"; }

# ------------------------------------------------------------
step "0. 確認在 WSL Ubuntu 內"
if ! grep -qi microsoft /proc/version 2>/dev/null; then
    echo "這個腳本只能在 WSL 內跑,你目前看起來不是。"
    exit 1
fi
if ! grep -q "22.04" /etc/os-release; then
    echo "警告:你不是 Ubuntu 22.04,可能會有意外。Ctrl+C 取消或 Enter 繼續。"
    read -r
fi
done_msg "環境檢查通過"

# ------------------------------------------------------------
step "1. 更新 apt 並裝基礎工具"
sudo apt update
sudo apt upgrade -y
sudo apt install -y \
    git curl wget unzip ca-certificates \
    build-essential cmake pkg-config \
    python3 python3-pip python3-venv \
    htop tree jq \
    x11-apps mesa-utils
done_msg "基礎工具安裝完成"

# ------------------------------------------------------------
step "2. 設定 Git 全域 user(如未設定)"
if [ -z "$(git config --global user.name || true)" ]; then
    read -rp "輸入你的 Git user.name: " gitname
    git config --global user.name "$gitname"
fi
if [ -z "$(git config --global user.email || true)" ]; then
    read -rp "輸入你的 Git user.email: " gitemail
    git config --global user.email "$gitemail"
fi
git config --global init.defaultBranch main
done_msg "Git 設定完成"

# ------------------------------------------------------------
step "3. 檢查 Docker 是否可用(預期 Docker Desktop 的 WSL 整合已開啟)"
if ! command -v docker &>/dev/null; then
    echo "⚠ 沒抓到 docker 指令。請確認:"
    echo "  1. Windows 端有開 Docker Desktop"
    echo "  2. Docker Desktop → Settings → Resources → WSL Integration"
    echo "     有把 Ubuntu-22.04 的 toggle 打開"
    echo "弄完之後重開這個 WSL terminal 再跑一次本腳本。"
    exit 1
fi
docker --version
done_msg "Docker CLI 抓到了"

# ------------------------------------------------------------
step "4. 跑一個小 container 確認 Docker daemon 通"
if docker run --rm hello-world >/dev/null 2>&1; then
    done_msg "Docker daemon 可正常溝通"
else
    echo "⚠ docker run 失敗。可能要把使用者加進 docker group:"
    echo "    sudo usermod -aG docker \$USER"
    echo "  然後重啟 WSL: 在 PowerShell 跑 'wsl --shutdown' 再重進 wsl"
fi

# ------------------------------------------------------------
step "5. 檢查 NVIDIA GPU 是否可用於 Docker"
if docker run --rm --gpus all nvidia/cuda:12.2.0-base-ubuntu22.04 nvidia-smi >/dev/null 2>&1; then
    done_msg "GPU 通了,Gazebo 等 3D 應用可用 NVIDIA 加速"
else
    echo "⚠ 沒抓到 GPU。如果你想用 NVIDIA 加速 Gazebo,請參考 INSTALL.md 第 4 節。"
    echo "  不裝也能跑,只是 Gazebo 會慢一點。"
fi

# ------------------------------------------------------------
step "6. 建立工作目錄 ~/research"
mkdir -p "$HOME/research"
done_msg "$HOME/research 已就緒"

# ------------------------------------------------------------
echo -e "\n${GREEN}=========================================${NC}"
echo -e "${GREEN}  WSL 基礎環境 OK!下一步:${NC}"
echo -e "${GREEN}  cd ~/research${NC}"
echo -e "${GREEN}  git clone https://github.com/intelligent-control-lab/APEX-MR.git${NC}"
echo -e "${GREEN}  cd APEX-MR/docker && bash build.sh${NC}"
echo -e "${GREEN}=========================================${NC}"
