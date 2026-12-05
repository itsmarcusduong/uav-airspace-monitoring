#!/usr/bin/env python3
"""Hinh cho bao cao W12 va version v0.12 (doc file ket qua da commit, khong nhap tay so lieu).

    python scripts/reporting/make_w12_figures.py --out results/W12

- fig_w12_ablation.png: Delta (bien the - B0) kem CI 95% bootstrap ghep cap theo video cho 4 chi so, val 38 video (run 28;
  results/W12/ablation/ablation_summary.json). A0 = R0 so voi R1 tren cung track B0.
- fig_w12_uavdb.png: chi so tren UAVDB val theo cau hinh U0/U1/U2 va thong luong so voi NFR1 (run 29a;
  results/W12/uavdb/uavdb_selection.json).
"""
from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LOG = logging.getLogger("make_w12_figures")
INK, MUTED, GRID = "#1f1f1e", "#6b6a64", "#e4e3dd"
BLUE, LBLUE, ORANGE, GREY, GREEN = "#2a78d6", "#9fc0ea", "#eb6834", "#9a9890", "#1b9e77"
ABL = ROOT / "results/W12/ablation/ablation_summary.json"
SEL = ROOT / "results/W12/uavdb/uavdb_selection.json"
NAME = {"P0": "P0: NMS cùng lớp 0,7", "P1": "P1: NMS không xét lớp", "T1": "T1: BoT-SORT-e1", "A0": "A0: luật R0 (so với R1)"}


def vn(x: float, n: int = 1) -> str:
    s = f"{x:,.{n}f}".replace(",", " ").replace(".", ",").replace(" ", ".")
    return s.replace("-", "−")


def style(ax, grid_axis: str = "y", nd: int | None = None):
    from matplotlib.ticker import FuncFormatter
    if nd is not None:
        (ax.xaxis if grid_axis == "x" else ax.yaxis).set_major_formatter(FuncFormatter(lambda v, _: vn(v, nd)))
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=7.5)
    (ax.yaxis if grid_axis == "y" else ax.xaxis).grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)


def ablation_figure(out: Path, plt) -> None:
    r = json.loads(ABL.read_text(encoding="utf-8"))
    panels = [("AP50_Drone", "Δ AP@0.5 Drone", ["P0", "P1", "T1"], 3), ("Drone_P", "Δ Precision Drone @0,25", ["P0", "P1", "T1"], 3),
              ("idsw_per_1000_gt_frames", "Δ ID switch / 1000 frame GT", ["P0", "P1", "T1"], 1),
              ("R1_fa_per_hour_nondrone", "Δ cảnh báo sai / giờ (video không Drone)", ["P0", "P1", "T1", "A0"], 0)]
    fig, axs = plt.subplots(2, 2, figsize=(9.0, 5.4), sharey=False)
    for ax, (k, title, codes, nd) in zip(axs.ravel(), panels):
        codes = codes[::-1]
        for i, c in enumerate(codes):
            x = r["variants"][c]["delta"]["fa_per_hour_nondrone" if c == "A0" else k]
            lo, hi = x["ci95"]
            col = ORANGE if x["direction"] == "worse" else (GREEN if x["direction"] == "better" else GREY)
            ax.plot([lo, hi], [i, i], color=MUTED, lw=1.4, zorder=2)
            ax.scatter([x["delta"]], [i], s=26, color=col, zorder=3)
            ax.text(x["delta"], i + 0.22, vn(x["delta"], nd), ha="center", fontsize=7, color=INK)
        ax.axvline(0, color=INK, lw=0.8)
        ax.set_yticks(range(len(codes))); ax.set_yticklabels([NAME[c].split(":")[0] for c in codes], fontsize=8)
        ax.set_ylim(-0.6, len(codes) - 0.3)
        ax.set_title(title, fontsize=8, color=INK, loc="left")
        style(ax, "x", nd if nd else 0)
    fig.text(0.01, 0.01, "Cam: kém hơn B0 có ý nghĩa (CI 95% ghép cặp theo video không chứa 0); xám: không khác có ý nghĩa.\n"
             "P0 NMS cùng lớp 0,7 · P1 NMS không xét lớp · T1 BoT-SORT-e1 · A0 luật R0 trên cùng track B0.", fontsize=7, color=MUTED)
    fig.tight_layout(rect=(0, 0.07, 1, 1)); fig.savefig(out, dpi=170); plt.close(fig)


def uavdb_figure(out: Path, plt) -> None:
    s = json.loads(SEL.read_text(encoding="utf-8"))
    cs = ["U0", "U1", "U2"]; c = s["candidates"]
    fig, axs = plt.subplots(1, 2, figsize=(9.0, 3.1), gridspec_kw={"width_ratios": [1.4, 1]})
    ax = axs[0]
    mets = [("AP50_Drone", "AP@0.5 Drone"), ("Drone_R_at_0.25", "Recall Drone @0,25"), ("any_class_R_at_0.25_diagnostic", "Recall không xét lớp\n(chẩn đoán)")]
    w = 0.26; cols = {"U0": LBLUE, "U1": BLUE, "U2": GREY}
    for j, u in enumerate(cs):
        xs = [i + (j - 1) * w for i in range(len(mets))]
        vals = [c[u][m] for m, _ in mets]
        ax.bar(xs, vals, width=w, color=cols[u], label={"U0": "U0 imgsz 640", "U1": "U1 imgsz 1280", "U2": "U2 chia ô 640 (loại: NFR1)"}[u])
        for x, v in zip(xs, vals):
            ax.text(x, v + 0.01, vn(v, 3), ha="center", va="bottom", fontsize=6.5, color=INK)
    ax.set_xticks(range(len(mets))); ax.set_xticklabels([t for _, t in mets], fontsize=7.5)
    ax.set_ylim(0, 0.68); ax.legend(fontsize=7, frameon=False, loc="upper left")
    ax.set_title(f"UAVDB val ({c['U0']['images']:,} ảnh".replace(",", ".") + f", {len(s['val_groups'])} nhóm camera)", fontsize=8.5, color=INK, loc="left")
    style(ax, "y", 1)
    ax = axs[1]
    vals = [c[u]["throughput_img_s"] for u in cs]
    ax.barh(cs[::-1], vals[::-1], color=[cols[u] for u in cs[::-1]], height=0.5)
    for i, u in enumerate(cs[::-1]):
        ax.text(c[u]["throughput_img_s"] + 1, i, f"{vn(c[u]['throughput_img_s'], 1)} ảnh/s · p95 {vn(c[u]['p95_ms'], 0)} ms", va="center", fontsize=7, color=INK)
    ax.axvline(s["rule"]["nfr1"]["throughput_img_s_min"], color=ORANGE, ls="--", lw=1)
    ax.text(s["rule"]["nfr1"]["throughput_img_s_min"] + 1, 2.45, "NFR1 ≥ 15 ảnh/s", fontsize=7, color=ORANGE)
    ax.set_xlim(0, 150); ax.set_ylim(-0.5, 2.8)
    ax.set_title(f"Thông lượng T4, batch 1 · chọn: {s['choice']}", fontsize=8.5, color=INK, loc="left")
    style(ax, "x", 0)
    fig.tight_layout(); fig.savefig(out, dpi=170); plt.close(fig)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=ROOT / "results/W12")
    a = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams["font.family"] = "DejaVu Sans"
    for p in (ABL, SEL):
        if not p.is_file():
            raise SystemExit(f"thieu {p.relative_to(ROOT)}")
    a.out.mkdir(parents=True, exist_ok=True)
    for name, fn in (("fig_w12_ablation.png", ablation_figure), ("fig_w12_uavdb.png", uavdb_figure)):
        fn(a.out / name, plt); LOG.info("%s", name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
