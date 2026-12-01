#!/usr/bin/env python3
"""Hinh cho bao cao W10 va version v0.10 (doc file ket qua da commit, khong nhap tay so lieu).

    python scripts/reporting/make_w10_figures.py --out results/W10

- fig_w10_test.png: AP@0.5 theo lop tren test kem CI 95% bootstrap theo video; P/R/F1 Drone tai conf 0,25 so voi
  nguong ADR-0005 (results/W10/kaggle_run_24/w10_test/metrics/test_metrics.json).
- fig_w10_neg.png: canh bao sai/gio R0, R1 theo nguon am tinh, kem can tren Poisson 95%
  (results/W10/neg_eval/neg_eval_summary.json).
- fig_w10_hn.png: thi nghiem hard negative - recall Drone tren val va ty le frame co Drone tren neg_eval, v1 so voi
  3 seed -hn; vach dut la gioi han cua ADR-0011 muc 4 (results/W10/hn/hn_decision.json).
"""
from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/alert"))
LOG = logging.getLogger("make_w10_figures")
INK, MUTED, GRID = "#1f1f1e", "#6b6a64", "#e4e3dd"
BLUE, LBLUE, ORANGE, GREEN, GREY = "#2a78d6", "#9fc0ea", "#eb6834", "#1b9e77", "#9a9890"
TEST = ROOT / "results/W10/kaggle_run_24/w10_test/metrics/test_metrics.json"
NEG = ROOT / "results/W10/neg_eval/neg_eval_summary.json"
HN = ROOT / "results/W10/hn/hn_decision.json"
SRC_NAME = {"fbd_sv_2024": "FBD-SV-2024", "svanstrom_val_nondrone": "Svanström val (không Drone)",
            "svanstrom_test_nondrone": "Svanström test (không Drone)", "wikimedia_commons_v1_v2": "Wikimedia Commons v1+v2",
            "airbirds_run23": "AirBirds (run 23, giao thức)", "airbirds_run23c_osd_masked": "AirBirds (run 23c, xoá OSD)"}


def vn(x: float, n: int = 1) -> str:
    return f"{x:,.{n}f}".replace(",", " ").replace(".", ",").replace(" ", ".")


def style(ax, grid_axis: str = "y"):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=8)
    (ax.yaxis if grid_axis == "y" else ax.xaxis).grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)


def test_figure(out: Path, plt) -> None:
    t = json.loads(TEST.read_text(encoding="utf-8"))
    bs = t["bootstrap"]["metrics"]; pt = t["point"]
    fig, axs = plt.subplots(1, 2, figsize=(9.0, 3.1), gridspec_kw={"width_ratios": [1.35, 1]})
    names = ["mAP50", "AP50_Drone", "AP50_Bird", "AP50_Airplane", "AP50_Helicopter"]
    lbl = ["mAP@0,5", "Drone", "Bird", "Airplane", "Helicopter"]
    vals = [pt[n] for n in names]
    lo = [v - bs[n]["ci95"][0] for v, n in zip(vals, names)]; hi = [bs[n]["ci95"][1] - v for v, n in zip(vals, names)]
    ax = axs[0]
    bars = ax.bar(lbl, vals, yerr=[lo, hi], capsize=3, color=[INK] + [BLUE] * 4, width=0.55, ecolor=MUTED)
    for r, v in zip(bars, vals):
        ax.text(r.get_x() + r.get_width() / 2, 0.03, vn(v, 3), ha="center", va="bottom", fontsize=7.5, color="white")
    ax.axhline(0.80, ls="--", lw=1, color=ORANGE); ax.text(-0.45, 1.0, "vạch cam: AP@0,5 Drone ≥ 0,80 (ADR-0005)", fontsize=7, color=ORANGE, ha="left", va="bottom")
    ax.set_ylim(0, 1.05)
    ax.set_title(f"AP@0,5 trên test ({t['videos']} video), thanh lỗi: CI 95% bootstrap theo video", fontsize=8.5, color=INK, loc="left")
    style(ax)
    ax = axs[1]
    names = ["Drone_P", "Drone_R", "Drone_F1"]
    vals = [pt[n] for n in names]
    lo = [v - bs[n]["ci95"][0] for v, n in zip(vals, names)]; hi = [bs[n]["ci95"][1] - v for v, n in zip(vals, names)]
    ok = [t["adr0005"]["drone_precision_ge_0.85"], t["adr0005"]["drone_recall_ge_0.85"], None]
    col = [GREEN if o else (ORANGE if o is False else GREY) for o in ok]
    bars = ax.bar(["Precision", "Recall", "F1"], vals, yerr=[lo, hi], capsize=3, color=col, width=0.5, ecolor=MUTED)
    for r, v, o in zip(bars, vals, ok):
        ax.text(r.get_x() + r.get_width() / 2, 0.03, vn(v, 3) + ("" if o is None else ("\nđạt" if o else "\nkhông đạt")),
                ha="center", va="bottom", fontsize=7.5, color="white")
    ax.axhline(0.85, ls="--", lw=1, color=INK); ax.text(2.35, 0.86, "ADR-0005: ≥ 0,85", fontsize=7, color=INK, ha="right", va="bottom")
    ax.set_ylim(0, 1.05)
    ax.set_title("Drone tại conf 0,25 (e1pipe C0)", fontsize=8.5, color=INK, loc="left")
    style(ax); fig.tight_layout(); fig.savefig(out, dpi=170); plt.close(fig)


def neg_figure(out: Path, plt) -> None:
    import evaluate_alerts as ea  # noqa: E402
    s = json.loads(NEG.read_text(encoding="utf-8"))
    rows = [(SRC_NAME[r["source"]], r["minutes"], r["r0"], r["r1"]) for r in s["sources"]]
    for key, name in (("total_without_airbirds", "Tổng không AirBirds"), ("total_with_airbirds_run23", "Tổng có AirBirds (run 23)")):
        x = s[key]; rows.append((name, x["minutes"], x["R0"]["false_alerts"], x["R1"]["false_alerts"]))
    rows = rows[::-1]
    fig, ax = plt.subplots(figsize=(9.0, 3.9))
    y = range(len(rows)); h = 0.38
    for off, idx, col, lab in ((h / 2, 2, LBLUE, "R0 (chỉ detector)"), (-h / 2, 3, BLUE, "R1 (theo track)")):
        rate = [r[idx] / (r[1] / 60) for r in rows]
        up = [ea.poisson_upper(r[idx]) / (r[1] / 60) - v for r, v in zip(rows, rate)]
        ax.barh([i + off for i in y], rate, height=h, xerr=[[0] * len(rows), up], color=col, ecolor=MUTED, capsize=2, label=lab)
    ax.set_yticks(list(y)); ax.set_yticklabels([f"{r[0]} · {vn(r[1], 1)} phút" for r in rows], fontsize=7.5)
    ax.set_xlabel("Cảnh báo sai mỗi giờ (thanh lỗi: cận trên Poisson 95%)", fontsize=8, color=MUTED)
    ax.legend(fontsize=7.5, frameon=False, loc="lower right")
    ax.set_title("Cảnh báo sai theo nguồn âm tính, mô hình v1 s20261030, cấu hình C0, ROI center_hex", fontsize=8.5, color=INK, loc="left")
    style(ax, "x"); fig.tight_layout(); fig.savefig(out, dpi=170); plt.close(fig)


def hn_figure(out: Path, plt) -> None:
    d = json.loads(HN.read_text(encoding="utf-8"))
    v1 = d["v1"]; fig, ax = plt.subplots(figsize=(7.0, 3.2))
    pts = [("v1 s20261030", v1["neg_drone_frames"] / v1["neg_frames"], v1["drone_recall"], INK)]
    for s, x in sorted(d["per_seed"].items()):
        pts.append((f"-hn s{s}", x["neg_drone_frames"] / x["neg_frames"], x["drone_recall"], ORANGE if int(s) == d["representative_seed"] else LBLUE))
    for lab, x, yv, col in pts:
        ax.scatter([100 * x], [yv], s=40, color=col, zorder=3)
        ax.annotate(lab, (100 * x, yv), textcoords="offset points", xytext=(6, 4), fontsize=7.5, color=INK)
    ax.axhline(v1["drone_recall"] - 0.02, ls="--", lw=1, color=ORANGE)
    ax.text(0.12, v1["drone_recall"] - 0.0195, "giới hạn: recall Drone giảm ≤ 0,02", fontsize=7, color=ORANGE, va="bottom")
    from matplotlib.ticker import FuncFormatter
    ax.set_xscale("log"); ax.set_xlim(0.1, 40)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: vn(v, 1 if v < 1 else 0)))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: vn(v, 3)))
    ax.set_xlabel("% frame có detection Drone trên neg_eval (thang log)", fontsize=8, color=MUTED)
    ax.set_ylabel("Recall Drone trên val", fontsize=8, color=MUTED)
    ax.set_title("Hard negative: ít Drone sai trên âm tính hơn nhưng recall Drone giảm (cam: seed đại diện)", fontsize=8.5, color=INK, loc="left")
    style(ax); fig.tight_layout(); fig.savefig(out, dpi=170); plt.close(fig)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=ROOT / "results/W10")
    a = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams["font.family"] = "DejaVu Sans"
    a.out.mkdir(parents=True, exist_ok=True)
    for name, fn, need in (("fig_w10_test.png", test_figure, TEST), ("fig_w10_neg.png", neg_figure, NEG), ("fig_w10_hn.png", hn_figure, HN)):
        if not need.is_file():
            raise SystemExit(f"thieu {need.relative_to(ROOT)}")
        fn(a.out / name, plt); LOG.info("%s", name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
