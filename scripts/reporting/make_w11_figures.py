#!/usr/bin/env python3
"""Hinh cho bao cao W11 va version v0.11 (doc file ket qua da commit, khong nhap tay so lieu).

    python scripts/reporting/make_w11_figures.py --out results/W11

- fig_w11_robust.png: Delta AP@0,5 Drone (bien doi - clean) kem CI 95% bootstrap ghep cap theo video va recall Drone
  tai conf 0,25 theo tung bien doi (results/W11/robustness/robustness_summary.json, run 25).
- fig_w11_bench.png: do tre p50 tung buoc cua C0 tren test (trung vi 3 lan) va RSS trong 60 phut chay on dinh, so voi
  W9 (results/W11/benchmark/benchmark_summary.json, results/W11/kaggle_run_26/w11_C0_rep1_stab/summary.json,
  results/W09/kaggle_run_20/w9_C0_rep1_stab/summary.json).
- fig_w11_ood.png: chi so dang ky truoc tren UAVDB (run 27d) va Anti-UAV300 (run 27c), va lop cua du doan phu tam GT
  (tham do; results/W11/kaggle_run_27*/w11_ood/*/ood_metrics.json, results/W11/ood/ood_explore_*.json).
"""
from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LOG = logging.getLogger("make_w11_figures")
INK, MUTED, GRID = "#1f1f1e", "#6b6a64", "#e4e3dd"
BLUE, LBLUE, ORANGE, GREEN, GREY = "#2a78d6", "#9fc0ea", "#eb6834", "#1b9e77", "#9a9890"
CLS_COL = {"Drone": BLUE, "Airplane": ORANGE, "Helicopter": GREEN, "Bird": "#7a5195"}
ROB = ROOT / "results/W11/robustness/robustness_summary.json"
BENCH = ROOT / "results/W11/benchmark/benchmark_summary.json"
STAB11 = ROOT / "results/W11/kaggle_run_26/w11_C0_rep1_stab/summary.json"
STAB9 = ROOT / "results/W09/kaggle_run_20/w9_C0_rep1_stab/summary.json"
OOD = {"UAVDB (run 27d)": (ROOT / "results/W11/kaggle_run_27d/w11_ood/uavdb/ood_metrics.json", ROOT / "results/W11/ood/ood_explore_uavdb.json"),
       "Anti-UAV300 RGB (run 27c)": (ROOT / "results/W11/kaggle_run_27c/w11_ood/antiuav300/ood_metrics.json", ROOT / "results/W11/ood/ood_explore_antiuav300.json")}
CODE_NAME = {"res_050": "Độ phân giải ×0,5", "res_025": "Độ phân giải ×0,25", "dark_050": "Làm tối ×0,5", "dark_025": "Làm tối ×0,25",
             "blur_s1": "Blur σ=1", "blur_s2": "Blur σ=2", "noise_s5": "Nhiễu σ=5", "noise_s15": "Nhiễu σ=15",
             "jpeg_q50": "JPEG q50", "jpeg_q20": "JPEG q20"}


def vn(x: float, n: int = 1) -> str:
    return f"{x:,.{n}f}".replace(",", " ").replace(".", ",").replace(" ", ".")


def style(ax, grid_axis: str = "y", nd: int | None = None):
    from matplotlib.ticker import FuncFormatter
    if nd is not None:
        (ax.xaxis if grid_axis == "x" else ax.yaxis).set_major_formatter(FuncFormatter(lambda v, _: vn(v, nd)))
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=8)
    (ax.yaxis if grid_axis == "y" else ax.xaxis).grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)


def robust_figure(out: Path, plt) -> None:
    s = json.loads(ROB.read_text(encoding="utf-8"))["codes"]
    codes = [c for c in CODE_NAME if c in s][::-1]
    clean = s["clean"]["point"]
    fig, axs = plt.subplots(1, 2, figsize=(9.0, 3.6), gridspec_kw={"width_ratios": [1.5, 1]}, sharey=True)
    ax = axs[0]
    for i, c in enumerate(codes):
        d = s[c]["point"]["AP50_Drone"] - clean["AP50_Drone"]
        lo, hi = s[c]["paired"]["AP50_Drone"]["delta_ci95"]
        sig = s[c]["paired"]["AP50_Drone"]["significant_degradation"]
        ax.plot([lo, hi], [i, i], color=MUTED, lw=1.4, zorder=2)
        ax.scatter([d], [i], s=28, color=ORANGE if sig else GREY, zorder=3)
        ax.text(hi + 0.015, i, vn(d, 3), va="center", fontsize=7, color=INK)
    ax.axvline(0, color=INK, lw=0.8)
    ax.set_yticks(range(len(codes))); ax.set_yticklabels([CODE_NAME[c] for c in codes], fontsize=8)
    ax.set_xlim(-0.95, 0.12)
    ax.set_xlabel("Δ AP@0,5 Drone so với clean (CI 95% ghép cặp theo video)", fontsize=8, color=MUTED)
    ax.set_title(f"Độ bền trên test (32 video), clean AP@0,5 Drone = {vn(clean['AP50_Drone'], 3)}", fontsize=8.5, color=INK, loc="left")
    style(ax, "x", 1)
    ax = axs[1]
    vals = [s[c]["point"]["Drone_R"] for c in codes]
    ax.barh(range(len(codes)), vals, color=BLUE, height=0.55)
    ax.axvline(clean["Drone_R"], color=INK, ls="--", lw=1)
    for i, v in enumerate(vals):
        inside = v > 0.7
        ax.text(v - 0.01 if inside else v + 0.01, i, vn(v, 3), va="center", ha="right" if inside else "left", fontsize=7, color="white" if inside else INK)
    ax.set_xlim(0, 1.05)
    ax.set_xlabel("Recall Drone tại conf 0,25", fontsize=8, color=MUTED)
    ax.set_title(f"Recall Drone tại conf 0,25 (vạch: clean {vn(clean['Drone_R'], 3)})", fontsize=8.5, color=INK, loc="left")
    style(ax, "x", 1); fig.tight_layout(); fig.savefig(out, dpi=170); plt.close(fig)


def bench_figure(out: Path, plt) -> None:
    b = json.loads(BENCH.read_text(encoding="utf-8"))
    st = b["timing"]["stage_p50_median_ms"]
    stages = [k for k in ("decode", "detect", "track", "alert", "persist") if k in st]
    fig, axs = plt.subplots(1, 2, figsize=(9.0, 3.1), gridspec_kw={"width_ratios": [1, 1.3]})
    ax = axs[0]
    ax.barh(stages[::-1], [st[k] for k in stages[::-1]], color=BLUE, height=0.55)
    for i, k in enumerate(stages[::-1]):
        ax.text(st[k] + 0.1, i, vn(st[k], 3), va="center", fontsize=7.5, color=INK)
    ax.set_xlim(0, max(st.values()) * 1.25)
    ax.set_xlabel("Độ trễ p50 (ms), trung vị 3 lần", fontsize=8, color=MUTED)
    ax.set_title(f"C0 trên test: {vn(b['timing']['fps_median'], 1)} FPS, p95 total {vn(b['timing']['p95_total_median'], 1)} ms", fontsize=8.5, color=INK, loc="left")
    style(ax, "x")
    ax = axs[1]
    for path, lab, col in ((STAB9, "W9, val (giữ độ trễ trong RAM)", LBLUE), (STAB11, "W11, test (ghi độ trễ xuống đĩa)", BLUE)):
        if path.is_file():
            mem = json.loads(path.read_text(encoding="utf-8"))["memory_samples"]
            ax.plot([m["minute"] for m in mem], [m["rss_mb"] for m in mem], color=col, lw=1.6, label=lab)
    ax.axvline(10, color=GREY, ls=":", lw=1)
    sb = b["stability"]
    ax.set_xlabel("Phút", fontsize=8, color=MUTED); ax.set_ylabel("RSS (MB)", fontsize=8, color=MUTED)
    ax.set_title(f"Chạy 60 phút: RSS phút 60 / phút 10 = {vn(sb['rss_ratio'], 4)} (ngưỡng 1,10)", fontsize=8.5, color=INK, loc="left")
    ax.legend(fontsize=7.5, frameon=False, loc="upper left")
    style(ax); fig.tight_layout(); fig.savefig(out, dpi=170); plt.close(fig)


def ood_figure(out: Path, plt) -> None:
    names = list(OOD)
    reg = {n: json.loads(OOD[n][0].read_text(encoding="utf-8"))["registered"] for n in names}
    exp = {n: json.loads(OOD[n][1].read_text(encoding="utf-8")) for n in names}
    fig, axs = plt.subplots(1, 2, figsize=(9.0, 3.2), gridspec_kw={"width_ratios": [1.15, 1]})
    ax = axs[0]
    mets = [("AP50_Drone", "AP@0,5 Drone"), ("Drone_R_at_0.25", "Recall Drone\n@0,25"), ("any_class_R_at_0.25", "Recall không xét\nlớp @0,25")]
    w = 0.36
    for j, (n, col) in enumerate(zip(names, (LBLUE, BLUE))):
        xs = [i + (j - 0.5) * w for i in range(len(mets))]
        vals = [reg[n][m] for m, _ in mets]
        ax.bar(xs, vals, width=w, color=col, label=n)
        for x, v in zip(xs, vals):
            ax.text(x, v + 0.004, vn(v, 4), ha="center", va="bottom", fontsize=7, color=INK)
    ax.set_xticks(range(len(mets))); ax.set_xticklabels([t for _, t in mets], fontsize=7.5)
    ax.set_ylim(0, 0.3); ax.legend(fontsize=7.5, frameon=False, loc="upper left")
    ax.set_title("Chỉ số đăng ký trước (W11_PLAN mục D)", fontsize=8.5, color=INK, loc="left")
    style(ax, "y", 2)
    ax = axs[1]
    for i, n in enumerate(names):
        ch = exp[n]["center_hit_at_0.25"]; tot = exp[n]["gt_boxes"]; left = 0.0
        for c in ("Drone", "Airplane", "Helicopter", "Bird"):
            v = ch["top_class"].get(c, 0) / tot
            ax.barh(i, v, left=left, color=CLS_COL[c], height=0.5, label=c if i == 0 else None)
            if v > 0.06:
                ax.text(left + v / 2, i, vn(100 * v, 0) + "%", ha="center", va="center", fontsize=7, color="white")
            left += v
        ax.text(left + 0.01, i, f"{vn(100 * ch['frac'], 1)}% GT", va="center", fontsize=7, color=INK)
    ax.set_yticks(range(len(names))); ax.set_yticklabels([f"{n}\ncạnh GT trung vị {vn(exp[n]['gt_side_px']['median'], 0)} px" for n in names], fontsize=7.5)
    ax.set_xlim(0, 0.62); ax.set_ylim(-0.6, 1.9)
    ax.set_xlabel("Tỷ lệ GT có tâm nằm trong dự đoán conf ≥ 0,25\n(chia theo lớp của dự đoán conf cao nhất)", fontsize=7.5, color=MUTED)
    ax.legend(fontsize=7, frameon=False, loc="upper left", ncol=4, handlelength=1.2, columnspacing=0.8)
    ax.set_title("Thăm dò: lớp của dự đoán phủ tâm GT", fontsize=8.5, color=INK, loc="left")
    style(ax, "x", 1); fig.tight_layout(); fig.savefig(out, dpi=170); plt.close(fig)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=ROOT / "results/W11")
    a = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams["font.family"] = "DejaVu Sans"
    a.out.mkdir(parents=True, exist_ok=True)
    for p in (ROB, BENCH, STAB11, *[x for v in OOD.values() for x in v]):
        if not p.is_file():
            raise SystemExit(f"thieu {p.relative_to(ROOT)}")
    for name, fn in (("fig_w11_robust.png", robust_figure), ("fig_w11_bench.png", bench_figure), ("fig_w11_ood.png", ood_figure)):
        fn(a.out / name, plt); LOG.info("%s", name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
