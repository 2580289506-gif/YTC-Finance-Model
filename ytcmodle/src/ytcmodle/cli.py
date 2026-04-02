"""Minimal CLI entry for demos."""

from __future__ import annotations

import argparse


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="ytcmodle-demo",
        description="YtcModle (ytcmodle) — 余天赐 / 淮北师范大学",
    )
    parser.add_argument(
        "--quick",
        action="store_true",
        help="Run bundled quickstart logic (may need network for ccxt)",
    )
    args = parser.parse_args()
    if args.quick:
        from ytcmodle.quickstart import main as run_quick

        run_quick()
        return
    print(
        "ytcmodle 0.1.0 — 使用: ytcmodle-demo --quick 或 python -m ytcmodle.quickstart"
    )


if __name__ == "__main__":
    main()
