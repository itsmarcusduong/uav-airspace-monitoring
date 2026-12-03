#!/usr/bin/env python3
"""W11-03 (#187): so sanh ghep cap do ben (docs/w11/W11_PLAN.md muc C) tu ket qua Kaggle run 25. Chi bao cao, khong chon gi.

    python scripts/experiments/w11_robust_metrics.py --run results/W11/kaggle_run_25/w11_robust --out results/W11/robustness

- cong: "clean" phai cho `point` khop run 24 (w10_test_metrics.compare, sai khac <= 1e-6);
- moi bien doi: chi so `point` cua giao thuc test, Delta = bien doi - clean, CI 95% bootstrap theo video GHEP CAP (cung trong so
  cho hai ben; 10 000 lan, phan tang theo lop video, seed 20261129 = w10_test_metrics.boot_weights);
- "suy giam co y nghia": ca CI cua Delta nam ve phia xau (chi so cang cao cang tot: can tren < 0; ID switch va canh bao sai: can
  duoi > 0). Ket qua -> robustness_summary.json, robustness.csv.
"""
from __future__ import annotations

import argparse
import csv
import json
import logging
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
for sub in ("scripts/experiments", "scripts/alert", "scripts/pipeline", "scripts/kaggle", "scripts/tracking"):
    sys.path.insert(0, str(ROOT / sub))
import w10_test_metrics as tm  # noqa: E402

LOG = logging.getLogger("w11_robust_metrics")
RUN24 = ROOT / "results/W10/kaggle_run_24/w10_test/metrics/test_metrics.json"
LOWER_IS_BETTER = {"idsw_per_1000_gt_frames", "R0_fa_per_hour_nondrone", "R1_fa_per_hour_nondrone"}
SKIP = {"fa_reduction_R1_vs_R0"}             # ty so cua hai so dem rat nho tren 3,66 phut: chi bao diem, khong CI
ORDER = ["clean", "res_050", "res_025", "dark_050", "dark_025", "blur_s1", "blur_s2", "noise_s5", "noise_s15", "jpeg_q50", "jpeg_q20"]


def prepare(ev: Path):
    import yaml
    rois = yaml.safe_load((ROOT / "configs/roi_w6.yaml").read_text(encoding="utf-8"))
    poly = next(r["polygon"] for r in rois["rois"] if r["name"] == tm.ROI)
    acfg = yaml.safe_load((ROOT / "configs/alert_e1.yaml").read_text(encoding="utf-8"))
    data = tm.load(ev)
    return ([v["video_id"] for v in data["videos"]], [v["class_name"] for v in data["videos"]],
            (tm.APTable(data), tm.op_counts(data), tm.tracking_rows(data), tm.alert_rows(data, poly, acfg)))


def paired(clean, pert, classes, n: int, seed: int) -> dict:
    """CI 95% cua Delta (pert - clean) voi cung trong so video moi lan."""
    keys = [k for k in tm.point_metrics(*clean) if k not in SKIP]
    d = {k: [] for k in keys}; und = {k: 0 for k in keys}
    for w in tm.boot_weights(classes, n, seed):
        a, b = tm.point_metrics(*clean, w), tm.point_metrics(*pert, w)
        for k in keys:
            if a[k] is None or b[k] is None:
                und[k] += 1
            else:
                d[k].append(b[k] - a[k])
    out = {}
    for k in keys:
        v = np.array(d[k])
        ci = [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))] if len(v) else None
        worse = None if ci is None else (ci[0] > 0 if k in LOWER_IS_BETTER else ci[1] < 0)
        out[k] = {"delta_ci95": ci, "significant_degradation": worse, "reps_defined": int(len(v)), "reps_undefined": und[k]}
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", type=Path, required=True, help="thu muc w11_robust (moi bien doi mot thu muc con)")
    ap.add_argument("--run24", type=Path, default=RUN24)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--bootstrap", type=int, default=tm.BOOT_N)
    a = ap.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    codes = [c for c in ORDER if (a.run / c / "ap_preds.csv.gz").is_file()]
    if "clean" not in codes:
        raise SystemExit("thieu clean")
    vids, classes, clean = prepare(a.run / "clean")
    pc = tm.point_metrics(*clean)
    ref = json.loads(a.run24.read_text(encoding="utf-8"))["point"]
    gate = tm.compare(pc, ref)
    res = {"plan": "docs/w11/W11_PLAN.md muc C", "videos": len(vids), "bootstrap": {"n": a.bootstrap, "seed": tm.BOOT_SEED, "paired": True},
           "gate_clean_vs_run24": {"differences": gate[:20], "pass": not gate}, "codes": {}}
    if gate:
        LOG.error("clean khac run 24: %s", gate[:3])
    rows = []
    for c in codes:
        v2, cl2, objs = (vids, classes, clean) if c == "clean" else prepare(a.run / c)
        if v2 != vids or cl2 != classes:
            raise SystemExit(f"{c}: danh sach video khac clean")
        p = tm.point_metrics(*objs)
        entry = {"point": p}
        if c != "clean" and a.bootstrap:
            entry["paired"] = paired(clean, objs, classes, a.bootstrap, tm.BOOT_SEED)
        res["codes"][c] = entry
        for k, x in p.items():
            pr = entry.get("paired", {}).get(k, {})
            rows.append({"code": c, "metric": k, "value": x, "delta": None if x is None or pc[k] is None else x - pc[k],
                         "delta_ci_lo": (pr.get("delta_ci95") or [None, None])[0], "delta_ci_hi": (pr.get("delta_ci95") or [None, None])[1],
                         "significant_degradation": pr.get("significant_degradation")})
        LOG.info("%s: Drone AP50 %s, Drone R %s", c, p["AP50_Drone"], p["Drone_R"])
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "robustness_summary.json").write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    with (a.out / "robustness.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    return 0 if not gate else 1


if __name__ == "__main__":
    sys.exit(main())
