#!/usr/bin/env python3
"""W12-02 (#206): ap luat chon W12_PLAN muc B.4 len ket qua val UAVDB (run 29a) va bao test (run 29b). Chi bao cao, khong doi he thong.

  chon (sau run 29a):   python scripts/experiments/w12_uavdb_select.py select --val results/W12/kaggle_run_29a/w12_uavdb_val \
                            --test-images results/W11/kaggle_run_27d/w11_ood/uavdb/images.csv --out results/W12/uavdb
  bao test (sau 29b):   python scripts/experiments/w12_uavdb_select.py report --test results/W12/kaggle_run_29b/w12_uavdb_test \
                            --baseline results/W11/kaggle_run_27d/w11_ood/uavdb --out results/W12/uavdb

Luat B.4 (dat truoc): cau hinh dat rang buoc NFR1 tren val (thong luong >= 15 anh/s va p95 <= 500 ms moi anh); trong do chon AP@0.5
Drone cao nhat; neu chenh voi U0 < 0,01 thi giu U0 (hoa). B.5: ghi nhom camera chung giua val va test, khong doi luat.
Bao test: Delta AP@0.5 Drone (cau hinh chon - run 27d), CI 95% bootstrap ghep cap theo nhom camera (10 000 lan, seed 20261206).
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import w11_ood_metrics as om  # noqa: E402
from w10_test_metrics import compute_ap  # noqa: E402

NFR1 = {"throughput_img_s_min": 15.0, "p95_ms_max": 500.0}
TIE = 0.01
SEED, N = 20261206, 10_000
ORDER = ["U0", "U1", "U2"]


def select(val: Path, test_images: Path | None = None) -> dict:
    cand = {}
    for c in ORDER:
        d = val / c
        if not (d / "ood_metrics.json").is_file():
            raise SystemExit(f"thieu {c} (run 29a phai chay du U0 U1 U2)")
        m = json.loads((d / "ood_metrics.json").read_text(encoding="utf-8"))
        if om.evaluate(d) != m:
            raise SystemExit(f"{c}: ood_metrics.json khac tinh lai")
        t = json.loads((d / "timing_summary.json").read_text(encoding="utf-8"))
        ok = t["throughput_img_s"] >= NFR1["throughput_img_s_min"] and t["p95_ms"] <= NFR1["p95_ms_max"]
        cand[c] = {"AP50_Drone": m["registered"]["AP50_Drone"], "Drone_R_at_0.25": m["registered"]["Drone_R_at_0.25"],
                   "any_class_R_at_0.25_diagnostic": m["registered"]["any_class_R_at_0.25"], **t, "nfr1_pass": ok}
    elig = [c for c in ORDER if cand[c]["nfr1_pass"]]
    best = max(elig, key=lambda c: (cand[c]["AP50_Drone"], -ORDER.index(c))) if elig else None
    if best is None:
        choice, why = None, "khong cau hinh nao dat NFR1"
    elif best != "U0" and "U0" in elig and cand[best]["AP50_Drone"] - cand["U0"]["AP50_Drone"] < TIE:
        choice, why = "U0", f"{best} hon U0 {cand[best]['AP50_Drone'] - cand['U0']['AP50_Drone']:.4f} < {TIE} -> hoa, giu U0"
    else:
        choice, why = best, "AP@0.5 Drone cao nhat trong cac cau hinh dat NFR1"
    vg = sorted({r["group"] for r in csv.DictReader((val / "U0" / "images.csv").open(encoding="utf-8"))})
    res = {"plan": "docs/w12/W12_PLAN.md muc B.4-B.6", "rule": {"nfr1": NFR1, "tie": TIE}, "candidates": cand, "choice": choice, "reason": why,
           "run_test": choice not in (None, "U0"), "val_groups": vg}
    if test_images:
        tg = sorted({r["group"] for r in csv.DictReader(test_images.open(encoding="utf-8"))})
        res["test_groups"] = tg
        res["shared_groups_val_test"] = sorted(set(vg) & set(tg))
        res["note_b5"] = ("val va test cung nhom camera, danh gia test lac quan" if res["shared_groups_val_test"] else "val va test khong chung nhom camera")
    return res


def group_arrays(d: Path) -> dict:
    """Moi nhom: diem va co TP cua du doan Drone (ghep tham lam IoU 0,5 trong tung anh) va so GT - du de tinh AP khi lay mau lai nhom."""
    imgs, gt, pr = om.load(d)
    g = defaultdict(lambda: [[], [], 0])
    for r in imgs:
        i = r["image_id"]
        ps = [p for p in pr[i] if p[0] == om.DRONE]
        m = om.greedy(ps, gt[i])
        x = g[r["group"]]; x[0] += [p[1] for p in ps]; x[1] += [k >= 0 for k in m]; x[2] += len(gt[i])
    return {k: (np.array(v[0], float), np.array(v[1], bool), v[2]) for k, v in g.items()}


def ap_of(parts: list) -> float | None:
    sc = np.concatenate([p[0] for p in parts]) if parts else np.zeros(0)
    tp = np.concatenate([p[1] for p in parts]) if parts else np.zeros(0, bool)
    n = sum(p[2] for p in parts)
    if not n:
        return None
    if not len(sc):
        return 0.0
    o = np.argsort(-sc, kind="stable"); t = tp[o]
    tpc, fpc = np.cumsum(t), np.cumsum(~t)
    return float(compute_ap(tpc / (n + 1e-16), tpc / np.maximum(tpc + fpc, 1)))


def report(test: Path, baseline: Path, n: int = N, seed: int = SEED) -> dict:
    sel_cfg = sorted(p.name for p in test.iterdir() if (p / "ood_metrics.json").is_file())
    if len(sel_cfg) != 1:
        raise SystemExit(f"run 29b phai co dung mot cau hinh, thay {sel_cfg}")
    d = test / sel_cfg[0]
    m = json.loads((d / "ood_metrics.json").read_text(encoding="utf-8"))
    if om.evaluate(d) != m:
        raise SystemExit("ood_metrics.json khac tinh lai")
    mb = om.evaluate(baseline)
    ia = [(r["image_id"], r["group"], r["source"]) for r in csv.DictReader((d / "images.csv").open(encoding="utf-8"))]
    ib = [(r["image_id"], r["group"], r["source"]) for r in csv.DictReader((baseline / "images.csv").open(encoding="utf-8"))]
    if ia != ib:
        raise SystemExit("danh sach anh test khac run 27d (khong ghep cap duoc)")
    ga, gb = group_arrays(d), group_arrays(baseline)
    groups = sorted(ga)
    pa, pb = ap_of([ga[k] for k in groups]), ap_of([gb[k] for k in groups])
    if abs(pa - m["registered"]["AP50_Drone"]) > 1e-6 or abs(pb - mb["registered"]["AP50_Drone"]) > 1e-6:      # evaluate lam tron 6 chu so
        raise SystemExit("AP theo nhom khong khop AP toan bo")
    rng = np.random.default_rng(seed); dl = []
    for _ in range(n):
        s = [groups[i] for i in rng.integers(0, len(groups), len(groups))]
        a_, b_ = ap_of([ga[k] for k in s]), ap_of([gb[k] for k in s])
        if a_ is not None and b_ is not None:
            dl.append(a_ - b_)
    ci = [float(np.percentile(dl, 2.5)), float(np.percentile(dl, 97.5))] if dl else None
    return {"plan": "docs/w12/W12_PLAN.md muc B.4", "config": sel_cfg[0], "registered": m["registered"], "baseline_run27d": mb["registered"],
            "delta_AP50_Drone": pa - pb, "ci95_by_group": ci, "groups": len(groups), "bootstrap": {"n": n, "seed": seed, "unit": "nhom camera"},
            "significant": None if ci is None else bool(ci[0] > 0 or ci[1] < 0),
            "note": f"chi {len(groups)} nhom camera: CI rong, bao kem so nhom"}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("select"); s.add_argument("--val", type=Path, required=True); s.add_argument("--test-images", type=Path); s.add_argument("--out", type=Path, required=True)
    r = sub.add_parser("report"); r.add_argument("--test", type=Path, required=True); r.add_argument("--baseline", type=Path, required=True)
    r.add_argument("--out", type=Path, required=True); r.add_argument("--bootstrap", type=int, default=N)
    a = ap.parse_args(argv)
    a.out.mkdir(parents=True, exist_ok=True)
    if a.cmd == "select":
        res = select(a.val, a.test_images); name = "uavdb_selection.json"
    else:
        res = report(a.test, a.baseline, a.bootstrap); name = "uavdb_test_report.json"
    (a.out / name).write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False)[:800])
    return 0


if __name__ == "__main__":
    sys.exit(main())
