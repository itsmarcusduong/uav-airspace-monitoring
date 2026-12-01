#!/usr/bin/env python3
"""Post-hoc attribution for W10 test errors; reads saved evidence, never source videos.

    python scripts/experiments/w10_test_error_analysis.py
    python scripts/experiments/w10_test_error_analysis.py --out <path.json>

The W9 validation detections/tracks are paired with the identical validation GT
stored in the W8 evidence bundle because the W9 bundle did not retain GT CSVs.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/experiments"))
sys.path.insert(0, str(ROOT / "scripts/alert"))
import w10_test_metrics as wm
import w7_postproc as w7
import yaml
import alert_engine as ae

TEST = ROOT / "results/W10/kaggle_run_24/w10_test"
VAL = ROOT / "results/W09/kaggle_run_18/w9_C0_rep1"
VAL_GT = ROOT / "results/W08/kaggle_run_17/w8_run17/gt"
SIZE_BINS = ("small", "medium", "large")
CONF_BINS = ((0.25, 0.50, "0.25-<0.50"), (0.50, 0.75, "0.50-<0.75"), (0.75, 1.01, "0.75-1.00"))


def load_val() -> dict:
    meta = wm.rcsv(VAL / "meta.csv")
    gt_meta = wm.rcsv(ROOT / "results/W08/kaggle_run_17/w8_run17/meta.csv")
    by_gt = {r["video_id"]: r for r in gt_meta}
    if set(by_gt) != {r["video_id"] for r in meta}:
        raise ValueError("W9 C0 và W8 GT không có cùng danh sách video val")
    vids = []
    for m in sorted(meta, key=lambda x: x["video_id"]):
        v = m["video_id"]
        gmeta = by_gt[v]
        for key in ("class_name", "frames", "fps", "width", "height"):
            if m[key] != gmeta[key]:
                raise ValueError(f"W9/W8 metadata lệch: {v}.{key}")
        vids.append({
            "video_id": v,
            "class_name": m["class_name"],
            "cls": wm.CLASSES.index(m["class_name"]),
            "frames": int(m["frames"]),
            "fps": float(m["fps"]),
            "width": int(m["width"]),
            "height": int(m["height"]),
            "gt": {int(r["frame"]): wm.box(r) for r in wm.rcsv(VAL_GT / f"{v}.csv")},
            "dets": wm.rcsv(VAL / "dets" / f"{v}.csv"),
            "tracks": wm.rcsv(VAL / "tracks" / wm.TRACKER / f"{v}.csv"),
        })
    return {"videos": vids, "meta": meta}


def confidence_bin(score: float) -> str:
    for lo, hi, name in CONF_BINS:
        if lo <= score < hi:
            return name
    return "outside"


def errors_for_video(v: dict) -> list[dict]:
    """Reproduce W7's class-agnostic greedy confusion matching, retaining error context."""
    out = []
    for frame in wm.images(v):
        gt = [(v["cls"], v["gt"][frame])] if frame in v["gt"] else []
        preds = [
            (int(d["cls"]), float(d["conf"]), wm.box(d))
            for d in v["dets"]
            if int(d["frame"]) == frame and float(d["conf"]) >= wm.CONF_OP
        ]
        preds.sort(key=lambda p: -p[1])
        matched: set[int] = set()
        for cls, conf, pred_box in preds:
            overlaps = [(wm.iou(pred_box, gt_box), j) for j, (_, gt_box) in enumerate(gt)]
            nearest_iou, nearest_index = max(overlaps, default=(None, None))
            nearest_was_matched = nearest_index in matched if nearest_index is not None else False
            best_iou, best_index = 0.0, None
            for j, (gt_cls, gt_box) in enumerate(gt):
                if j in matched:
                    continue
                overlap = wm.iou(pred_box, gt_box)
                if overlap >= 0.5 and overlap > best_iou:
                    best_iou, best_index = overlap, j
            if best_index is not None:
                matched.add(best_index)
                source = wm.CLASSES[gt[best_index][0]]
            else:
                source = "nen"
            target = wm.CLASSES[cls]
            if target in ("Drone", "Bird") and source != target:
                out.append({
                    "video_id": v["video_id"],
                    "frame": frame,
                    "source": source,
                    "target": target,
                    "confidence": conf,
                    "confidence_bin": confidence_bin(conf),
                    "predicted_box_size": wm.size_of(pred_box),
                    "gt_iou": best_iou if best_index is not None else None,
                    "max_gt_iou": round(nearest_iou, 4) if nearest_iou is not None else None,
                    "nearest_gt_class": wm.CLASSES[gt[nearest_index][0]] if nearest_index is not None else None,
                    "nearest_gt_already_matched": nearest_was_matched,
                })
    return out


def unmatched_drone_category(error: dict) -> str:
    if error["max_gt_iou"] is None:
        return "no_gt_box_in_frame"
    overlap = error["max_gt_iou"]
    nearest = error["nearest_gt_class"]
    if nearest == "Airplane" and overlap >= 0.5 and error["nearest_gt_already_matched"]:
        return "duplicate_over_matched_airplane"
    rounded = round(overlap, 2)
    if nearest == "Drone" and 0.39 <= rounded <= 0.48:
        return "drone_localization_iou_0.39_to_0.48"
    if nearest == "Drone" and overlap < 0.3:
        return "drone_localization_iou_below_0.3"
    return "other_unmatched_gt"


def aggregate_errors(errors: list[dict]) -> dict:
    count = Counter((e["source"], e["target"]) for e in errors)
    by_video = Counter((e["target"], e["source"], e["video_id"]) for e in errors)
    by_size = Counter((e["target"], e["source"], e["predicted_box_size"]) for e in errors)
    by_conf = Counter((e["target"], e["source"], e["confidence_bin"]) for e in errors)

    def rows(counter, names):
        return [
            {**dict(zip(names, key)), "count": n}
            for key, n in sorted(counter.items(), key=lambda item: (-item[1], item[0]))
        ]

    return {
        "counts": rows(count, ("source", "target")),
        "by_video": rows(by_video, ("target", "source", "video_id")),
        "by_predicted_box_size": rows(by_size, ("target", "source", "size")),
        "by_confidence": rows(by_conf, ("target", "source", "confidence")),
        "unmatched_drone_reasons": rows(
            Counter(
                (unmatched_drone_category(e),)
                for e in errors
                if e["target"] == "Drone" and e["source"] == "nen"
            ),
            ("reason",),
        ),
        "records": errors,
    }


def alert_events(test: dict) -> list[dict]:
    roi_doc = yaml.safe_load((ROOT / "configs/roi_w6.yaml").read_text(encoding="utf-8"))
    poly = next(r["polygon"] for r in roi_doc["rois"] if r["name"] == wm.ROI)
    cfg = yaml.safe_load((ROOT / "configs/alert_e1.yaml").read_text(encoding="utf-8"))
    output = []
    for v in test["videos"]:
        if v["class_name"] == "Drone":
            continue
        c = {**cfg, "point": "center"}
        alerts = {
            "R0": ae.r0_alerts(v["dets"], v["frames"], v["fps"], poly, v["width"], v["height"], c),
            "R1": ae.r1_alerts(v["tracks"], v["frames"], v["fps"], poly, v["width"], v["height"], c)[0],
        }
        for rule, entries in alerts.items():
            for a in entries:
                frame = int(a["start"])
                gt_box = v["gt"].get(frame)
                track_ids = sorted(a.get("tracks", []))
                candidates = [
                    d for d in v["dets"]
                    if int(d["frame"]) == frame and int(d["cls"]) == wm.DRONE
                    and float(d["conf"]) >= wm.CONF_OP
                ]
                if rule == "R1" and track_ids:
                    track_rows = [
                        t for t in v["tracks"] if int(t["frame"]) == frame and int(t["id"]) in track_ids
                    ]
                    if track_rows:
                        t = track_rows[0]
                        tb = wm.box(t)
                        candidates.sort(key=lambda d: -wm.iou(wm.box(d), tb))
                elif candidates:
                    candidates.sort(key=lambda d: -float(d["conf"]))
                detection = candidates[0] if candidates else None
                overlap = wm.iou(wm.box(detection), gt_box) if detection and gt_box else 0.0
                output.append({
                    "video_id": v["video_id"],
                    "rule": rule,
                    "start_frame": frame,
                    "end_frame": int(a["end"]),
                    "start_seconds": round(frame / v["fps"], 3),
                    "end_seconds": round(int(a["end"]) / v["fps"], 3),
                    "track_ids": track_ids,
                    "gt_class": v["class_name"] if gt_box and overlap >= 0.5 else "nen/không khớp GT",
                    "gt_iou": round(overlap, 3) if gt_box else None,
                    "detection_confidence": round(float(detection["conf"]), 4) if detection else None,
                })
    return output


def split_summary(data: dict) -> dict:
    op = wm.op_table(wm.agg_counts(wm.op_counts(data)))
    tracking = wm.track_summary(wm.tracking_rows(data))
    roi_doc = yaml.safe_load((ROOT / "configs/roi_w6.yaml").read_text(encoding="utf-8"))
    poly = next(r["polygon"] for r in roi_doc["rois"] if r["name"] == wm.ROI)
    cfg = yaml.safe_load((ROOT / "configs/alert_e1.yaml").read_text(encoding="utf-8"))
    alerts = wm.alert_summary(wm.alert_rows(data, poly, cfg))
    return {"op": op, "tracking": tracking, "alerts": alerts}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="Ghi JSON tổng hợp; mặc định in ra stdout.")
    args = parser.parse_args()
    test, val = wm.load(TEST), load_val()
    errors = [e for v in test["videos"] for e in errors_for_video(v)]
    per_split = {"test": split_summary(test), "val_w9_c0": split_summary(val)}
    stored_metrics = json.loads((TEST / "metrics/test_metrics.json").read_text(encoding="utf-8"))
    observed_confusion = Counter((e["source"], e["target"]) for e in errors)
    expected_confusion = stored_metrics["detection"]["confusion_w7"]
    for (source, target), count in observed_confusion.items():
        key = f"{source}->{target}"
        if expected_confusion.get(key, 0) != count:
            raise ValueError(f"Phân rã confusion không khớp test_metrics.json: {key}: {count}")
    for target in ("Bird", "Drone"):
        for key, count in expected_confusion.items():
            source = key.split("->", 1)[0]
            if source != target and key.endswith(f"->{target}") and observed_confusion[(source, target)] != count:
                raise ValueError(f"Thiếu confusion category {key} trong phân rã")
    comparison = {}
    for cls in wm.CLASSES:
        comparison[cls] = {}
        for metric in ("P", "R", "F1"):
            v = per_split["val_w9_c0"]["op"][cls]["all"][metric]
            t = per_split["test"]["op"][cls]["all"][metric]
            comparison[cls][metric] = {
                "val": round(v, 6), "test": round(t, 6),
                "delta_test_minus_val": round(t - v, 6),
            }
    w9_reported_precision = json.loads(
        (ROOT / "results/W09/benchmark/benchmark_summary.json").read_text(encoding="utf-8")
    )["accuracy"]["C0"]["drone_precision"]
    comparison["Drone"]["P"]["w9_reported_excluding_40_label_error_images"] = round(
        w9_reported_precision, 6
    )
    comparison["Drone"]["P"]["test_minus_w9_reported"] = round(
        comparison["Drone"]["P"]["test"] - w9_reported_precision, 6
    )
    summary = {
        "scope": "post-hoc; no model, threshold, or alert rule selection",
        "evidence": {
            "test": "results/W10/kaggle_run_24/w10_test",
            "val_detections_tracks": "results/W09/kaggle_run_18/w9_C0_rep1",
            "val_ground_truth": "results/W08/kaggle_run_17/w8_run17/gt",
            "val_reported_metrics": "results/W09/benchmark/benchmark_summary.json",
            "val_label_error_exclusion": "results/W06/val_negative_frames/manual_review_classification.csv (40 images; not excluded from the current val recalculation)",
            "confusion_matching": "scripts/experiments/w7_postproc.py::det_metrics",
            "metric_implementation": "scripts/experiments/w10_test_metrics.py",
            "confidence": wm.CONF_OP,
            "iou": 0.5,
            "stride": wm.STRIDE,
        },
        "video_counts": {k: len(v["videos"]) for k, v in (("test", test), ("val_w9_c0", val))},
        "detection_comparison": comparison,
        "alerts": {
            split: summary["alerts"] for split, summary in per_split.items()
        },
        "op_by_class_and_size": {
            split: {cls: values for cls, values in s["op"].items()}
            for split, s in per_split.items()
        },
        "tracking_test": {
            "aggregate": per_split["test"]["tracking"],
            "per_video": [
                {k: r[k] for k in ("video_id", "class_name", "gt_frames", "matched_frames", "track_recall", "id_switches", "fragments")}
                for r in wm.tracking_rows(test)
            ],
        },
        "tracking_val_w9_c0": per_split["val_w9_c0"]["tracking"],
        "confusion_errors_test": aggregate_errors(errors),
        "false_alerts_test_nondrone": alert_events(test),
    }
    rendered = json.dumps(summary, ensure_ascii=False, indent=2) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
