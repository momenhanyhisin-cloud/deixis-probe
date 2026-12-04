"""Figure: window-active rates by form group under both codings."""

from __future__ import annotations

import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .data import ROOT

plt.rcParams["svg.fonttype"] = "none"


def main() -> None:
    res = json.loads((ROOT / "results" / "activation.json").read_text())
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    codings = ["semantic", "lexical"]
    x = range(len(codings))
    w = 0.32
    for off, grp, color in ((-w / 2, "proximal", "#1f77b4"),
                            (w / 2, "distal", "#ff7f0e")):
        rates, los, his = [], [], []
        for c in codings:
            m = res["main"][c]
            r = m[f"{grp}_rate"]
            lo, hi = m[f"{grp}_wilson95"]
            rates.append(r)
            los.append(r - lo)
            his.append(hi - r)
        ax.bar([i + off for i in x], rates, width=w, color=color,
               label=f"{grp} (this/these)" if grp == "proximal" else "distal (that/those)",
               yerr=[los, his], capsize=4, error_kw={"lw": 1})
    ax.set_xticks(list(x))
    ax.set_xticklabels(["semantic coding (manual)", "lexical proxy (automatic)"])
    ax.set_ylabel("window-active rate")
    ax.set_ylim(0, 0.85)
    ax.set_title("Activation hypothesis not supported: rates overlap under both codings",
                 fontsize=11)
    ax.legend(fontsize=8, loc="upper right")
    fig.tight_layout()
    out = ROOT / "figures"
    out.mkdir(exist_ok=True)
    fig.savefig(out / "activation_rates.svg", metadata={"Date": None})
    fig.savefig(out / "activation_rates.png", dpi=150, metadata={"Software": None})
    print(f"wrote {out / 'activation_rates.svg'}")


if __name__ == "__main__":
    main()
