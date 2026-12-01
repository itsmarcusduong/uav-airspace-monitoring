#!/usr/bin/env python3
"""E1 W11 Kaggle run 25 (#187): do ben duoi bien doi tong hop cua test (docs/w11/W11_PLAN.md muc C). Chi bao cao, khong chon gi.

Cung giao thuc va cung ma voi run 24 (scripts/kaggle/w10_test_eval.py), chi them bien doi frame (w11_perturb.py) truoc detector
o ca hai luot. Moi bien doi mot thu muc <out>/w11_robust/<ma>/ co cung cau truc evidence voi run 24 (meta.csv, gt/, dets/,
tracks/, ap_preds.csv.gz, events.sqlite) de scripts/experiments/w10_test_metrics.py doc duoc; bootstrap ghep cap lam ngoai
Kaggle (scripts/experiments/w11_robust_metrics.py). "clean" la cong: phai khop run 24.

    python w11_robustness.py --data-root /kaggle/input --tools <tools> --weights best.pt --split test --out /kaggle/working \
        --commit <sha> --runner manual [--codes clean res_050 ...]
Thu logic khong dung test: --split val --max-videos 2 --codes clean jpeg_q20.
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

LOG = logging.getLogger("w11_robustness")
STRIDE = 10


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for c in iter(lambda: fh.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-root", type=Path, required=True)
    ap.add_argument("--tools", type=Path, required=True)
    ap.add_argument("--weights", type=Path, required=True)
    ap.add_argument("--split", choices=["test", "val"], required=True)
    ap.add_argument("--max-videos", type=int, default=0, help="chi cho --split val (thu logic)")
    ap.add_argument("--codes", nargs="+", default=None, help="mac dinh: tat ca muc trong w11_perturb.LEVELS")
    ap.add_argument("--out", type=Path, default=Path("/kaggle/working"))
    ap.add_argument("--commit", default="UNKNOWN")
    ap.add_argument("--runner", choices=["manual", "github-actions"], default="manual")
    a = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    for sub in ("scripts/pipeline", "scripts/alert", "scripts/kaggle", "scripts/experiments"):
        sys.path.insert(0, str(a.tools / sub))
    import e1pipe  # noqa: E402
    import w11_freeze  # noqa: E402
    import w11_perturb as pt  # noqa: E402
    import yaml  # noqa: E402
    from w3_export_yolo import find_video_dir, load_labels  # noqa: E402
    from w5_track_videos import video_meta  # noqa: E402
    from w10_test_eval import GT_FIELDS, rcsv, video_list, wcsv  # noqa: E402

    codes = a.codes or list(pt.LEVELS)
    if a.split == "test" and set(codes) != set(pt.LEVELS):
        raise SystemExit("--split test phai chay du cac muc da dang ky (W11_PLAN muc C), khong chon bot")
    root = a.out / ("w11_robust" if a.split == "test" else "w11_robust_smoke_val")
    if root.exists():
        raise SystemExit(f"{root} da ton tai; khong chay de len ket qua cu")
    root.mkdir(parents=True)
    status: dict[str, dict] = {}

    def save_status():
        (root / "stage_status.json").write_text(json.dumps(status, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # ------------------------------------------------------------------ freeze + inputs (giong run 24)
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
    vids = video_list(a.tools, a.split, a.max_videos)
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
    cfg_tr = yaml.safe_load((a.tools / "configs/tracker_bytetrack_e1.yaml").read_text(encoding="utf-8"))
    rois = yaml.safe_load((a.tools / "configs/roi_w6.yaml").read_text(encoding="utf-8"))
    poly = next(r["polygon"] for r in rois["rois"] if r["name"] == rois["primary"])
    acfg = yaml.safe_load((a.tools / "configs/alert_e1.yaml").read_text(encoding="utf-8"))
    det_cfg = {"conf": 0.1, "nms_iou": 0.5, "imgsz": 640, "batch": 1, "device": "0", "quantize": None, "runtime": "pytorch"}
    ap_cfg = {"conf": 0.001, "iou": 0.5, "imgsz": 640, "max_det": 300, "stride": STRIDE}
    import torch
    import ultralytics
    if not torch.cuda.is_available():
        raise SystemExit("can GPU (C0)")
    inputs = {"split": a.split, "plan": "docs/w11/W11_PLAN.md muc C", "codes": {c: list(pt.LEVELS[c]) for c in codes}, "videos": len(meta),
              "frames_expected": sum(m["frames"] for m in meta), "model": choice, "weights_sha256": wsha, "detector": det_cfg,
              "pass_b": ap_cfg, "data_sha256": files, "freeze_sha256": sha256(a.tools / w11_freeze.FREEZE),
              "commit": a.commit, "runner": a.runner, "actions_run_id": os.environ.get("GITHUB_RUN_ID", ""),
              "env": {"python": platform.python_version(), "torch": torch.__version__, "ultralytics": ultralytics.__version__,
                      "gpu": torch.cuda.get_device_name(0)}}
    (root / "inputs.json").write_text(json.dumps(inputs, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    status["inputs"] = {"status": "OK", "videos": len(meta), "sha256_checked": len(files)}
    save_status()

    from ultralytics import YOLO
    from ultralytics.utils import IterableSimpleNamespace
    det = e1pipe.UltralyticsDetector(str(a.weights), conf=0.1, iou=0.5, imgsz=640, device="0")
    model = YOLO(str(a.weights))
    rc = 0
    for code in codes:
        ev = root / code; t0 = time.time()
        try:
            shutil.copytree(common / "gt", ev / "gt")
            wcsv(ev / "meta.csv", meta, meta_fields)
            # luot (a)
            sink = e1pipe.Sink(ev, f"w11_{code}", a.commit, wsha, {"detector": det_cfg, "tracker": cfg_tr, "roi": rois["primary"],
                                                                    "alert": acfg.get("version"), "perturb": code}, "0", f"w11 robust {code}", save_csv=True)
            for m in meta:
                s = e1pipe.run_source(pt.stream(e1pipe.read_frames(vdir / f"{m['video_id']}.mp4"), code, m["video_id"]), m["video_id"],
                                      m["class_name"], float(m["fps"]), int(m["width"]), int(m["height"]), m["frames"], det,
                                      e1pipe.make_tracker(IterableSimpleNamespace(**cfg_tr)), sink, poly, acfg, rois["primary"], wsha)
                if s["frames"] != m["frames"]:
                    raise RuntimeError(f"{m['video_id']}: giai ma {s['frames']} frame, audit W2 {m['frames']}")
            sink.close()
            shutil.rmtree(ev / "frames", ignore_errors=True)            # FrameResult khong can cho danh gia; giam dung luong
            # luot (b)
            with gzip.open(ev / "ap_preds.csv.gz", "wt", encoding="utf-8", newline="") as fh:
                w = csv.writer(fh); w.writerow(["video_id", "frame", "cls", "conf", "x", "y", "w", "h"])
                for m in meta:
                    for f, fr in enumerate(e1pipe.read_frames(vdir / f"{m['video_id']}.mp4")):
                        if f % STRIDE:
                            continue
                        b = model.predict(pt.apply(fr, code, m["video_id"], f), conf=ap_cfg["conf"], iou=ap_cfg["iou"], imgsz=ap_cfg["imgsz"],
                                          max_det=ap_cfg["max_det"], device="0", verbose=False)[0].boxes.cpu().numpy()
                        for (x1, y1, x2, y2), sc, c in zip(b.xyxy, b.conf, b.cls):
                            w.writerow([m["video_id"], f, int(c), f"{float(sc):.6f}", f"{x1:.2f}", f"{y1:.2f}", f"{x2 - x1:.2f}", f"{y2 - y1:.2f}"])
            r = subprocess.run([sys.executable, str(a.tools / "scripts/experiments/w10_test_metrics.py"), "--evidence", str(ev),
                                "--out", str(ev / "metrics"), "--bootstrap", "0"], capture_output=True, text=True)
            (ev / "metrics_log.txt").write_text(r.stdout + r.stderr, encoding="utf-8")
            if r.returncode:
                raise RuntimeError("w10_test_metrics loi: " + (r.stdout + r.stderr)[-300:])
            p = json.loads((ev / "metrics" / "test_metrics.json").read_text(encoding="utf-8"))["point"]
            status[code] = {"status": "OK", "seconds": round(time.time() - t0, 1), "mAP50": p["mAP50"], "AP50_Drone": p["AP50_Drone"],
                            "Drone_R": p["Drone_R"], "R1_event_recall": p["R1_event_recall"]}
            LOG.info("%s: mAP50 %.4f, Drone AP50 %s, Drone R %s", code, p["mAP50"] or 0, p["AP50_Drone"], p["Drone_R"])
        except Exception as ex:  # noqa: BLE001 - ghi loi, chay tiep muc khac (moi muc doc lap), job tra ma loi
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
