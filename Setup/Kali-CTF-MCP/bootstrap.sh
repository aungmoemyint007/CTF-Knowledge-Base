#!/usr/bin/env bash
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
sudo apt update
sudo apt install -y python3 python3-venv python3-pip file binutils exiftool git unzip p7zip-full
python3 -m venv "$HERE/.venv"
"$HERE/.venv/bin/python" -m pip install --upgrade pip
"$HERE/.venv/bin/python" -m pip install -r "$HERE/requirements.txt"
mkdir -p "$HOME/ctf-lab/challenges"
"$HERE/.venv/bin/python" -m py_compile "$HERE/server.py"
echo "Ready: $HERE/.venv/bin/python $HERE/server.py"
echo "Workspace: $HOME/ctf-lab/challenges"
