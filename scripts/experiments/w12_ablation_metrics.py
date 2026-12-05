#!/usr/bin/env python3
"""W12-01 (#205): bang ablation mot yeu to tren val Svanstrom tu Kaggle run 28 (docs/w12/W12_PLAN.md muc A). Chi bao cao.

    python scripts/experiments/w12_ablation_metrics.py --run results/W12/kaggle_run_28/w12_ablation --out results/W12/ablation

- cong (W12_PLAN muc A): track cua B0 qua cong tai tao W9 (w9_bench_select.gate_b) so voi run 17 tren val. Khong dat -> khong bao
  bien the nao (ma thoat 1, summary ghi ly do);
- moi bien the P0, P1, T1: chi so `point` cua giao thuc run 24, Delta = bien the - B0, CI 95% bootstrap ghep cap theo video (cung trong
  so hai ben moi lan; 10 000 lan; phan tang theo lop video; seed 20261206);
- A0 (R0): cung track B0, Delta = R0 - R1 cho event recall va canh bao sai / gio tren video khong Drone;
- co: "khac co y nghia" = CI khong chua 0, kem huong (tot hon / kem hon); mAP@0.5:0.95 |Delta| < 0,01 -> "hoa" (mot seed).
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
import w11_robust_metrics as rm  # noqa: E402

LOG = logging.getLogger("w12_ablation_metrics")
SEED = 20261206
N = 10_000
VARIANTS = ["P0", "P1", "T1"]
LOWER_IS_BETTER = rm.LOWER_IS_BETTER
SKIP = rm.SKIP
TIE_MAP5095 = 0.01
A0_PAIRS = {"event_recall": ("R0_event_recall", "R1_event_recall"), "fa_per_hour_nondrone": ("R0_fa_per_hour_nondrone", "R1_fa_per_hour_nondrone")}
REUSED = {   # W12_PLAN muc A: lay lai, khong chay lai
    "seeds_v1_hn": {"source": "results/W10/hn/hn_decision.json", "note": "3 seed v1 va 3 seed -hn tren val (W10)"},
    "runtime_C0_C1_C2_CPU": {"source": "results/W09/benchmark/benchmark_summary.json", "note": "W9, val"},
    "imgsz_train": {"source": "results/W04/comparison_w4.csv", "note": "W4, mo hinh khac B0, chi tham khao"},
}


def flag(k: str, ci, delta) -> dict:
    if ci is None or delta is None:
        return {"significant": None, "direction": None, "tie": None}
    sig = ci[0] > 0 or ci[1] < 0
    better = (delta < 0) if k in LOWER_IS_BETTER else (delta > 0)
    tie = abs(delta) < TIE_MAP5095 if k == "mAP50_95" else None
    return {"significant": bool(sig), "direction": ("better" if better else "worse") if sig else None, "tie": tie}


def ci_of(v: list) -> list | None:
    return [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))] if v else None


def summarize(run: Path, n: int = N, seed: int = SEED, run17: Path | None = None) -> dict:
    import w9_bench_select as bs
    res = {"plan": "docs/w12/W12_PLAN.md muc A", "split": "val", "bootstrap": {"n": n, "seed": seed, "paired": True}, "reused": REUSED}
    gate = bs.gate_b(run / "B0", **({"run17": run17} if run17 else {}))
    res["gate_B0_vs_run17"] = gate
    if not gate["pass"]:
        res["note"] = "cong B0 khong dat: khong bao bien the nao (W12_PLAN muc A)"
        return res
    vids, classes, b0 = rm.prepare(run / "B0")
    objs = {}
    for c in VARIANTS:
        v2, cl2, o = rm.prepare(run / c)
        if v2 != vids or cl2 != classes:
            raise SystemExit(f"{c}: danh sach video khac B0")
        objs[c] = o
    pb = tm.point_metrics(*b0)
    keys = [k for k in pb if k not in SKIP]
    pts = {c: tm.point_metrics(*o) for c, o in objs.items()}
    d = {c: {k: [] for k in keys} for c in VARIANTS}
    a0 = {k: [] for k in A0_PAIRS}
    for w in tm.boot_weights(classes, n, seed):
        x0 = tm.point_metrics(*b0, w)
        for k, (r0, r1) in A0_PAIRS.items():
            if x0[r0] is not None and x0[r1] is not None:
                a0[k].append(x0[r0] - x0[r1])
        for c, o in objs.items():
            x = tm.point_metrics(*o, w)
            for k in keys:
                if x[k] is not None and x0[k] is not None:
                    d[c][k].append(x[k] - x0[k])
    res.update({"videos": len(vids), "strata": {c: classes.count(c) for c in sorted(set(classes))}, "B0": {"point": pb}, "variants": {}})
    for c in VARIANTS:
        e = {"point": pts[c], "delta": {}}
        for k in keys:
            dl = None if pts[c][k] is None or pb[k] is None else pts[c][k] - pb[k]
            ci = ci_of(d[c][k])
            e["delta"][k] = {"delta": dl, "ci95": ci, "reps_defined": len(d[c][k]), **flag(k, ci, dl)}
        res["variants"][c] = e
    e = {"point": {k: {"R0": pb[r0], "R1": pb[r1]} for k, (r0, r1) in A0_PAIRS.items()}, "delta": {}}
    for k, (r0, r1) in A0_PAIRS.items():
        dl = None if pb[r0] is None or pb[r1] is None else pb[r0] - pb[r1]
        ci = ci_of(a0[k])
        e["delta"][k] = {"delta": dl, "ci95": ci, "reps_defined": len(a0[k]), **flag(r0, ci, dl)}
    res["variants"]["A0"] = e
    return res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", type=Path, required=True, help="thu muc w12_ablation (B0, P0, P1, T1)")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--bootstrap", type=int, default=N)
    a = ap.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    res = summarize(a.run, a.bootstrap)
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "ablation_summary.json").write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    rows = []
    for c, e in res.get("variants", {}).items():
        for k, x in e["delta"].items():
            rows.append({"variant": c, "metric": k, "delta": x["delta"], "ci_lo": (x["ci95"] or [None, None])[0], "ci_hi": (x["ci95"] or [None, None])[1],
                         "significant": x["significant"], "direction": x["direction"], "tie": x["tie"]})
    if rows:
        with (a.out / "ablation.csv").open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    LOG.info("gate %s", res["gate_B0_vs_run17"])
    return 0 if res["gate_B0_vs_run17"]["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
