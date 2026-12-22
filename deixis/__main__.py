"""CLI: python -m deixis <analyze|recode-template|agreement|disagreements|probe-template|probe-check>."""

from __future__ import annotations

import argparse

from .analysis import main as analyze
from .recode import main_agreement, main_disagreements, main_template
from .probe import check_file as probe_check, render as probe_render, write_template as probe_template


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
    dg = sub.add_parser("disagreements", help="export disagreeing cells for adjudication")
    dg.add_argument("--a", required=True)
    dg.add_argument("--b", required=True)
    dg.add_argument("--out", required=True)
    pt = sub.add_parser("probe-template", help="write the D-P1–D-P5 minimal-pair probe template")
    pt.add_argument("--out", default="data/probe_template.csv")
    pc = sub.add_parser("probe-check", help="validate a completed D-P1–D-P5 probe CSV")
    pc.add_argument("--csv", required=True)
    pc.add_argument("--json", help="write result JSON")
    args = p.parse_args(argv)
    if args.cmd == "analyze":
        analyze()
    elif args.cmd == "recode-template":
        main_template(args.out)
    elif args.cmd == "agreement":
        from pathlib import Path
        return main_agreement(Path(args.a), Path(args.b),
                              Path(args.json) if args.json else None)
    elif args.cmd == "disagreements":
        from pathlib import Path
        return main_disagreements(Path(args.a), Path(args.b), Path(args.out))
    elif args.cmd == "probe-template":
        print(f"probe template -> {probe_template(args.out)}")
    elif args.cmd == "probe-check":
        from pathlib import Path
        import json
        rep = probe_check(args.csv)
        print(probe_render(rep))
        if args.json:
            Path(args.json).write_text(json.dumps(rep, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return 0 if rep["ok"] else 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
