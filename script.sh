#!/usr/bin/env bash
#
# setup.sh — bootstrap a fresh VM (Ubuntu/Debian) to run this project.
#
# Installs: Python 3.11, venv, project pip dependencies, Docker + Docker
# Compose (for the Elasticsearch/Kibana dashboard stack), and Jupyter.
#
# Usage:
#   git clone <repo-url>
#   cd soc-fp-reduction-cicids2017
#   chmod +x setup.sh
#   ./setup.sh

set -euo pipefail

# Ensure we always operate from the repo root, regardless of where the
# script is invoked from.
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "=== 1/6: Updating system packages ==="
sudo apt-get update -y
sudo apt-get upgrade -y

echo "=== 2/6: Installing system prerequisites ==="
sudo apt-get install -y \
    software-properties-common \
    ca-certificates \
    curl \
    gnupg \
    git \
    build-essential \
    unzip

echo "=== 3/6: Installing Python 3.11 ==="
if ! command -v python3.11 &>/dev/null; then
    sudo add-apt-repository -y ppa:deadsnakes/ppa
    sudo apt-get update -y
    sudo apt-get install -y python3.11 python3.11-venv python3.11-dev
else
    echo "python3.11 already installed, skipping"
fi

echo "=== 4/6: Creating virtual environment and installing Python dependencies ==="
python3.11 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
pip install pytest flake8 nbval

echo "=== 5/6: Installing Docker + Docker Compose (for the Kibana dashboard) ==="
if ! command -v docker &>/dev/null; then
    sudo install -m 0755 -d /etc/apt/keyrings
    curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
    sudo chmod a+r /etc/apt/keyrings/docker.gpg
    echo \
        "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
        $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | \
        sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
    sudo apt-get update -y
    sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin
    sudo usermod -aG docker "$USER"
    echo "NOTE: log out and back in (or run 'newgrp docker') for docker group membership to take effect."
else
    echo "Docker already installed, skipping"
fi

echo "=== 6/6: Preparing data directories ==="
mkdir -p data/raw data/processed
echo "Place your CICIDS2017 CSV files in data/raw/ before running the notebooks."

echo ""
echo "=== Setup complete ==="
echo "Next steps:"
echo "  1. source venv/bin/activate"
echo "  2. Download CICIDS2017 and place CSVs in data/raw/"
echo "  3. jupyter notebook   # then open notebooks/01_eda.ipynb"
echo "  4. (optional, for the dashboard) cd dashboard && docker compose up -d"
