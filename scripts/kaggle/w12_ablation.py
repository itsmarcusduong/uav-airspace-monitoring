#!/usr/bin/env python3
"""E1 W12 Kaggle run 28 (#205): ablation mot yeu to tren val Svanstrom (docs/w12/W12_PLAN.md muc A). Chi bao cao, khong doi he thong.

Cung giao thuc va cung ma danh gia voi run 24/25 (w10_test_metrics.py), tren 38 video val (danh sach run 17). Moi bien the mot thu
muc <out>/w12_ablation/<ma>/ cung cau truc evidence voi run 24 (meta.csv, gt/, dets/, tracks/, ap_preds.csv.gz, events.sqlite):
- B0: he thong cuoi da khoa (C0: conf 0,1, NMS cung lop IoU 0,5, imgsz 640; ByteTrack-e1; center_hex; R1);
- P0: NMS cung lop IoU 0,7 (V0 cua ADR-0012) - ca luot (a) va luot AP (b);
- P1: NMS khong xet lop IoU 0,5 (V1 cua ADR-0012) - ca hai luot; bat trong tep nay, khong sua scripts/pipeline (da khoa);
- T1: BoT-SORT-e1 (configs/tracker_botsort_e1.yaml), detector nhu B0; GMC nhan frame hien tai nhu model.track cua Ultralytics.
  Track van ghi vao tracks/tracker_bytetrack_e1/ vi Sink (da khoa) dat ten co dinh; tracker thuc ghi o inputs.json.
  Luot AP cua T1 giong het B0 (cung detector) nen chep ap_preds cua B0.
A0 (R0) tinh tu track cua B0 ngoai Kaggle. Cong tai tao (B0 so voi run 17) va bootstrap ghep cap chay ngoai Kaggle
(scripts/experiments/w12_ablation_metrics.py).

    python w12_ablation.py --data-root /kaggle/input --tools <tools> --weights best.pt --out /kaggle/working --commit <sha> --runner manual
Thu logic: --max-videos 2 --codes B0 T1 (thu muc w12_ablation_smoke).
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import logging
import os
import platform
import shutil
import subprocess
import sys
import time
import zipfile
from pathlib import Path

LOG = logging.getLogger("w12_ablation")
STRIDE = 10
CODES = {   # ma -> (iou NMS, agnostic, tracker cfg)
    "B0": (0.5, False, "configs/tracker_bytetrack_e1.yaml"),
    "P0": (0.7, False, "configs/tracker_bytetrack_e1.yaml"),
    "P1": (0.5, True, "configs/tracker_bytetrack_e1.yaml"),
    "T1": (0.5, False, "configs/tracker_botsort_e1.yaml"),
}


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for c in iter(lambda: fh.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


class FrameHolder:
    """Giu frame vua dua vao detector de tracker (BoT-SORT/GMC) nhan dung frame hien tai: e1pipe.run_source goi detector roi
    track_step tuan tu tren cung mot frame."""

    def __init__(self, det):
        self.det, self.frame = det, None

    def __call__(self, frame):
        self.frame = frame
        return self.det(frame)


class ImgTracker:
    """Boc tracker Ultralytics: update(results) -> update(results, img=frame hien tai), giong model.track."""

    def __init__(self, tracker, holder: FrameHolder):
        self.t, self.h = tracker, holder

    def update(self, results, img=None, **kw):
        return self.t.update(results, self.h.frame if img is None else img, **kw)


def make_tracker(cfg: dict, holder: FrameHolder):
    from ultralytics.trackers.bot_sort import BOTSORT
    from ultralytics.trackers.byte_tracker import BYTETracker
    from ultralytics.utils import IterableSimpleNamespace
    ns = IterableSimpleNamespace(**cfg)
    if cfg["tracker_type"] == "bytetrack":
        return BYTETracker(args=ns)                      # giong e1pipe.make_tracker (B0 khong doi)
    if cfg["tracker_type"] == "botsort":
        return ImgTracker(BOTSORT(args=ns), holder)
    raise ValueError(f"tracker_type {cfg['tracker_type']}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-root", type=Path, required=True)
    ap.add_argument("--tools", type=Path, required=True)
    ap.add_argument("--weights", type=Path, required=True)
    ap.add_argument("--max-videos", type=int, default=0, help="chi de thu logic")
    ap.add_argument("--codes", nargs="+", choices=list(CODES), default=list(CODES))
    ap.add_argument("--out", type=Path, default=Path("/kaggle/working"))
    ap.add_argument("--commit", default="UNKNOWN")
    ap.add_argument("--runner", choices=["manual", "github-actions"], default="manual")
    a = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    for sub in ("scripts/pipeline", "scripts/alert", "scripts/kaggle", "scripts/experiments"):
        sys.path.insert(0, str(a.tools / sub))
    import e1pipe  # noqa: E402
    import w11_freeze  # noqa: E402
    import yaml  # noqa: E402
    from w3_export_yolo import find_video_dir, load_labels  # noqa: E402
    from w5_track_videos import video_meta  # noqa: E402
    from w10_test_eval import GT_FIELDS, rcsv, video_list, wcsv  # noqa: E402

    if not a.max_videos and a.codes != list(CODES):
        raise SystemExit("ban chinh phai chay du B0 P0 P1 T1 (W12_PLAN muc A), khong chon bot")
    if "T1" in a.codes and "B0" not in a.codes:
        raise SystemExit("T1 chep luot AP cua B0: can chay B0")
    root = a.out / ("w12_ablation" if not a.max_videos else "w12_ablation_smoke")
    if root.exists():
        raise SystemExit(f"{root} da ton tai; khong chay de len ket qua cu")
    root.mkdir(parents=True)
    status: dict[str, dict] = {}

    def save_status():
        (root / "stage_status.json").write_text(json.dumps(status, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    diff = w11_freeze.check(a.tools)
    if diff:
        status["freeze"] = {"status": "FAILED", "diff": diff[:20]}; save_status()
        raise SystemExit(f"freeze_w11 lech: {diff[:3]}")
    status["freeze"] = {"status": "OK"}
    choice = json.loads((a.tools / "data/manifests/test_model_choice.json").read_text(encoding="utf-8"))
    wsha = sha256(a.weights)
    if wsha != choice["weights_sha256"]:
        raise SystemExit("weights khac test_model_choice.json")
    audit = {r["video_id"]: r for r in rcsv(a.tools / "results/W02/kaggle_run_01/annotation_audit.csv")}
    expect = {r["relative_path"]: r["expected"] for r in rcsv(a.tools / "results/W02/kaggle_run_01/checksum_verification.csv")}
    vids = video_list(a.tools, "val", a.max_videos)
    test_ids = {r["video_id"] for r in rcsv(a.tools / "data/manifests/test_manifest_v1.csv")}
    if test_ids & {v["video_id"] for v in vids}:
        raise SystemExit("danh sach val co video test")
    vdir = find_video_dir(a.data_root) / "Video_V"
    common = root / "_common"
    meta, files = [], []
    for v in vids:
        vid = v["video_id"]; mp4 = vdir / f"{vid}.mp4"; mat = vdir / f"{vid}_LABELS.mat"
        for p in (mp4, mat):
            s = sha256(p)
            if s != expect.get(f"Data/Video_V/{p.name}"):
                raise SystemExit(f"{p.name}: SHA-256 khac checksum W2")
            files.append({"path": f"Data/Video_V/{p.name}", "sha256": s})
        n = int(audit[vid]["frames_decoded"]); lab = load_labels(mat)
        if len(lab) < n or any(b == "MALFORMED" for b in lab[:n]):
            raise SystemExit(f"{vid}: nhan khong hop le")
        wcsv(common / "gt" / f"{vid}.csv", [{"frame": i, "x": b[0], "y": b[1], "w": b[2], "h": b[3]} for i, b in enumerate(lab[:n]) if b is not None], GT_FIELDS)
        meta.append({"video_id": vid, "class_name": v["class_name"], "frames": n, **video_meta(mp4)})
    meta_fields = ["video_id", "class_name", "frames", "fps", "width", "height"]
    rois = yaml.safe_load((a.tools / "configs/roi_w6.yaml").read_text(encoding="utf-8"))
    poly = next(r["polygon"] for r in rois["rois"] if r["name"] == rois["primary"])
    acfg = yaml.safe_load((a.tools / "configs/alert_e1.yaml").read_text(encoding="utf-8"))
    import torch
    import ultralytics
    if not torch.cuda.is_available():
        raise SystemExit("can GPU (C0)")
    codes_cfg = {}
    for c in a.codes:
        iou, agn, trp = CODES[c]
        codes_cfg[c] = {"detector": {"conf": 0.1, "nms_iou": iou, "agnostic_nms": agn, "imgsz": 640, "batch": 1, "device": "0", "runtime": "pytorch"},
                        "pass_b": {"conf": 0.001, "iou": iou, "agnostic_nms": agn, "imgsz": 640, "max_det": 300, "stride": STRIDE},
                        "tracker_cfg_path": trp, "tracker_cfg_sha256": sha256(a.tools / trp),
                        "tracker": yaml.safe_load((a.tools / trp).read_text(encoding="utf-8"))}
    inputs = {"split": "val", "plan": "docs/w12/W12_PLAN.md muc A", "codes": codes_cfg, "videos": len(meta),
              "frames_expected": sum(m["frames"] for m in meta), "model": choice, "weights_sha256": wsha, "data_sha256": files,
              "freeze_sha256": sha256(a.tools / w11_freeze.FREEZE), "commit": a.commit, "runner": a.runner,
              "actions_run_id": os.environ.get("GITHUB_RUN_ID", ""),
              "env": {"python": platform.python_version(), "torch": torch.__version__, "ultralytics": ultralytics.__version__,
                      "gpu": torch.cuda.get_device_name(0)}}
    (root / "inputs.json").write_text(json.dumps(inputs, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    status["inputs"] = {"status": "OK", "videos": len(meta), "sha256_checked": len(files)}
    save_status()

    from ultralytics import YOLO
    model = YOLO(str(a.weights))
    rc = 0
    for code in a.codes:
        cfg = codes_cfg[code]; ev = root / code; t0 = time.time()
        try:
            shutil.copytree(common / "gt", ev / "gt")
            wcsv(ev / "meta.csv", meta, meta_fields)
            d = cfg["detector"]
            base_det = e1pipe.UltralyticsDetector(str(a.weights), conf=d["conf"], iou=d["nms_iou"], imgsz=d["imgsz"], device="0")
            if d["agnostic_nms"]:
                base_det.kw["agnostic_nms"] = True
            holder = FrameHolder(base_det)
            sink = e1pipe.Sink(ev, f"w12_{code}", a.commit, wsha, {"detector": d, "tracker": cfg["tracker"], "roi": rois["primary"],
                                                                    "alert": acfg.get("version"), "ablation": code}, "0", f"w12 ablation {code}", save_csv=True)
            timing = []
            for m in meta:
                s = e1pipe.run_source(e1pipe.read_frames(vdir / f"{m['video_id']}.mp4"), m["video_id"], m["class_name"], float(m["fps"]),
                                      int(m["width"]), int(m["height"]), m["frames"], holder, make_tracker(cfg["tracker"], holder),
                                      sink, poly, acfg, rois["primary"], wsha)
                if s["frames"] != m["frames"]:
                    raise RuntimeError(f"{m['video_id']}: giai ma {s['frames']} frame, audit W2 {m['frames']}")
                timing.append({"video_id": m["video_id"], "frames": s["frames"], "seconds": s["seconds"]})
            sink.close()
            wcsv(ev / "timing.csv", timing, ["video_id", "frames", "seconds"])
            shutil.rmtree(ev / "frames", ignore_errors=True)            # FrameResult khong can cho danh gia
            if code == "T1":
                shutil.copy2(root / "B0" / "ap_preds.csv.gz", ev / "ap_preds.csv.gz")
            else:
                pb = cfg["pass_b"]
                with gzip.open(ev / "ap_preds.csv.gz", "wt", encoding="utf-8", newline="") as fh:
                    w = csv.writer(fh); w.writerow(["video_id", "frame", "cls", "conf", "x", "y", "w", "h"])
                    for m in meta:
                        for f, fr in enumerate(e1pipe.read_frames(vdir / f"{m['video_id']}.mp4")):
                            if f % STRIDE:
                                continue
                            b = model.predict(fr, conf=pb["conf"], iou=pb["iou"], agnostic_nms=pb["agnostic_nms"], imgsz=pb["imgsz"],
                                              max_det=pb["max_det"], device="0", verbose=False)[0].boxes.cpu().numpy()
                            for (x1, y1, x2, y2), sc, c in zip(b.xyxy, b.conf, b.cls):
                                w.writerow([m["video_id"], f, int(c), f"{float(sc):.6f}", f"{x1:.2f}", f"{y1:.2f}", f"{x2 - x1:.2f}", f"{y2 - y1:.2f}"])
            r = subprocess.run([sys.executable, str(a.tools / "scripts/experiments/w10_test_metrics.py"), "--evidence", str(ev),
                                "--out", str(ev / "metrics"), "--bootstrap", "0"], capture_output=True, text=True)
            (ev / "metrics_log.txt").write_text(r.stdout + r.stderr, encoding="utf-8")
            if r.returncode:
                raise RuntimeError("w10_test_metrics loi: " + (r.stdout + r.stderr)[-300:])
            p = json.loads((ev / "metrics" / "test_metrics.json").read_text(encoding="utf-8"))["point"]
            status[code] = {"status": "OK", "seconds": round(time.time() - t0, 1), "mAP50": p["mAP50"], "mAP50_95": p["mAP50_95"],
                            "AP50_Drone": p["AP50_Drone"], "Drone_R": p["Drone_R"], "idsw_per_1000_gt_frames": p["idsw_per_1000_gt_frames"],
                            "R1_event_recall": p["R1_event_recall"]}
            LOG.info("%s: %s", code, json.dumps(status[code]))
        except Exception as ex:  # noqa: BLE001 - ghi loi, chay tiep bien the khac; job tra ma loi
            status[code] = {"status": "FAILED", "error": f"{type(ex).__name__}: {str(ex)[:800]}"}
            rc = 1
        save_status()
    shutil.rmtree(common, ignore_errors=True)
    man = [{"path": p.relative_to(root).as_posix(), "sha256": sha256(p)} for p in sorted(root.rglob("*")) if p.is_file()]
    (root / "OUTPUT_SHA256.json").write_text(json.dumps(man, indent=1) + "\n", encoding="utf-8")
    z = a.out / f"{root.name}_evidence.zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(root.rglob("*")):
            zf.write(p, p.relative_to(a.out))
    return rc


if __name__ == "__main__":
    sys.exit(main())
