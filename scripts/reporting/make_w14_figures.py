#!/usr/bin/env python3
"""Hinh cho W14 (release): so kiem tra trong Evidence/W01-W13 theo tuan (doc test-results.json, khong nhap tay).

    python scripts/reporting/make_w14_figures.py --out results/W14
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=ROOT / "results/W14")
    a = ap.parse_args()
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams["font.family"] = "DejaVu Sans"
    weeks, npass, ntot = [], [], []
    for k in range(1, 14):
        d = json.loads((ROOT / f"Evidence/W{k:02d}/test-results.json").read_text(encoding="utf-8"))
        weeks.append(f"W{k}"); npass.append(sum(c["status"] == "PASS" for c in d["checks"])); ntot.append(len(d["checks"]))
    fig, ax = plt.subplots(figsize=(8.0, 3.0))
    ax.bar(weeks, npass, color="#2a78d6", width=0.6)
    for i, (p, t) in enumerate(zip(npass, ntot)):
        ax.text(i, p + 4, f"{p}/{t}", ha="center", fontsize=7, color="#1f1f1e")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(labelsize=8, colors="#6b6a64"); ax.yaxis.grid(True, color="#e4e3dd"); ax.set_axisbelow(True)
    ax.set_ylabel("Số kiểm tra PASS", fontsize=8)
    ax.set_title("Kiểm tra trong Evidence/WXX/test-results.json theo tuần (gồm pytest)", fontsize=9, loc="left")
    a.out.mkdir(parents=True, exist_ok=True)
    fig.tight_layout(); fig.savefig(a.out / "fig_w14_evidence_by_week.png", dpi=170); plt.close(fig)
    print("saved", a.out / "fig_w14_evidence_by_week.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
