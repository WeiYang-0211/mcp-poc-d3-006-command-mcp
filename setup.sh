#!/usr/bin/env bash
# D3-006: command-mcp at commit 99d8ce6
set -euo pipefail
cd "$(dirname "$0")"
python3 -m venv .venv 2>/dev/null || true
. .venv/bin/activate
[ -d src ] || git clone -q https://github.com/subhamoy-burman/command-mcp.git src
git -C src checkout -q 99d8ce68fc76dc592e214595c2410529832c621c
pip install -q -r src/requirements.txt
echo "ready: . .venv/bin/activate && python poc.py"
