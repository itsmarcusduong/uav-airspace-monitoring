#!/usr/bin/env python3
"""E1 W12 Kaggle run 29 (#206): ablation suy luan tren UAVDB (docs/w12/W12_PLAN.md muc B). Giu nguyen weights va nguong; khong huan luyen.

- U0: predict anh goc, imgsz 640 (giong run 27d, w11_ood.PRED);
- U1: imgsz 1280;
- U2: chia o 640x640 chong 64 px, so o ceil((W-64)/576) x ceil((H-64)/576) dat deu; hop dua ve toa do anh goc, gop moi o roi NMS cung
  lop IoU 0,5, giu toi da 300 hop (nhu max_det). Moi o imgsz 640.
Moi cau hinh: conf 0,001 (cho AP), images.csv / gt.csv.gz / preds.csv.gz nhu run 27 -> w11_ood_metrics.evaluate; thoi gian tung anh
(tien xu ly + suy luan + gop o, khong tinh doc/giai ma anh; anh dau tien moi cau hinh chay nong khong tinh) -> timing.csv.gz.

  run 29a: --split val  (U0 U1 U2; chon ngoai Kaggle bang scripts/experiments/w12_uavdb_select.py)
  run 29b: --split test --config <U1|U2>  (chi cau hinh da chon trong results/W12/uavdb/uavdb_selection.json; U0 khong chay test)

    python w12_uavdb.py --tools <tools> --weights best.pt --split val --out /kaggle/working --commit <sha>
Khong luu anh vao Output (kiem lai truoc khi nen).
"""
from __future__ import annotations

import argparse
import csv
import gzip
import json
import logging
import math
import os
import platform
import sys
import time
import zipfile
from pathlib import Path

LOG = logging.getLogger("w12_uavdb")
TILE, OVERLAP = 640, 64
CONFIGS = {"U0": {"mode": "full", "imgsz": 640}, "U1": {"mode": "full", "imgsz": 1280}, "U2": {"mode": "tiles", "imgsz": 640, "tile": TILE, "overlap": OVERLAP}}
PRED = {"conf": 0.001, "iou": 0.5, "max_det": 300}


def tile_origins(w: int, h: int, tile: int = TILE, overlap: int = OVERLAP) -> list[tuple[int, int]]:
    """Goc trai tren cac o: n = ceil((L - overlap) / (tile - overlap)) moi chieu (toi thieu 1), dat deu tu 0 toi L - tile."""
    def axis(L: int) -> list[int]:
        if L <= tile:
            return [0]
        n = max(1, math.ceil((L - overlap) / (tile - overlap)))
        return [round(i * (L - tile) / (n - 1)) for i in range(n)] if n > 1 else [0]
    return [(x, y) for y in axis(h) for x in axis(w)]


def merge_nms(boxes, iou: float = 0.5, max_det: int = 300):
    """boxes: mang (N, 6) x1,y1,x2,y2,conf,cls toa do anh goc. NMS cung lop roi giu max_det hop conf cao nhat."""
    import numpy as np
    import torch
    import torchvision
    if len(boxes) == 0:
        return np.zeros((0, 6), np.float32)
    t = torch.as_tensor(boxes, dtype=torch.float32)
    keep = torchvision.ops.batched_nms(t[:, :4], t[:, 4], t[:, 5].long(), iou)
    keep = keep[torch.argsort(t[keep, 4], descending=True, stable=True)][:max_det]
    return t[keep].numpy()


def predict(model, img, cfg: dict, device: str):
    import numpy as np
    if cfg["mode"] == "full":
        b = model.predict(img, imgsz=cfg["imgsz"], device=device, verbose=False, **PRED)[0].boxes.cpu().numpy()
        return np.concatenate([b.xyxy, b.conf[:, None], b.cls[:, None]], axis=1) if len(b) else np.zeros((0, 6), np.float32)
    h, w = img.shape[:2]
    parts = []
    for x0, y0 in tile_origins(w, h, cfg["tile"], cfg["overlap"]):
        crop = img[y0:y0 + cfg["tile"], x0:x0 + cfg["tile"]]
        b = model.predict(crop, imgsz=cfg["imgsz"], device=device, verbose=False, **PRED)[0].boxes.cpu().numpy()
        if len(b):
            xy = b.xyxy.copy(); xy[:, [0, 2]] += x0; xy[:, [1, 3]] += y0
            parts.append(np.concatenate([xy, b.conf[:, None], b.cls[:, None]], axis=1))
    return merge_nms(np.concatenate(parts) if parts else np.zeros((0, 6), np.float32), PRED["iou"], PRED["max_det"])


def run_config(name: str, cfg: dict, z, items, model, d: Path, device: str, ood) -> dict:
    import cv2
    import numpy as np
    d.mkdir(parents=True, exist_ok=True)
    t_start = time.time(); lat = []
    with (d / "images.csv").open("w", newline="", encoding="utf-8") as fi, gzip.open(d / "gt.csv.gz", "wt", newline="", encoding="utf-8") as fg, \
            gzip.open(d / "preds.csv.gz", "wt", newline="", encoding="utf-8") as fp, gzip.open(d / "timing.csv.gz", "wt", newline="", encoding="utf-8") as ft:
        wi, wg, wp, wt = csv.writer(fi), csv.writer(fg), csv.writer(fp), csv.writer(ft)
        wi.writerow(["image_id", "source", "group", "frame", "width", "height", "exist"])
        wg.writerow(["image_id", "x", "y", "w", "h"]); wp.writerow(["image_id", "cls", "conf", "x", "y", "w", "h"]); wt.writerow(["image_id", "ms"])
        for k, it in enumerate(items):
            img = cv2.imdecode(np.frombuffer(z.read(it["image"]), np.uint8), cv2.IMREAD_COLOR)
            if img is None:
                raise ValueError(f"khong doc duoc {it['image']}")
            h, w = img.shape[:2]
            g = ood.parse_yolo(z.read(it["label"]).decode("utf-8"), w, h)
            if k == 0:
                predict(model, img, cfg, device)                        # chay nong, khong tinh gio
            t0 = time.perf_counter(); b = predict(model, img, cfg, device); ms = 1000 * (time.perf_counter() - t0)
            iid = f"{k:06d}"; lat.append(ms)
            wi.writerow([iid, it["image"], it["group"], 0, w, h, 1 if g else 0])
            for bb in g:
                wg.writerow([iid, *(f"{v:.2f}" for v in bb)])
            for x1, y1, x2, y2, sc, c in b:
                wp.writerow([iid, int(c), f"{float(sc):.6f}", f"{x1:.2f}", f"{y1:.2f}", f"{x2 - x1:.2f}", f"{y2 - y1:.2f}"])
            wt.writerow([iid, f"{ms:.3f}"])
            if k % 500 == 0:
                LOG.info("[%s] %d/%d anh", name, k, len(items))
    import w11_ood_metrics as om
    m = om.evaluate(d)
    (d / "ood_metrics.json").write_text(json.dumps(m, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    s = sorted(lat)
    timing = {"images": len(lat), "throughput_img_s": round(len(lat) / (sum(lat) / 1000), 3) if lat else None,
              "p50_ms": round(s[len(s) // 2], 3) if s else None, "p95_ms": round(s[min(len(s) - 1, int(0.95 * len(s)))], 3) if s else None}
    (d / "timing_summary.json").write_text(json.dumps(timing, indent=2) + "\n", encoding="utf-8")
    return {"status": "OK", "seconds": round(time.time() - t_start, 1), **timing, **m["registered"]}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tools", type=Path, required=True)
    ap.add_argument("--weights", type=Path, required=True)
    ap.add_argument("--split", choices=["val", "test"], required=True)
    ap.add_argument("--config", choices=["U1", "U2"], default=None, help="chi voi --split test: cau hinh da chon tren val")
    ap.add_argument("--uavdb-zip", type=Path, default=None)
    ap.add_argument("--max-items", type=int, default=0, help="chi de thu logic (chi --split val)")
    ap.add_argument("--work", type=Path, default=Path("/tmp/e1_ood"))
    ap.add_argument("--out", type=Path, default=Path("/kaggle/working"))
    ap.add_argument("--commit", default="UNKNOWN")
    ap.add_argument("--runner", choices=["manual", "github-actions"], default="manual")
    ap.add_argument("--device", default="0")
    a = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    for sub in ("scripts/experiments", "scripts/kaggle"):
        sys.path.insert(0, str(a.tools / sub))
    import w11_freeze  # noqa: E402
    import w11_ood as ood  # noqa: E402
    if a.split == "test":
        if a.max_items:
            raise SystemExit("test chi chay mot lan tren du split, khong --max-items")
        sel = json.loads((a.tools / "results/W12/uavdb/uavdb_selection.json").read_text(encoding="utf-8"))
        if sel.get("choice") in (None, "U0"):
            raise SystemExit("luat B.4: chon U0 (hoac chua chon) -> khong chay test")
        if a.config != sel["choice"]:
            raise SystemExit(f"--config {a.config} khac cau hinh da chon tren val ({sel['choice']})")
        names = [a.config]
    else:
        if a.config:
            raise SystemExit("--config chi dung voi --split test")
        names = list(CONFIGS)
    root = a.out / (f"w12_uavdb_{a.split}" + ("_smoke" if a.max_items else ""))
    if root.exists():
        raise SystemExit(f"{root} da ton tai; khong chay de len ket qua cu")
    root.mkdir(parents=True); a.work.mkdir(parents=True, exist_ok=True)
    status: dict[str, dict] = {}

    def save():
        (root / "stage_status.json").write_text(json.dumps(status, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    diff = w11_freeze.check(a.tools)
    if diff:
        status["freeze"] = {"status": "FAILED", "diff": diff[:20]}; save()
        raise SystemExit(f"freeze_w11 lech: {diff[:3]}")
    status["freeze"] = {"status": "OK"}
    choice = json.loads((a.tools / "data/manifests/test_model_choice.json").read_text(encoding="utf-8"))
    wsha = ood.digest(a.weights)
    if wsha != choice["weights_sha256"]:
        raise SystemExit("weights khac test_model_choice.json")
    import torch
    import ultralytics
    from ultralytics import YOLO
    zpath = ood.acquire("uavdb", a, a.work)
    with ood.open_archive(zpath) as z:
        items = ood.plan_uavdb(z, a.split)
        if a.max_items:
            items = items[:a.max_items]
        groups = sorted({it["group"] for it in items})
        (root / "inputs.json").write_text(json.dumps({
            "plan": "docs/w12/W12_PLAN.md muc B", "license": "#188", "split": a.split, "configs": {n: CONFIGS[n] for n in names}, "predict": PRED,
            "groups": groups, "images": len(items), "source": {"zip": zpath.name, "bytes": zpath.stat().st_size, "md5": ood.UAVDB_MD5},
            "model": choice, "weights_sha256": wsha, "commit": a.commit, "runner": a.runner, "actions_run_id": os.environ.get("GITHUB_RUN_ID", ""),
            "env": {"python": platform.python_version(), "torch": torch.__version__, "ultralytics": ultralytics.__version__,
                    "gpu": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "cpu"}}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        status["inputs"] = {"status": "OK", "images": len(items), "groups": len(groups)}; save()
        model = YOLO(str(a.weights))
        rc = 0
        for n in names:
            try:
                status[n] = run_config(n, CONFIGS[n], z, items, model, root / n, a.device, ood)
                LOG.info("%s: %s", n, json.dumps(status[n], ensure_ascii=False)[:400])
            except Exception as e:  # noqa: BLE001 - cau hinh doc lap: ghi ly do, chay tiep
                status[n] = {"status": "FAILED", "error": f"{type(e).__name__}: {e}"[:600]}; rc = 1
            save()
    zp = a.out / f"{root.name}_evidence.zip"
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(root.rglob("*")):
            if p.is_file():
                if p.suffix.lower() in ood.IMG_EXT + (".mp4", ".avi"):
                    raise SystemExit(f"Output co anh/video: {p}")
                zf.write(p, p.relative_to(a.out))
    return rc


if __name__ == "__main__":
    sys.exit(main())
