"""Arus Tenang Crypto — sandbox entrypoint (predicted-crypto-race-01).

The make.fun sandbox is network-isolated with env_secrets: false, so this
program does exactly one thing: copy the bind-by-receipt file PREDICTED.json
from the repository root (/bot) to /output/PREDICTED.json, byte for byte.
The live trading strategy itself is documented and implemented in
strategy.py and runs on the entrant's own infrastructure against
https://api.predicted.gg during the race window.
"""

from __future__ import annotations

import os
from pathlib import Path
import shutil
import sys


def main() -> int:
    bot_dir = Path(os.environ.get("MAKEFUN_BOT_DIR", "/bot"))
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    src = bot_dir / "PREDICTED.json"
    dst = output_dir / "PREDICTED.json"
    if not src.is_file():
        print(f"PREDICTED.json missing at {src}", file=sys.stderr)
        return 1
    try:
        # Byte-identical copy: the grader runs this twice and compares.
        shutil.copyfile(src, dst)
    except OSError as exc:
        print(f"PREDICTED.json could not be copied from {bot_dir}: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
