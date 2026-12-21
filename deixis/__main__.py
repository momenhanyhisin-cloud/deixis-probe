"""CLI: python -m deixis <analyze|recode-template|agreement>."""

from __future__ import annotations

import argparse

from .analysis import main as analyze
from .recode import main_agreement, main_template


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="deixis", description="demonstrative activation probe")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("analyze", help="run the analysis and write results/activation.json")
    rt = sub.add_parser("recode-template", help="write a blank recoding template (60 rows)")
    rt.add_argument("--out", default="data/recode_template.csv")
    ag = sub.add_parser("agreement", help="compare two completed recoding CSVs")
    ag.add_argument("--a", required=True)
    ag.add_argument("--b", required=True)
    ag.add_argument("--json", help="write agreement JSON to this path")
    args = p.parse_args(argv)
    if args.cmd == "analyze":
        analyze()
    elif args.cmd == "recode-template":
        main_template(args.out)
    elif args.cmd == "agreement":
        from pathlib import Path
        return main_agreement(Path(args.a), Path(args.b),
                              Path(args.json) if args.json else None)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())