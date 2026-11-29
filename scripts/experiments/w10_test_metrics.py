#!/usr/bin/env python3
"""W10-03 (#159): bo danh gia test theo docs/w10/test_eval_protocol.md. Chi doc CSV/JSON da luu, khong doc video.

Chay trong Kaggle ngay sau hai luot inference, roi chay lai ngoai Kaggle tren cung thu muc bang chung (giao thuc muc 6.3):

    python scripts/experiments/w10_test_metrics.py --evidence <thu muc w10_test_...> --out <thu muc ket qua>
    python scripts/experiments/w10_test_metrics.py --evidence <...> --out <tmp> --check <ket qua Kaggle>/test_metrics.json

Dau vao trong --evidence (do scripts/kaggle/w10_test_eval.py ghi):
  meta.csv                         video_id, class_name, frames, gt_frames, fps, width, height
  gt/<video>.csv                   frame, x, y, w, h (offset0, ADR-0006)
  dets/<video>.csv                 luot (a) e1pipe C0 conf 0,1: frame, cls, conf, x, y, w, h
  tracks/tracker_bytetrack_e1/<video>.csv
  ap_preds.csv.gz                  luot (b) predict conf 0,001 tren frame stride 10: video_id, frame, cls, conf, x, y, w, h

Quy uoc (giao thuc muc 2-5):
  - Anh danh gia detection: frame stride 10 (0, 10, 20, ...) cua moi video, giong anh val cua e1-yolo-v1 (ADR-0004 muc 4).
  - AP: luot (b). Moi anh, moi lop, moi nguong IoU: ghep theo conf giam dan, moi du doan ghep GT cung lop chua ghep co IoU
    lon nhat >= nguong. Duong cong va AP 101 diem theo ultralytics 8.4.183 utils/metrics.py::compute_ap (sao nguyen ven).
    mAP = trung binh tren cac lop co GT. Lat cat co hop: du doan ghep vao GT ngoai lat cat bi bo qua; du doan khong ghep
    van la FP; mau so la GT trong lat cat.
  - P/R/F1 tai conf 0,25: luot (a) loc conf >= 0,25, ghep IoU >= 0,5 cung lop (cung ham w7_postproc.det_metrics, kiem bang
    nhau tung so dem). Ma tran nham: w7_postproc.det_metrics.
  - Tracking: GT dan xuat ADR-0008, w5_track_metrics.video_metrics (IoU 0,5, khong xet lop).
  - Canh bao: center_hex, diem center, R0 va R1 (alert_engine), tolerance 1 giay (configs/alert_e1.yaml).
  - Bootstrap: phan tang theo lop video (thu tu ten lop), video theo video_id; moi lan lay co hoan lai trong tung tang,
    giu so video moi tang; 10 000 lan, numpy default_rng(20261129). Ty le = tong tu so / tong mau so. CI phan vi 2,5/97,5.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import json
import logging
import math
import statistics
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
for sub in ("scripts/experiments", "scripts/alert", "scripts/tracking", "scripts/kaggle"):
    sys.path.insert(0, str(ROOT / sub))

LOG = logging.getLogger("w10_test_metrics")
CLASSES = ["Airplane", "Bird", "Drone", "Helicopter"]
DRONE = 2
IOUS = np.round(np.linspace(0.5, 0.95, 10), 2)
SIZES = {"small": (0.0, 32.0 ** 2), "medium": (32.0 ** 2, 96.0 ** 2), "large": (96.0 ** 2, math.inf)}
STRIDE = 10
CONF_OP = 0.25
BOOT_N, BOOT_SEED = 10_000, 20261129
TRACKER = "tracker_bytetrack_e1"
ROI = "center_hex"
EPS = 1e-16
ADR0005 = {"drone_ap50": 0.80, "drone_precision": 0.85, "drone_recall": 0.85, "fa_reduction": 0.30, "recall_drop": 0.05}


# ----------------------------------------------------------------------------- doc bang chung
def rcsv(p: Path) -> list[dict]:
    op = gzip.open if p.suffix == ".gz" else open
    with op(p, "rt", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def box(r: dict) -> tuple:
    return tuple(float(r[k]) for k in "xywh")


def load(ev: Path) -> dict:
    meta = sorted(rcsv(ev / "meta.csv"), key=lambda m: m["video_id"])
    vids = []
    for m in meta:
        v = m["video_id"]
        vids.append({"video_id": v, "class_name": m["class_name"], "cls": CLASSES.index(m["class_name"]),
                     "frames": int(m["frames"]), "fps": float(m["fps"]), "width": int(m["width"]), "height": int(m["height"]),
                     "gt": {int(r["frame"]): box(r) for r in rcsv(ev / "gt" / f"{v}.csv")},
                     "dets": rcsv(ev / "dets" / f"{v}.csv"), "tracks": rcsv(ev / "tracks" / TRACKER / f"{v}.csv")})
    ap = defaultdict(list)
    for r in rcsv(ev / "ap_preds.csv.gz"):
        ap[(r["video_id"], int(r["frame"]))].append((int(r["cls"]), float(r["conf"]), box(r)))
    names = {v["video_id"] for v in vids}
    extra = {k[0] for k in ap} - names
    if extra:
        raise ValueError(f"ap_preds co video ngoai meta: {sorted(extra)[:3]}")
    bad = [k for k in ap if k[1] % STRIDE or k[1] >= next(v["frames"] for v in vids if v["video_id"] == k[0])]
    if bad:
        raise ValueError(f"ap_preds co frame khong thuoc stride {STRIDE}: {bad[:3]}")
    return {"videos": vids, "ap": ap, "meta": meta}


def images(v: dict) -> list[int]:
    return list(range(0, v["frames"], STRIDE))


# ----------------------------------------------------------------------------- ghep va AP
def iou(a, b) -> float:
    ix = max(0.0, min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1]))
    i = ix * iy
    u = a[2] * a[3] + b[2] * b[3] - i
    return i / u if u > 0 else 0.0


def size_of(b) -> str:
    a = b[2] * b[3]
    return next(k for k, (lo, hi) in SIZES.items() if lo <= a < hi)


def match_image(preds: list[tuple], gts: list[tuple], thr: float) -> list[int]:
    """preds (lop, conf, hop) theo thu tu goc; gts (lop, hop). Tra ve chi so GT da ghep cho tung du doan (-1 = khong ghep)."""
    out = [-1] * len(preds)
    used: set[int] = set()
    for i in sorted(range(len(preds)), key=lambda i: -preds[i][1]):        # on dinh: hoa conf giu thu tu goc
        pc, _, pb = preds[i]
        best, bj = -1.0, -1
        for j, (gc, gb) in enumerate(gts):
            if j in used or gc != pc:
                continue
            u = iou(pb, gb)
            if u >= thr and u > best:
                best, bj = u, j
        if bj >= 0:
            used.add(bj); out[i] = bj
    return out


def compute_ap(recall: np.ndarray, precision: np.ndarray) -> float:
    """Sao tu ultralytics 8.4.183 utils/metrics.py::compute_ap (method 'interp', 101 diem)."""
    mrec = np.concatenate(([0.0], recall, [recall[-1] if len(recall) else 1.0], [1.0]))
    mpre = np.concatenate(([1.0], precision, [0.0], [0.0]))
    mpre = np.flip(np.maximum.accumulate(np.flip(mpre)))
    x = np.linspace(0, 1, 101)
    trap = getattr(np, "trapezoid", None) or np.trapz
    return float(trap(np.interp(x, mrec, mpre), x))


class APTable:
    """Moi du doan cua luot (b): video, lop, conf, GT da ghep o tung IoU (va lat cat co hop cua GT do). Moi GT: video, lop, co."""

    def __init__(self, data: dict):
        vids = data["videos"]
        self.vindex = {v["video_id"]: k for k, v in enumerate(vids)}
        pv, pc, ps, pm, pz, order = [], [], [], [], [], []
        gv, gc, gz = [], [], []
        for k, v in enumerate(vids):
            for f in images(v):
                g = [(v["cls"], v["gt"][f])] if f in v["gt"] else []
                for _, b in g:
                    gv.append(k); gc.append(v["cls"]); gz.append(list(SIZES).index(size_of(b)))
                preds = data["ap"].get((v["video_id"], f), [])
                if not preds:
                    continue
                mt = [match_image(preds, g, t) for t in IOUS]
                for i, (c, s, _) in enumerate(preds):
                    pv.append(k); pc.append(c); ps.append(s); order.append(len(order))
                    pm.append([mt[t][i] >= 0 for t in range(len(IOUS))])
                    pz.append([list(SIZES).index(size_of(g[mt[t][i]][1])) if mt[t][i] >= 0 else -1 for t in range(len(IOUS))])
        self.n_videos = len(vids)
        o = np.lexsort((np.array(order), -np.array(ps, dtype=float))) if ps else np.zeros(0, int)   # conf giam dan, on dinh
        self.pv = np.array(pv, int)[o]; self.pc = np.array(pc, int)[o]; self.ps = np.array(ps, float)[o]
        self.pm = np.array(pm, bool).reshape(-1, len(IOUS))[o]; self.pz = np.array(pz, int).reshape(-1, len(IOUS))[o]
        self.gv, self.gc, self.gz = np.array(gv, int), np.array(gc, int), np.array(gz, int)

    def ap(self, w: np.ndarray | None = None, cls_list=range(4), size: int | None = None, video: int | None = None) -> dict:
        """AP[lop] = mang 10 IoU; None neu lop khong co GT. w: trong so video (bootstrap), mac dinh 1."""
        w = np.ones(self.n_videos) if w is None else np.asarray(w, float)
        if video is not None:
            w = np.zeros(self.n_videos); w[video] = 1.0
        out = {}
        for c in cls_list:
            gm = (self.gc == c) & (True if size is None else self.gz == size)
            n_l = float(w[self.gv[gm]].sum())
            if n_l <= 0:
                out[c] = None
                continue
            sel = (self.pc == c) & (w[self.pv] > 0)
            if not sel.any():
                out[c] = np.zeros(len(IOUS))
                continue
            ww = w[self.pv[sel]][:, None]
            m = self.pm[sel]
            tp = m if size is None else m & (self.pz[sel] == size)
            fp = ~m
            keep_all = (tp | fp)                                    # bo du doan ghep vao GT ngoai lat cat
            aps = np.zeros(len(IOUS))
            if size is None:                                        # khong co du doan bi bo qua: cong don ca 10 IoU mot lan
                tpc = np.cumsum(tp * ww, axis=0); fpc = np.cumsum(fp * ww, axis=0)
                rec, prec = tpc / (n_l + EPS), tpc / (tpc + fpc)
                out[c] = np.array([compute_ap(rec[:, t], prec[:, t]) for t in range(len(IOUS))])
                continue
            for t in range(len(IOUS)):
                k = keep_all[:, t]
                tpc = np.cumsum(tp[k, t] * ww[k, 0]); fpc = np.cumsum(fp[k, t] * ww[k, 0])
                if not len(tpc):
                    continue
                aps[t] = compute_ap(tpc / (n_l + EPS), tpc / (tpc + fpc))
            out[c] = aps
        return out


def summarize_ap(aps: dict) -> dict:
    have = {c: a for c, a in aps.items() if a is not None}
    if not have:
        return {"mAP50": None, "mAP50_95": None, "per_class": {CLASSES[c]: None for c in aps}}
    return {"mAP50": float(np.mean([a[0] for a in have.values()])), "mAP50_95": float(np.mean([a.mean() for a in have.values()])),
            "per_class": {CLASSES[c]: (None if a is None else {"AP50": float(a[0]), "AP50_95": float(a.mean())}) for c, a in aps.items()}}


# ----------------------------------------------------------------------------- P/R/F1 tai nguong van hanh (luot a)
def op_counts(data: dict) -> list[dict]:
    """Moi video: so dem tp/fp/gt theo lop va theo lat cat co hop (o IoU 0,5, conf >= 0,25)."""
    rows = []
    for v in data["videos"]:
        byf = defaultdict(list)
        for d in v["dets"]:
            if float(d["conf"]) >= CONF_OP:
                byf[int(d["frame"])].append((int(d["cls"]), float(d["conf"]), box(d)))
        cnt = defaultdict(int)
        for f in images(v):
            g = [(v["cls"], v["gt"][f])] if f in v["gt"] else []
            for _, b in g:
                cnt[("gt", v["cls"], "all")] += 1; cnt[("gt", v["cls"], size_of(b))] += 1
            p = byf.get(f, [])
            mt = match_image(p, g, 0.5)
            for (c, _, _), j in zip(p, mt):
                if j >= 0:
                    cnt[("tp", c, "all")] += 1; cnt[("tp", c, size_of(g[j][1]))] += 1
                else:
                    cnt[("fp", c, "all")] += 1
                    for s in SIZES:
                        cnt[("fp", c, s)] += 1
        rows.append({"video_id": v["video_id"], "class_name": v["class_name"], "counts": dict(cnt)})
    return rows


def prf(tp: float, fp: float, n: float) -> dict:
    p = tp / (tp + fp) if tp + fp else None
    r = tp / n if n else None
    f1 = (2 * p * r / (p + r) if p + r else 0.0) if p is not None and r is not None else None
    return {"tp": tp, "fp": fp, "gt": n, "P": p, "R": r, "F1": f1}


def agg_counts(rows: list[dict], w=None) -> dict:
    tot = defaultdict(int if w is None else float)
    w = [1] * len(rows) if w is None else w
    for k, r in enumerate(rows):
        if w[k]:
            for key, n in r["counts"].items():
                tot[key] += w[k] * n
    return tot


def op_table(tot: dict) -> dict:
    out = {}
    for c, name in enumerate(CLASSES):
        out[name] = {s: prf(tot[("tp", c, s)], tot[("fp", c, s)], tot[("gt", c, s)]) for s in ("all", *SIZES)}
    return out


# ----------------------------------------------------------------------------- tracking, canh bao
def tracking_rows(data: dict) -> list[dict]:
    import w5_track_metrics as tm
    out = []
    for v in data["videos"]:
        g = [None] * v["frames"]
        for f, b in v["gt"].items():
            g[f] = b
        trk = [{k: (float(x) if k in "xywh" or k == "conf" else int(x)) for k, x in r.items()} for r in v["tracks"]]
        out.append({"video_id": v["video_id"], "class_name": v["class_name"], **tm.video_metrics(g, trk, v["cls"], iou_thr=0.5)})
    return out


def alert_rows(data: dict, poly, acfg: dict) -> list[dict]:
    import alert_engine as ae
    out = []
    for v in data["videos"]:
        n, fps = v["frames"], v["fps"]
        gt_rows = [{"frame": f, "x": b[0], "y": b[1], "w": b[2], "h": b[3]} for f, b in sorted(v["gt"].items())]
        ev = ae.gt_events(gt_rows, n, fps, poly, v["width"], v["height"], acfg) if v["cls"] == DRONE else []
        c = {**acfg, "point": "center"}
        r1, _ = ae.r1_alerts(v["tracks"], n, fps, poly, v["width"], v["height"], c)
        rules = {"R0": ae.r0_alerts(v["dets"], n, fps, poly, v["width"], v["height"], c), "R1": r1}
        row = {"video_id": v["video_id"], "class_name": v["class_name"], "hours": n / fps / 3600, "events": len(ev)}
        for rule, al in rules.items():
            m = ae.match_events(al, ev, ae.frames(acfg["match_tolerance_s"], fps))
            row.update({f"{rule}_detected": m["detected"], f"{rule}_alerts": m["alerts"], f"{rule}_matched_alerts": m["matched_alerts"],
                        f"{rule}_false_alerts": m["false_alerts"], f"{rule}_latency_s": [x / fps for x in m["latency_frames"]]})
        out.append(row)
    return out


def alert_summary(rows: list[dict], w=None) -> dict:
    w = [1] * len(rows) if w is None else w
    s = defaultdict(int)
    for k, r in enumerate(rows):
        if not w[k]:
            continue
        s["events"] += w[k] * r["events"]
        nd = r["class_name"] != CLASSES[DRONE]
        if nd:
            s["hours_nondrone"] += w[k] * r["hours"]
        for rule in ("R0", "R1"):
            for f in ("detected", "alerts", "matched_alerts", "false_alerts"):
                s[f"{rule}_{f}"] += w[k] * r[f"{rule}_{f}"]
            s[f"{rule}_false_nondrone" if nd else f"{rule}_false_drone_videos"] += w[k] * r[f"{rule}_false_alerts"]
    out = {"events": s["events"], "hours_nondrone": s["hours_nondrone"]}
    for rule in ("R0", "R1"):
        out[rule] = {"detected": s[f"{rule}_detected"], "event_recall": s[f"{rule}_detected"] / s["events"] if s["events"] else None,
                     "alerts": s[f"{rule}_alerts"], "matched_alerts": s[f"{rule}_matched_alerts"],
                     "false_alerts_drone_videos": s[f"{rule}_false_drone_videos"], "false_alerts_nondrone": s[f"{rule}_false_nondrone"],
                     "false_alerts_per_hour_nondrone": s[f"{rule}_false_nondrone"] / s["hours_nondrone"] if s["hours_nondrone"] else None}
    f0, f1 = out["R0"]["false_alerts_nondrone"], out["R1"]["false_alerts_nondrone"]
    out["fa_reduction_R1_vs_R0"] = (f0 - f1) / f0 if f0 else None
    return out


def track_summary(rows: list[dict], w=None) -> dict:
    w = [1] * len(rows) if w is None else w
    gt = sum(w[k] * r["gt_frames"] for k, r in enumerate(rows)); mt = sum(w[k] * r["matched_frames"] for k, r in enumerate(rows))
    sw = sum(w[k] * r["id_switches"] for k, r in enumerate(rows)); fr = sum(w[k] * r["fragments"] for k, r in enumerate(rows))
    return {"gt_frames": gt, "matched_frames": mt, "track_recall_pooled": mt / gt if gt else None,
            "id_switches": sw, "idsw_per_1000_gt_frames": 1000 * sw / gt if gt else None, "fragments": fr}


# ----------------------------------------------------------------------------- bootstrap
def boot_weights(classes: list[str], n: int = BOOT_N, seed: int = BOOT_SEED):
    """Sinh trong so video (so lan duoc chon) cho moi lan bootstrap, phan tang theo lop."""
    rng = np.random.default_rng(seed)
    strata = [np.array([i for i, c in enumerate(classes) if c == name]) for name in sorted(set(classes))]
    for _ in range(n):
        w = np.zeros(len(classes))
        for idx in strata:
            np.add.at(w, idx[rng.integers(0, len(idx), len(idx))], 1.0)
        yield w


def point_metrics(apt: APTable, opr: list[dict], trk: list[dict], alr: list[dict], w=None) -> dict:
    a = summarize_ap(apt.ap(w))
    d = op_table(agg_counts(opr, w))["Drone"]["all"]
    t = track_summary(trk, w); s = alert_summary(alr, w)
    out = {"mAP50": a["mAP50"], "mAP50_95": a["mAP50_95"],
           **{f"AP50_{c}": (a["per_class"][c] or {}).get("AP50") for c in CLASSES},
           "Drone_P": d["P"], "Drone_R": d["R"], "Drone_F1": d["F1"],
           "track_recall_pooled": t["track_recall_pooled"], "idsw_per_1000_gt_frames": t["idsw_per_1000_gt_frames"],
           "R0_event_recall": s["R0"]["event_recall"], "R1_event_recall": s["R1"]["event_recall"],
           "R0_fa_per_hour_nondrone": s["R0"]["false_alerts_per_hour_nondrone"], "R1_fa_per_hour_nondrone": s["R1"]["false_alerts_per_hour_nondrone"],
           "fa_reduction_R1_vs_R0": s["fa_reduction_R1_vs_R0"]}
    return out


def bootstrap(apt, opr, trk, alr, classes, n=BOOT_N, seed=BOOT_SEED) -> dict:
    vals = defaultdict(list); undefined = defaultdict(int)
    for w in boot_weights(classes, n, seed):
        for k, x in point_metrics(apt, opr, trk, alr, w).items():
            if x is None:
                undefined[k] += 1
            else:
                vals[k].append(x)
    keys = list(point_metrics(apt, opr, trk, alr).keys())
    out = {}
    for k in keys:
        v = np.array(vals.get(k, []))
        out[k] = {"ci95": [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))] if len(v) else None,
                  "reps_defined": int(len(v)), "reps_undefined": int(undefined.get(k, 0))}
    return {"n": n, "seed": seed, "strata": {c: classes.count(c) for c in sorted(set(classes))}, "metrics": out}


# ----------------------------------------------------------------------------- tong hop
def evaluate(ev: Path, n_boot: int = BOOT_N) -> tuple[dict, dict]:
    import w7_postproc as w7
    import yaml
    rois = yaml.safe_load((ROOT / "configs/roi_w6.yaml").read_text(encoding="utf-8"))
    poly = next(r["polygon"] for r in rois["rois"] if r["name"] == ROI)
    acfg = yaml.safe_load((ROOT / "configs/alert_e1.yaml").read_text(encoding="utf-8"))
    data = load(ev)
    vids = data["videos"]
    apt = APTable(data)
    opr = op_counts(data); trk = tracking_rows(data); alr = alert_rows(data, poly, acfg)

    # kiem cheo voi ham cu (giao thuc muc 2): P/R/F1 va ma tran nham cua w7_postproc.det_metrics
    gt_img = w7.image_gt(data["meta"], ev, stride=STRIDE)
    preds = defaultdict(list)
    for v in vids:
        for d in v["dets"]:
            preds[f"{v['video_id']}_f{int(d['frame']):05d}"].append((int(d["cls"]), float(d["conf"]), box(d)))
    w7m = w7.det_metrics(gt_img, preds, CONF_OP, set())
    op = op_table(agg_counts(opr))
    for name in CLASSES:
        mine = op[name]["all"]; ref = w7m["per_class"][name]
        if (mine["tp"], mine["fp"], mine["gt"]) != (ref["tp"], ref["fp"], ref["gt"]):
            raise AssertionError(f"{name}: so dem P/R/F1 khac w7_postproc.det_metrics {mine} vs {ref}")

    ap_all = summarize_ap(apt.ap())
    ap_size = {s: summarize_ap(apt.ap(size=i)) for i, s in enumerate(SIZES)}
    pv = []
    for k, v in enumerate(vids):
        a = apt.ap(cls_list=[v["cls"]], video=k)[v["cls"]]
        c = defaultdict(int, opr[k]["counts"])
        oth = sum(n for (kind, cl, s), n in c.items() if kind == "fp" and cl != v["cls"] and s == "all")
        t = trk[k]; al = alr[k]
        pv.append({"video_id": v["video_id"], "class_name": v["class_name"], "frames": v["frames"], "images": len(images(v)),
                   "gt_boxes_images": c[("gt", v["cls"], "all")],
                   "AP50": None if a is None else round(float(a[0]), 6), "AP50_95": None if a is None else round(float(a.mean()), 6),
                   **{f"{k2}": x for k2, x in prf(c[("tp", v["cls"], "all")], c[("fp", v["cls"], "all")], c[("gt", v["cls"], "all")]).items()},
                   "fp_other_classes": oth, "gt_frames": t["gt_frames"], "matched_frames": t["matched_frames"], "track_recall": t["track_recall"],
                   "id_switches": t["id_switches"], "fragments": t["fragments"], "n_ids_on_target": t["n_ids_on_target"],
                   "events": al["events"], **{f"{r}_{f}": al[f"{r}_{f}"] for r in ("R0", "R1") for f in ("detected", "alerts", "false_alerts")}})
    lat = {r: [x for a in alr for x in a[f"{r}_latency_s"]] for r in ("R0", "R1")}
    alerts = alert_summary(alr)
    for r in ("R0", "R1"):
        alerts[r]["latency_median_s"] = statistics.median(lat[r]) if lat[r] else None
        alerts[r]["latency_events"] = len(lat[r])
    d_ap = (ap_all["per_class"]["Drone"] or {}).get("AP50"); d_op = op["Drone"]["all"]
    a0, a1 = alerts["R0"], alerts["R1"]
    targets = {
        "drone_ap50_ge_0.80": None if d_ap is None else bool(d_ap >= ADR0005["drone_ap50"]),
        "drone_precision_ge_0.85": None if d_op["P"] is None else bool(d_op["P"] >= ADR0005["drone_precision"]),
        "drone_recall_ge_0.85": None if d_op["R"] is None else bool(d_op["R"] >= ADR0005["drone_recall"]),
        "fa_reduction_R1_vs_R0_ge_0.30": "UNDETERMINED" if alerts["fa_reduction_R1_vs_R0"] is None
        else bool(alerts["fa_reduction_R1_vs_R0"] >= ADR0005["fa_reduction"]),
        "R1_event_recall_drop_le_0.05": None if a0["event_recall"] is None or a1["event_recall"] is None
        else bool(a0["event_recall"] - a1["event_recall"] <= ADR0005["recall_drop"] + 1e-12)}
    classes = [v["class_name"] for v in vids]
    res = {
        "protocol": "docs/w10/test_eval_protocol.md", "split": "test", "modality": "V", "videos": len(vids),
        "videos_by_class": {c: classes.count(c) for c in CLASSES}, "frames": sum(v["frames"] for v in vids),
        "images_stride10": sum(len(images(v)) for v in vids), "gt_boxes_images": int(len(apt.gv)),
        "ap_predictions": int(len(apt.ps)), "op_detections_conf_ge_0.25": sum(1 for v in vids for d in v["dets"] if float(d["conf"]) >= CONF_OP),
        "detection": {"ap": ap_all, "ap_by_size": ap_size, "op_conf": CONF_OP, "op": op,
                      "gt_by_size": {s: int((apt.gz == i).sum()) for i, s in enumerate(SIZES)},
                      "confusion_w7": w7m["confusion"]},
        "tracking": {"all": track_summary(trk), **{c: track_summary([r for r in trk if r["class_name"] == c]) for c in CLASSES}},
        "alerts": {"roi": ROI, "point": "center", **alerts, "hours_all": sum(a["hours"] for a in alr),
                   "neg_eval_source": "svanstrom_test"},
        "adr0005": targets,
        "point": point_metrics(apt, opr, trk, alr),
        "bootstrap": bootstrap(apt, opr, trk, alr, classes, n=n_boot) if n_boot else None,
    }
    return res, {"per_video": pv}


def flatten(x, pre=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from flatten(v, f"{pre}.{k}" if pre else str(k))
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from flatten(v, f"{pre}[{i}]")
    else:
        yield pre, x


def compare(a: dict, b: dict, tol: float = 1e-6) -> list[str]:
    fa, fb = dict(flatten(a)), dict(flatten(b))
    diff = [f"thieu/thua: {k}" for k in sorted(set(fa) ^ set(fb))]
    for k in sorted(set(fa) & set(fb)):
        x, y = fa[k], fb[k]
        if isinstance(x, bool) or isinstance(y, bool) or not isinstance(x, (int, float)) or not isinstance(y, (int, float)):
            if x != y:
                diff.append(f"{k}: {x!r} != {y!r}")
        elif isinstance(x, int) and isinstance(y, int):
            if x != y:
                diff.append(f"{k}: {x} != {y}")
        elif abs(x - y) > tol:
            diff.append(f"{k}: {x} != {y}")
    return diff


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--evidence", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--bootstrap", type=int, default=BOOT_N, help="so lan bootstrap (giao thuc: 10000; 0 chi de thu)")
    ap.add_argument("--check", type=Path, default=None, help="test_metrics.json tinh trong Kaggle: so tung gia tri (<= 1e-6)")
    a = ap.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    res, extra = evaluate(a.evidence, a.bootstrap)
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "test_metrics.json").write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    pv = extra["per_video"]
    with (a.out / "test_per_video.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(pv[0])); w.writeheader(); w.writerows(pv)
    with (a.out / "test_confusion.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(["gt", "pred", "count"])
        for k, n in res["detection"]["confusion_w7"].items():
            w.writerow([*k.split("->"), n])
    p = res["point"]
    LOG.info("test: %d video, mAP50 %.4f, mAP50-95 %.4f, Drone AP50 %s P %s R %s, R1 recall %s",
             res["videos"], p["mAP50"] or 0, p["mAP50_95"] or 0, p["AP50_Drone"], p["Drone_P"], p["Drone_R"], p["R1_event_recall"])
    if a.check:
        diff = compare(json.loads(a.check.read_text(encoding="utf-8")), res)
        (a.out / "reproduce_check.json").write_text(json.dumps({"against": str(a.check), "tolerance": 1e-6, "differences": diff,
                                                                 "pass": not diff}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        if diff:
            LOG.error("KHONG tai tao duoc: %d khac biet, vd. %s", len(diff), diff[:3])
            return 1
        LOG.info("tai tao: khop tung gia tri")
    return 0


if __name__ == "__main__":
    sys.exit(main())
