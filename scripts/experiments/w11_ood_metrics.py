#!/usr/bin/env python3
"""W11 muc D (#187): chi so OOD tu du doan da luu cua run 27 (UAVDB, Anti-UAV300 RGB). Chi bao cao, khong chon gi.

Dau vao (mot thu muc moi nguon, do scripts/kaggle/w11_ood.py ghi; khong co anh):
- images.csv: image_id, group (video/chuoi), frame, width, height, exist (1 = co muc tieu theo nhan goc, 0 = khong)
- gt.csv.gz: image_id, x, y, w, h (pixel anh goc; mot lop muc tieu UAV)
- preds.csv.gz: image_id, cls, conf, x, y, w, h (pixel anh goc; conf >= 0,001, imgsz 640)

Chi so dang ky truoc (docs/w11/W11_PLAN.md muc D):
- AP@0.5 cua du doan lop Drone so voi hop UAV (noi suy 101 diem, nhu w10_test_metrics.compute_ap);
- recall Drone tai conf 0,25 (IoU >= 0,5);
- recall khong xet lop tai conf 0,25 (hop bat ky lop, IoU >= 0,5);
- Anti-UAV300: ty le frame exist = 0 co du doan Drone >= 0,25.
Tham do (ghi ro, khong phai luat): precision Drone tai 0,25 (anh co the co vat the bay khong duoc gan nhan), lop cua du doan ghep
GT tai 0,25, recall theo co hop sau khi quy ve canh dai 640 (nguong co nhu test), recall theo video/chuoi.

    python scripts/experiments/w11_ood_metrics.py --dir results/W11/kaggle_run_27/w11_ood/uavdb --out <thu_muc>
"""
from __future__ import annotations

import argparse
import csv
import gzip
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from w10_test_metrics import CLASSES, SIZES, compute_ap, iou  # noqa: E402

DRONE = CLASSES.index("Drone")
OP = 0.25


def _rows(p: Path) -> list[dict]:
    op = gzip.open if p.suffix == ".gz" else open
    with op(p, "rt", encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def load(d: Path) -> tuple[list[dict], dict, dict]:
    imgs = _rows(d / "images.csv")
    gt, pr = defaultdict(list), defaultdict(list)
    for r in _rows(d / "gt.csv.gz"):
        gt[r["image_id"]].append(tuple(float(r[k]) for k in "xywh"))
    for r in _rows(d / "preds.csv.gz"):
        pr[r["image_id"]].append((int(r["cls"]), float(r["conf"]), tuple(float(r[k]) for k in "xywh")))
    ids = {r["image_id"] for r in imgs}
    extra = (set(gt) | set(pr)) - ids
    if extra:
        raise SystemExit(f"{len(extra)} image_id trong gt/preds khong co trong images.csv, vd. {sorted(extra)[:3]}")
    return imgs, gt, pr


def greedy(preds: list[tuple], gts: list[tuple], thr: float = 0.5) -> list[int]:
    """preds (cls, conf, box) da loc; ghep tham lam theo conf giam dan (on dinh), mot GT mot du doan. Tra ve GT cua tung du doan."""
    out, used = [-1] * len(preds), set()
    for i in sorted(range(len(preds)), key=lambda i: -preds[i][1]):
        best, bj = -1.0, -1
        for j, g in enumerate(gts):
            if j in used:
                continue
            u = iou(preds[i][2], g)
            if u >= thr and u > best:
                best, bj = u, j
        if bj >= 0:
            used.add(bj); out[i] = bj
    return out


def size_key(b: tuple, w: float, h: float) -> str:
    s = 640.0 / max(w, h)                       # quy ve anh dau vao detector (letterbox canh dai 640)
    a = b[2] * b[3] * s * s
    return next(k for k, (lo, hi) in SIZES.items() if lo <= a < hi)


def evaluate(d: Path) -> dict:
    imgs, gt, pr = load(d)
    n_gt = sum(len(gt[r["image_id"]]) for r in imgs)
    # AP@0.5 lop Drone
    sc, tp = [], []
    for r in imgs:
        i = r["image_id"]
        ps = [p for p in pr[i] if p[0] == DRONE]
        m = greedy(ps, gt[i])
        sc += [p[1] for p in ps]; tp += [k >= 0 for k in m]
    o = np.argsort(-np.array(sc), kind="stable") if sc else np.zeros(0, int)
    tpa = np.array(tp, bool)[o] if tp else np.zeros(0, bool)
    tpc, fpc = np.cumsum(tpa), np.cumsum(~tpa)
    ap50 = compute_ap(tpc / (n_gt + 1e-16), tpc / np.maximum(tpc + fpc, 1)) if n_gt and len(tpa) else (0.0 if n_gt else None)
    # tai conf 0,25
    det_d = det_any = fp_d = n_d = 0
    match_cls = defaultdict(int)
    by_size = defaultdict(lambda: [0, 0]); by_group = defaultdict(lambda: [0, 0])
    neg_imgs = neg_with_drone = 0
    for r in imgs:
        i = r["image_id"]; w, h = float(r["width"]), float(r["height"])
        g = gt[i]
        pd = [p for p in pr[i] if p[0] == DRONE and p[1] >= OP]
        pa = [p for p in pr[i] if p[1] >= OP]
        md, ma = greedy(pd, g), greedy(pa, g)
        hit_d, hit_a = {k for k in md if k >= 0}, {k for k in ma if k >= 0}
        det_d += len(hit_d); det_any += len(hit_a); n_d += len(pd); fp_d += sum(k < 0 for k in md)
        for p, k in zip(pa, ma):
            if k >= 0:
                match_cls[CLASSES[p[0]]] += 1
        for j, b in enumerate(g):
            s = by_size[size_key(b, w, h)]; s[0] += 1; s[1] += j in hit_d
            v = by_group[r["group"]]; v[0] += 1; v[1] += j in hit_d
        if str(r.get("exist", "")) == "0":
            neg_imgs += 1; neg_with_drone += bool(pd)
    rec = lambda a, b: round(a / b, 6) if b else None  # noqa: E731
    out = {"images": len(imgs), "gt_boxes": n_gt, "groups": len({r["group"] for r in imgs}),
           "registered": {"AP50_Drone": None if ap50 is None else round(ap50, 6), "Drone_R_at_0.25": rec(det_d, n_gt),
                          "any_class_R_at_0.25": rec(det_any, n_gt),
                          "exist0_frames": neg_imgs, "exist0_frames_with_drone_ge_0.25": neg_with_drone,
                          "exist0_frac_with_drone": rec(neg_with_drone, neg_imgs)},
           "exploratory": {"Drone_P_at_0.25": rec(n_d - fp_d, n_d), "drone_preds_at_0.25": n_d,
                           "matched_class_at_0.25": dict(sorted(match_cls.items())),
                           "Drone_R_by_size_640": {k: {"gt": v[0], "recall": rec(v[1], v[0])} for k, v in sorted(by_size.items())},
                           "Drone_R_by_group": {k: {"gt": v[0], "recall": rec(v[1], v[0])} for k, v in sorted(by_group.items())}}}
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    res = evaluate(a.dir)
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "ood_metrics.json").write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(res["registered"], ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
