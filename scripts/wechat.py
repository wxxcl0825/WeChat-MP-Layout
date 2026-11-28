#!/usr/bin/env python3
"""Run the project CLI with Node 24+, using the bundled runtime when available."""
import os
import shutil
import subprocess
import sys
from pathlib import Path


def find_node():
    configured = os.environ.get("WECHAT_NODE")
    candidates = [configured] if configured else [
        shutil.which("node"),
        str(Path.home() / ".cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node"),
    ]
    for candidate in candidates:
        if not candidate or not Path(candidate).is_file():
            continue
        result = subprocess.run([candidate, "-p", "process.versions.node.split('.')[0]"], capture_output=True, text=True)
        if result.returncode == 0 and int(result.stdout.strip()) >= 24:
            return candidate
    raise SystemExit("Node 24+ is required. Install it or set WECHAT_NODE to its executable.")


if __name__ == "__main__":
    os.environ.setdefault("WECHAT_PYTHON", sys.executable)
    commands = {"clipboard": "read_clipboard.py", "study": "study.mjs", "images": "image_host.py", "contribute": "contribute.py"}
    command = sys.argv[1] if len(sys.argv) > 1 else ""
    if command in commands:
        target = Path(__file__).parent / commands[command]
        runtime = sys.executable if target.suffix == ".py" else find_node()
        os.execv(runtime, [runtime, str(target), *sys.argv[2:]])
    node = find_node()
    os.execv(node, [node, str(Path(__file__).with_suffix(".mjs")), *sys.argv[1:]])
