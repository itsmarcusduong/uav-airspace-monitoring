#!/usr/bin/env python3
"""E1 W10 Kaggle run 24 (#159): mo test kha kien mot lan theo docs/w10/test_eval_protocol.md.

Cac buoc (stage_status.json ghi tung buoc; loi bat ky -> dung, khong bo qua video):
  inputs   danh sach video tu data/manifests/test_manifest_v1.csv (include=True, 32 video), kiem SHA-256 mp4 va
           _LABELS.mat theo results/W02/kaggle_run_01/checksum_verification.csv, nhan offset0 -> gt/, meta.csv;
           mo hinh tu data/manifests/test_model_choice.json (weights phai dung SHA-256)
  pass_a   e1pipe C0 (PyTorch fp32, conf 0,1, NMS cung lop IoU 0,5, imgsz 640, batch 1) + ByteTrack-e1 + R1, tung frame;
           luu dets/, tracks/, events.sqlite, FrameResult; so frame giai ma phai bang annotation audit W2
  pass_b   predict conf 0,001 (NMS IoU 0,5, imgsz 640, max_det 300) tren frame stride 10, chi de tinh AP -> ap_preds.csv.gz
  metrics  scripts/experiments/w10_test_metrics.py (10 000 bootstrap) -> metrics/

Thu nghiem logic khong dung test: --split val --max-videos 2 (video val cua run 17), ket qua khong phai ket qua test.

    python w10_test_eval.py --data-root /kaggle/input --tools <tools> --weights best.pt --split test \
        --out /kaggle/working --commit <sha> --runner manual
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

LOG = logging.getLogger("w10_test_eval")
STRIDE = 10
GT_FIELDS = ["frame", "x", "y", "w", "h"]


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for c in iter(lambda: fh.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def rcsv(p: Path) -> list[dict]:
    with p.open(encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def wcsv(p: Path, rows: list[dict], fields: list[str]) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields); w.writeheader(); w.writerows(rows)


def video_list(tools: Path, split: str, max_videos: int) -> list[dict]:
    if split == "test":
        rows = [r for r in rcsv(tools / "data/manifests/test_manifest_v1.csv") if r["include"] == "True"]
        if max_videos:
            raise SystemExit("--max-videos khong dung voi --split test: test chi chay mot lan tren du danh sach")
        return [{"video_id": r["video_id"], "class_name": r["class_name"]} for r in rows]
    rows = rcsv(tools / "results/W08/kaggle_run_17/w8_run17/meta.csv")
    rows.sort(key=lambda r: r["video_id"])
    return [{"video_id": r["video_id"], "class_name": r["class_name"]} for r in rows[: max_videos or None]]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-root", type=Path, required=True)
    ap.add_argument("--tools", type=Path, required=True)
    ap.add_argument("--weights", type=Path, required=True)
    ap.add_argument("--split", choices=["test", "val"], required=True)
    ap.add_argument("--max-videos", type=int, default=0, help="chi cho --split val (thu logic)")
    ap.add_argument("--bootstrap", type=int, default=10_000)
    ap.add_argument("--out", type=Path, default=Path("/kaggle/working"))
    ap.add_argument("--commit", default="UNKNOWN")
    ap.add_argument("--runner", choices=["manual", "github-actions"], default="manual")
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    tag = a.tag or ("w10_test" if a.split == "test" else "w10_test_smoke_val")
    ev = a.out / tag
    if ev.exists():
        raise SystemExit(f"{ev} da ton tai: test chi chay mot lan; neu loi ha tang, luu log va dung --tag moi (giao thuc muc 1.6)")
    ev.mkdir(parents=True)
    status: dict[str, dict] = {}

    def save_status():
        (ev / "stage_status.json").write_text(json.dumps(status, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    for sub in ("scripts/pipeline", "scripts/alert", "scripts/kaggle"):
        sys.path.insert(0, str(a.tools / sub))
    import e1pipe  # noqa: E402
    import yaml  # noqa: E402
    from w3_export_yolo import find_video_dir, load_labels  # noqa: E402
    from w5_track_videos import video_meta  # noqa: E402

    # ------------------------------------------------------------------ inputs
    choice = json.loads((a.tools / "data/manifests/test_model_choice.json").read_text(encoding="utf-8"))
    wsha = sha256(a.weights)
    if wsha != choice["weights_sha256"]:
        raise SystemExit(f"weights {wsha[:12]} khac test_model_choice.json {choice['weights_sha256'][:12]}")
    audit = {r["video_id"]: r for r in rcsv(a.tools / "results/W02/kaggle_run_01/annotation_audit.csv")}
    expect = {r["relative_path"]: r["expected"] for r in rcsv(a.tools / "results/W02/kaggle_run_01/checksum_verification.csv")}
    vids = video_list(a.tools, a.split, a.max_videos)
    vdir = find_video_dir(a.data_root) / "Video_V"
    meta, files = [], []
    for v in vids:
        vid = v["video_id"]; mp4 = vdir / f"{vid}.mp4"; mat = vdir / f"{vid}_LABELS.mat"
        for p in (mp4, mat):
            s = sha256(p); e = expect.get(f"Data/Video_V/{p.name}")
            if s != e:
                raise SystemExit(f"{p.name}: SHA-256 {s[:12]} khac checksum W2 {str(e)[:12]}")
            files.append({"path": f"Data/Video_V/{p.name}", "sha256": s})
        n = int(audit[vid]["frames_decoded"])
        lab = load_labels(mat)
        if len(lab) < n:
            raise SystemExit(f"{vid}: {len(lab)} muc nhan < {n} frame (video phai bi loai o manifest)")
        bad = [i for i, b in enumerate(lab[:n]) if b == "MALFORMED"]
        if bad:
            raise SystemExit(f"{vid}: nhan loi o frame {bad[:5]}")
        gt = [{"frame": i, "x": b[0], "y": b[1], "w": b[2], "h": b[3]} for i, b in enumerate(lab[:n]) if b is not None]   # offset0
        wcsv(ev / "gt" / f"{vid}.csv", gt, GT_FIELDS)
        meta.append({"video_id": vid, "class_name": v["class_name"], "frames": n, "gt_frames": len(gt), **video_meta(mp4)})
    wcsv(ev / "meta.csv", meta, ["video_id", "class_name", "frames", "gt_frames", "fps", "width", "height"])
    cfg_paths = ["configs/tracker_bytetrack_e1.yaml", "configs/roi_w6.yaml", "configs/alert_e1.yaml",
                 "data/manifests/test_manifest_v1.csv", "data/manifests/test_model_choice.json"]
    cfg_tr = yaml.safe_load((a.tools / cfg_paths[0]).read_text(encoding="utf-8"))
    rois = yaml.safe_load((a.tools / cfg_paths[1]).read_text(encoding="utf-8"))
    poly = next(r["polygon"] for r in rois["rois"] if r["name"] == rois["primary"])
    acfg = yaml.safe_load((a.tools / cfg_paths[2]).read_text(encoding="utf-8"))
    det_cfg = {"conf": 0.1, "nms_iou": 0.5, "imgsz": 640, "batch": 1, "device": "0", "quantize": None, "runtime": "pytorch"}
    ap_cfg = {"conf": 0.001, "iou": 0.5, "imgsz": 640, "max_det": 300, "stride": STRIDE}
    inputs = {"split": a.split, "test_used": a.split == "test", "smoke": a.split != "test", "videos": len(meta),
              "frames_expected": sum(m["frames"] for m in meta), "model": choice, "weights_sha256": wsha,
              "pass_a": {"config": "C0", "detector": det_cfg, "tracker": "tracker_bytetrack_e1", "roi": rois["primary"], "alert": acfg.get("version")},
              "pass_b": ap_cfg, "files_sha256": {p: sha256(a.tools / p) for p in cfg_paths}, "data_sha256": files,
              "trackers": {"tracker_bytetrack_e1": {"cfg": cfg_tr}}, "detector": det_cfg,
              "commit": a.commit, "runner": a.runner, "actions_run_id": os.environ.get("GITHUB_RUN_ID", "")}
    (ev / "inputs.json").write_text(json.dumps(inputs, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    status["inputs"] = {"status": "OK", "videos": len(meta), "sha256_checked": len(files)}
    save_status()

    import torch
    import ultralytics
    if not torch.cuda.is_available():
        raise SystemExit("can GPU (C0 = PyTorch fp32 tren GPU)")
    try:
        smi = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"],
                             capture_output=True, text=True, timeout=20).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        smi = "none"
    env = {"python": platform.python_version(), "platform": platform.platform(), "torch": torch.__version__,
           "ultralytics": ultralytics.__version__, "gpu": torch.cuda.get_device_name(0), "nvidia_smi": smi,
           "commit": a.commit, "args": {k: str(x) for k, x in vars(a).items()}}
    try:
        import cv2
        import numpy
        env["cv2"] = cv2.__version__; env["numpy"] = numpy.__version__
    except ImportError:
        pass
    (ev / "env.json").write_text(json.dumps(env, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # ------------------------------------------------------------------ luot (a): e1pipe C0
    from ultralytics.utils import IterableSimpleNamespace
    t0 = time.time()
    try:
        det = e1pipe.UltralyticsDetector(str(a.weights), conf=0.1, iou=0.5, imgsz=640, device="0")
        sink = e1pipe.Sink(ev, tag, a.commit, wsha, {"detector": det_cfg, "tracker": cfg_tr, "roi": rois["primary"], "alert": acfg.get("version")},
                           "0", f"w10 test {tag}", save_csv=True)
        timing = []
        for m in meta:
            s = e1pipe.run_source(e1pipe.read_frames(vdir / f"{m['video_id']}.mp4"), m["video_id"], m["class_name"], float(m["fps"]),
                                  int(m["width"]), int(m["height"]), m["frames"], det, e1pipe.make_tracker(IterableSimpleNamespace(**cfg_tr)),
                                  sink, poly, acfg, rois["primary"], wsha)
            if s["frames"] != m["frames"]:
                raise RuntimeError(f"{m['video_id']}: giai ma {s['frames']} frame, audit W2 {m['frames']}")
            timing.append({"tracker": "tracker_bytetrack_e1", "video_id": m["video_id"], "frames": s["frames"], "seconds": s["seconds"],
                           "fps": round(s["frames"] / s["seconds"], 2) if s["seconds"] else ""})
        sink.close()
        wcsv(ev / "timing.csv", timing, ["tracker", "video_id", "frames", "seconds", "fps"])
        status["pass_a"] = {"status": "OK", "frames": sum(t["frames"] for t in timing), "seconds": round(time.time() - t0, 1)}
        status["detect"] = {"status": "OK"}; status["dump"] = {"status": "OK"}
    except Exception as ex:  # noqa: BLE001 - ghi loi, dung
        status["pass_a"] = {"status": "FAILED", "error": f"{type(ex).__name__}: {str(ex)[:800]}"}
        save_status()
        return 1
    save_status()

    # ------------------------------------------------------------------ luot (b): predict conf 0,001, stride 10
    t0 = time.time()
    try:
        from ultralytics import YOLO
        model = YOLO(str(a.weights))
        n_pred = 0
        with gzip.open(ev / "ap_preds.csv.gz", "wt", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh); w.writerow(["video_id", "frame", "cls", "conf", "x", "y", "w", "h"])
            for m in meta:
                k = 0
                for f, frame in enumerate(e1pipe.read_frames(vdir / f"{m['video_id']}.mp4")):
                    k += 1
                    if f % STRIDE:
                        continue
                    b = model.predict(frame, conf=ap_cfg["conf"], iou=ap_cfg["iou"], imgsz=ap_cfg["imgsz"], max_det=ap_cfg["max_det"],
                                      device="0", verbose=False)[0].boxes.cpu().numpy()
                    for (x1, y1, x2, y2), s, c in zip(b.xyxy, b.conf, b.cls):
                        w.writerow([m["video_id"], f, int(c), f"{float(s):.6f}", f"{x1:.2f}", f"{y1:.2f}", f"{x2 - x1:.2f}", f"{y2 - y1:.2f}"])
                        n_pred += 1
                if k != m["frames"]:
                    raise RuntimeError(f"{m['video_id']}: luot (b) giai ma {k} frame, audit W2 {m['frames']}")
        status["pass_b"] = {"status": "OK", "predictions": n_pred, "seconds": round(time.time() - t0, 1)}
    except Exception as ex:  # noqa: BLE001
        status["pass_b"] = {"status": "FAILED", "error": f"{type(ex).__name__}: {str(ex)[:800]}"}
        save_status()
        return 1
    save_status()

    # ------------------------------------------------------------------ metrics (cung script se chay lai ngoai Kaggle)
    t0 = time.time()
    r = subprocess.run([sys.executable, str(a.tools / "scripts/experiments/w10_test_metrics.py"), "--evidence", str(ev),
                        "--out", str(ev / "metrics"), "--bootstrap", str(a.bootstrap)], capture_output=True, text=True)
    (ev / "metrics_log.txt").write_text(r.stdout + r.stderr, encoding="utf-8")
    status["metrics"] = {"status": "OK" if r.returncode == 0 else "FAILED", "seconds": round(time.time() - t0, 1),
                         "tail": (r.stdout + r.stderr)[-600:]}
    save_status()
    man = [{"path": p.relative_to(ev).as_posix(), "sha256": sha256(p)} for p in sorted(ev.rglob("*")) if p.is_file() and p.name != "OUTPUT_SHA256.json"]
    (ev / "OUTPUT_SHA256.json").write_text(json.dumps(man, indent=1) + "\n", encoding="utf-8")
    z = a.out / f"{tag}_evidence.zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(ev.rglob("*")):
            zf.write(p, p.relative_to(a.out))
    LOG.info("%s: %s", tag, status["metrics"]["status"])
    return 0 if r.returncode == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
