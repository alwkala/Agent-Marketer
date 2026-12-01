#!/usr/bin/env python3
"""Plugin PreToolUse hook entrypoint delegating to root tools/safety_gate.py."""
from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT_GATE = Path(__file__).resolve().parents[4] / "tools" / "safety_gate.py"


def main() -> int:
    if ROOT_GATE.exists():
        spec = importlib.util.spec_from_file_location("safety_gate", ROOT_GATE)
        if spec is not None and spec.loader is not None:
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            return int(mod.main())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
