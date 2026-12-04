"""CLI: python -m deixis analyze"""

from __future__ import annotations

import argparse

from .analysis import main as analyze


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="deixis", description="demonstrative activation probe")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("analyze", help="run the analysis and write results/activation.json")
    args = p.parse_args(argv)
    if args.cmd == "analyze":
        analyze()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
