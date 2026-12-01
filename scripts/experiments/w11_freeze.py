#!/usr/bin/env python3
"""W11-01 (#185): feature freeze - khoa weights, tham so detector, cau hinh, ma van hanh va danh sach du lieu (W11_PLAN muc A).

    python scripts/experiments/w11_freeze.py --write     # tao data/manifests/freeze_w11.json (chi khi chot freeze hoac co ADR)
    python scripts/experiments/w11_freeze.py --check     # FAIL neu tep da khoa bi doi (pytest va job Kaggle W11 goi ham nay)

Tep khoa ghi SHA-256 tung tep trong FROZEN (glob), tham so detector C0 va phien ban Ultralytics. Dong ket thuc dong LF/CRLF
khong lam lech SHA: tep van ban duoc bam sau khi chuan hoa CRLF -> LF (Windows checkout cua Quang co the dung CRLF).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FREEZE = "data/manifests/freeze_w11.json"
FROZEN = ["configs/tracker_bytetrack_e1.yaml", "configs/roi_w6.yaml", "configs/alert_e1.yaml", "configs/yolo11n_640.yaml",
          "scripts/pipeline/*.py", "scripts/pipeline/static/*", "scripts/alert/*.py",
          "data/splits/video_split_v1.csv", "data/manifests/test_manifest_v1.csv", "data/manifests/test_model_choice.json"]
DETECTOR = {"config": "C0", "runtime": "pytorch", "quantize": None, "conf": 0.1, "nms_iou": 0.5, "nms": "same_class (V2, ADR-0012)",
            "imgsz": 640, "batch": 1, "conf_op": 0.25}
ULTRALYTICS = "8.4.183"
TEXT = {".py", ".yaml", ".yml", ".csv", ".json", ".md", ".html", ".js", ".css", ".txt"}


def file_sha(p: Path) -> str:
    b = p.read_bytes()
    if p.suffix.lower() in TEXT:
        b = b.replace(b"\r\n", b"\n")
    return hashlib.sha256(b).hexdigest()


def frozen_files(root: Path = ROOT) -> list[Path]:
    out = []
    for pat in FROZEN:
        hits = sorted(p for p in root.glob(pat) if p.is_file() and "__pycache__" not in p.parts)
        if not hits:
            raise SystemExit(f"freeze: khong thay tep nao cho {pat}")
        out += hits
    return out


def snapshot(root: Path = ROOT) -> dict:
    choice = json.loads((root / "data/manifests/test_model_choice.json").read_text(encoding="utf-8"))
    return {"freeze": "w11", "plan": "docs/w11/W11_PLAN.md muc A",
            "model": {k: choice[k] for k in ("model", "experiment", "seed", "weights_sha256", "kaggle_kernel")},
            "detector": DETECTOR, "ultralytics": ULTRALYTICS,
            "files": {p.relative_to(root).as_posix(): file_sha(p) for p in frozen_files(root)}}


def check(root: Path = ROOT, freeze: Path | None = None) -> list[str]:
    """Danh sach khac biet giua repo hien tai va tep khoa (rong = dat)."""
    f = json.loads((freeze or root / FREEZE).read_text(encoding="utf-8"))
    now = snapshot(root)
    diff = []
    for k in ("model", "detector", "ultralytics"):
        if now[k] != f[k]:
            diff.append(f"{k}: {f[k]} -> {now[k]}")
    for p in sorted(set(f["files"]) | set(now["files"])):
        a, b = f["files"].get(p), now["files"].get(p)
        if a != b:
            diff.append(f"{p}: " + ("moi (chua khoa)" if a is None else "bi xoa" if b is None else f"{a[:12]} -> {b[:12]}"))
    return diff


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--write", action="store_true")
    g.add_argument("--check", action="store_true")
    ap.add_argument("--root", type=Path, default=ROOT, help="goc repo hoac thu muc tools tren Kaggle")
    a = ap.parse_args(argv)
    if a.write:
        s = snapshot(a.root)
        (a.root / FREEZE).write_text(json.dumps(s, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"freeze_w11: {len(s['files'])} tep, weights {s['model']['weights_sha256'][:12]}")
        return 0
    d = check(a.root)
    for x in d:
        print("FAIL", x)
    print("freeze_w11:", "PASS" if not d else f"FAIL ({len(d)} khac biet)")
    return 1 if d else 0


if __name__ == "__main__":
    sys.exit(main())
