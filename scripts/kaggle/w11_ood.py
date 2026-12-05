#!/usr/bin/env python3
"""E1 W11 Kaggle run 27 (#187): danh gia ngoai phan phoi (OOD) - docs/w11/W11_PLAN.md muc D. Chi bao cao, khong chon gi.

License: #188 (An 02/12, Quang 03/12) - UAVDB (du lieu nguon CC BY-NC-SA 4.0) va Anti-UAV300 RGB (du lieu khong ghi license)
`needs_review`, ca hai nguoi ghi nhan du cho danh gia nghien cuu noi bo khong thuong mai (ADR-0011 muc 6). Khong luu anh/video
vao Output: chi ghi images.csv (ID tep, kich thuoc), gt.csv.gz, preds.csv.gz (toa do hop), inventory va so tong hop.

Nguon:
- uavdb: Zenodo 10.5281/zenodo.14534940 (datasets.zip, md5 bfffc3a8...), split test. Nhan dang YOLO (lop cx cy w h chuan hoa)
  tim theo cau truc .../images/test/*.jpg <-> .../labels/test/*.txt; khong dung cau truc khac thi dung, ghi inventory.
- antiuav300: Google Drive chinh thuc trong README ZhaoJ9014/Anti-UAV (file id 1NPYaop35ocVTYWHOYQQHn8YHsM9jmLGr), split test,
  video RGB (ten chua "visible" hoac "rgb") + tep json cung thu muc co "exist", "gt_rect" (x, y, w, h); lay frame chia het cho 10.
Moi nguon chay doc lap: nguon nay loi (tai, cau truc) thi ghi FAILED kem ly do, nguon kia van chay.

Du doan: ultralytics predict tren anh goc (imgsz 640, letterbox), conf 0,001, NMS IoU 0,5, max_det 300, cung weights va tham
so cua tep khoa freeze_w11.json (giong luot b cua giao thuc test). Chi so: scripts/experiments/w11_ood_metrics.py.

    python w11_ood.py --tools <tools> --weights best.pt --out /kaggle/working --commit <sha> [--sources uavdb antiuav300]
Thu logic (khong tai): --uavdb-zip <zip> / --antiuav-zip <zip> tro toi zip co san.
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
import re
import shutil
import subprocess
import sys
import time
import zipfile
from pathlib import Path, PurePosixPath

LOG = logging.getLogger("w11_ood")
STRIDE = 10
UAVDB_URL = "https://zenodo.org/records/14534940/files/datasets.zip?download=1"
UAVDB_MD5 = "bfffc3a80cc43ff0d88c7cb28c75e978"
ANTIUAV_GDRIVE_ID = "1NPYaop35ocVTYWHOYQQHn8YHsM9jmLGr"
IMG_EXT = (".jpg", ".jpeg", ".png", ".bmp")
PRED = {"conf": 0.001, "iou": 0.5, "imgsz": 640, "max_det": 300}


def digest(p: Path, algo: str = "sha256") -> str:
    h = hashlib.new(algo)
    with p.open("rb") as fh:
        for c in iter(lambda: fh.read(1 << 22), b""):
            h.update(c)
    return h.hexdigest()


MANIFEST = "ANTIUAV300_SUBSET_MANIFEST.json"


class DirArchive:
    """Doc thu muc nhu ZipFile (namelist/read/open) - dung cho ban con Anti-UAV300 Quang tai tay roi dua len dataset Kaggle
    (Kaggle tu giai nen zip khi tai len)."""

    def __init__(self, root: Path):
        self.root = Path(root)
        self._names = sorted(p.relative_to(self.root).as_posix() for p in self.root.rglob("*") if p.is_file())

    def namelist(self) -> list[str]:
        return list(self._names)

    def read(self, name: str) -> bytes:
        return (self.root / name).read_bytes()

    def open(self, name: str):
        return (self.root / name).open("rb")

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def open_archive(p: Path):
    return DirArchive(p) if Path(p).is_dir() else zipfile.ZipFile(p)


def verify_subset(root: Path) -> dict:
    """Kiem ANTIUAV300_SUBSET_MANIFEST.json (scripts/dataset/antiuav_subset.py): moi tep dung SHA-256, khong thieu, khong thua."""
    man = json.loads((root / MANIFEST).read_text(encoding="utf-8"))
    want = {f["path"]: f["sha256"] for f in man["files"]}
    have = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file() and p.name != MANIFEST}
    if have != set(want):
        raise ValueError(f"ban con Anti-UAV300 lech manifest: thieu {sorted(set(want) - have)[:3]}, thua {sorted(have - set(want))[:3]}")
    bad = [k for k, v in want.items() if digest(root / k) != v]
    if bad:
        raise ValueError(f"SHA-256 lech manifest: {bad[:3]}")
    return man


def inventory(z: zipfile.ZipFile) -> dict:
    """Tom tat noi dung zip (khong anh): so tep theo duoi va theo 3 cap thu muc dau, 40 ten mau."""
    names = [n for n in z.namelist() if not n.endswith("/")]
    by_ext, by_dir = {}, {}
    for n in names:
        e = PurePosixPath(n).suffix.lower() or "(none)"; by_ext[e] = by_ext.get(e, 0) + 1
        d = "/".join(PurePosixPath(n).parts[:3][:-1]) if len(PurePosixPath(n).parts) > 1 else "."
        by_dir[d] = by_dir.get(d, 0) + 1
    return {"files": len(names), "by_ext": dict(sorted(by_ext.items())), "by_dir": dict(sorted(by_dir.items())[:200]),
            "sample": names[:20] + names[len(names) // 2:len(names) // 2 + 10] + names[-10:]}


SPLIT_NAMES = {"test": ("test", "testset", "test-dev", "test_dev"), "val": ("val", "valid", "validation", "valset")}


def is_test(parts: tuple) -> bool:
    return is_split(parts, "test")


def is_split(parts: tuple, split: str) -> bool:
    return any(p.lower() in SPLIT_NAMES[split] for p in parts)


def plan_uavdb(z: zipfile.ZipFile, split: str = "test") -> list[dict]:
    """Anh test va nhan YOLO cung ten. Hai cach xep (G5, inventory run 27): (a) .../images/test/<stem>.jpg <-> .../labels/test/<stem>.txt;
    (b) zip Zenodo v1.0.0 thuc te: datasets/test/<stem>.jpg va <stem>.txt cung thu muc. Nhom (video/camera) = tien to truoc dau "_"
    cuoi cua ten tep (vd. d4c6 = bo 4, camera 6) voi cach (b), thu muc con voi cach (a)."""
    names = set(z.namelist())
    items, missing = [], 0
    for n in sorted(names):
        p = PurePosixPath(n)
        if p.suffix.lower() not in IMG_EXT or not is_split(p.parts[:-1], split):
            continue
        low = [x.lower() for x in p.parts]
        if "images" in low:
            k = low.index("images")
            lab = str(PurePosixPath(*p.parts[:k], "labels", *p.parts[k + 1:-1], p.stem + ".txt"))
            group = "/".join(p.parts[k + 1:-1]) or split
        else:
            lab = str(p.with_suffix(".txt"))
            group = p.stem.rsplit("_", 1)[0] if "_" in p.stem else p.parent.name
        if lab not in names:
            missing += 1
            continue
        items.append({"image": n, "label": lab, "group": group})
    if not items:
        raise ValueError(f"khong thay anh {split} co tep nhan YOLO cung ten (images/{split} + labels/{split}, hoac cung thu muc) - xem inventory")
    if missing > 0.05 * (len(items) + missing):
        raise ValueError(f"{missing} anh {split} khong co tep nhan cung ten (> 5%)")
    return items


def parse_yolo(txt: str, w: int, h: int) -> list[tuple]:
    out = []
    for ln in txt.splitlines():
        v = ln.split()
        if not v:
            continue
        if len(v) != 5:
            raise ValueError(f"dong nhan YOLO khong hop le: {ln[:60]!r}")
        _, cx, cy, bw, bh = (float(x) for x in v)
        if not (0 <= cx <= 1 and 0 <= cy <= 1 and 0 < bw <= 1 and 0 < bh <= 1):
            raise ValueError(f"nhan khong chuan hoa 0-1: {ln[:60]!r}")
        out.append(((cx - bw / 2) * w, (cy - bh / 2) * h, bw * w, bh * h))
    return out


def plan_antiuav(z: zipfile.ZipFile) -> list[dict]:
    """Moi chuoi test: video RGB (ten chua visible/rgb) + json cung thu muc co exist, gt_rect."""
    by_dir: dict[str, list[str]] = {}
    for n in z.namelist():
        p = PurePosixPath(n)
        if not n.endswith("/") and is_test(p.parts[:-1]):
            by_dir.setdefault(str(p.parent), []).append(n)
    items = []
    for d, fs in sorted(by_dir.items()):
        vids = [f for f in fs if PurePosixPath(f).suffix.lower() in (".mp4", ".avi") and re.search(r"visible|rgb", PurePosixPath(f).stem, re.I)]
        jss = [f for f in fs if f.lower().endswith(".json") and re.search(r"visible|rgb", PurePosixPath(f).stem, re.I)]
        if len(vids) == 1 and len(jss) == 1:
            items.append({"video": vids[0], "label": jss[0], "group": PurePosixPath(d).name})
    if not items:
        raise ValueError("khong thay chuoi test co video visible/RGB + json (xem inventory)")
    return items


def _rect_ok(r) -> bool:
    try:
        return r is not None and len(r) == 4 and float(r[2]) > 0 and float(r[3]) > 0
    except (TypeError, ValueError):
        return False


def exist_value(e, where: str = "") -> int:
    """exist phai dung bang 0 hoac 1 (An review #194: int(1.5) = 1, int(0.5) = 0 se nuot loi). Chap nhan 0/1, 0.0/1.0;
    tu choi bool, so thap phan khac, chuoi, None."""
    if isinstance(e, bool) or not isinstance(e, (int, float)) or e not in (0, 1):
        raise ValueError(f"{where}: exist = {e!r} khong phai dung 0/1")
    return int(e)


def invalid_frames(js: dict) -> list[int]:
    """Frame exist = 1 ma gt_rect rong/khong hop le (G6: liet ke de loai, khong sua nhan)."""
    return [f for f, (e, r) in enumerate(zip(js.get("exist") or [], js.get("gt_rect") or [])) if exist_value(e, f"frame {f}") == 1 and not _rect_ok(r)]


def parse_antiuav(js: dict, seq: str = "", allow_invalid=frozenset()) -> list[tuple[int, tuple | None]]:
    """(exist, hop) tung frame. exist = 1 ma gt_rect rong/khong hop le la LOI (An review #193), tru dung cac frame trong
    allow_invalid (G6: liet ke trong ANTIUAV300_SUBSET_MANIFEST.json) -> (-1, None) = khong xac dinh, bi loai khoi danh gia
    (khong la GT, khong la mau exist = 0). Frame trong allow_invalid ma khong loi -> cung la LOI (manifest lech nhan)."""
    ex, rects = js.get("exist"), js.get("gt_rect")
    if ex is None or rects is None or len(ex) != len(rects):
        raise ValueError(f"{seq}: json khong co exist/gt_rect cung do dai")
    allow = set(allow_invalid)
    out, bad = [], []
    for f, (e, r) in enumerate(zip(ex, rects)):
        if not exist_value(e, f"{seq} frame {f}"):
            out.append((0, None))
            continue
        if not _rect_ok(r):
            if f in allow:
                out.append((-1, None))
            else:
                bad.append(f)
            continue
        out.append((1, tuple(float(x) for x in r)))
    if bad:
        raise ValueError(f"{seq}: {len(bad)} frame exist=1 nhung gt_rect rong/khong hop le, vd. frame {bad[:5]}")
    stray = sorted(allow - {f for f, (e, _) in enumerate(out) if e == -1})
    if stray:
        raise ValueError(f"{seq}: frame duoc phep loai {stray[:5]} khong phai frame loi (manifest lech nhan)")
    return out


class Writer:
    def __init__(self, d: Path):
        d.mkdir(parents=True, exist_ok=True)
        self.d = d
        self.fi = (d / "images.csv").open("w", newline="", encoding="utf-8"); self.wi = csv.writer(self.fi)
        self.fg = gzip.open(d / "gt.csv.gz", "wt", newline="", encoding="utf-8"); self.wg = csv.writer(self.fg)
        self.fp = gzip.open(d / "preds.csv.gz", "wt", newline="", encoding="utf-8"); self.wp = csv.writer(self.fp)
        self.wi.writerow(["image_id", "source", "group", "frame", "width", "height", "exist"])
        self.wg.writerow(["image_id", "x", "y", "w", "h"]); self.wp.writerow(["image_id", "cls", "conf", "x", "y", "w", "h"])
        self.n = 0

    def add(self, model, img, source: str, group: str, frame: int, exist: int, gts: list[tuple]):
        h, w = img.shape[:2]
        iid = f"{self.n:06d}"; self.n += 1
        self.wi.writerow([iid, source, group, frame, w, h, exist])
        for b in gts:
            self.wg.writerow([iid, *(f"{v:.2f}" for v in b)])
        b = model.predict(img, verbose=False, **PRED)[0].boxes.cpu().numpy()
        for (x1, y1, x2, y2), sc, c in zip(b.xyxy, b.conf, b.cls):
            self.wp.writerow([iid, int(c), f"{float(sc):.6f}", f"{x1:.2f}", f"{y1:.2f}", f"{x2 - x1:.2f}", f"{y2 - y1:.2f}"])

    def close(self):
        for f in (self.fi, self.fg, self.fp):
            f.close()


def acquire(src: str, a, work: Path) -> Path:
    if src == "uavdb":
        if a.uavdb_zip:
            return a.uavdb_zip
        z = work / "uavdb_datasets.zip"
        if not z.is_file():
            subprocess.run(["wget", "-q", "-O", str(z), UAVDB_URL], check=True, timeout=3 * 3600)
        if digest(z, "md5") != UAVDB_MD5:
            raise ValueError("md5 UAVDB khac Zenodo")
        return z
    if a.antiuav_zip:
        return a.antiuav_zip
    if a.antiuav_dir:                                   # ban con tai tay (W11_PLAN G4): kiem manifest truoc khi dung
        hits = sorted(Path(a.antiuav_dir).rglob(MANIFEST))
        if len(hits) != 1:
            raise ValueError(f"can dung 1 {MANIFEST} trong {a.antiuav_dir}, thay {len(hits)}")
        verify_subset(hits[0].parent)
        return hits[0].parent
    z = work / "anti_uav300.zip"
    if not z.is_file():
        subprocess.run([sys.executable, "-m", "gdown", "--id", ANTIUAV_GDRIVE_ID, "-O", str(z)], check=True, timeout=3 * 3600)
    return z


def run_source(src: str, a, model, root: Path, work: Path, max_items: int) -> dict:
    import cv2
    import numpy as np
    t0 = time.time()
    zpath = acquire(src, a, work)
    if zpath.is_dir():
        man = json.loads((zpath / MANIFEST).read_text(encoding="utf-8"))
        info = {"subset_dir": zpath.name, "subset_files": len(man["files"]), "source_zip": man["source"]["name"],
                "source_bytes": man["source"]["bytes"], "source_sha256": man["source"]["sha256"], "subset_manifest_sha256": digest(zpath / MANIFEST)}
    else:
        info = {"zip": zpath.name, "bytes": zpath.stat().st_size, "sha256": digest(zpath)}
    if src == "uavdb":
        info["md5"] = UAVDB_MD5
    d = root / src
    d.mkdir(parents=True, exist_ok=True)
    with open_archive(zpath) as z:
        (d / "inventory.json").write_text(json.dumps(inventory(z), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        items = plan_uavdb(z) if src == "uavdb" else plan_antiuav(z)
        if max_items:
            items = items[:max_items]
        wr = Writer(d)
        try:
            if src == "uavdb":
                for k, it in enumerate(items):
                    img = cv2.imdecode(np.frombuffer(z.read(it["image"]), np.uint8), cv2.IMREAD_COLOR)
                    if img is None:
                        raise ValueError(f"khong doc duoc {it['image']}")
                    g = parse_yolo(z.read(it["label"]).decode("utf-8"), img.shape[1], img.shape[0])
                    wr.add(model, img, it["image"], it["group"], 0, 1 if g else 0, g)
                    if k % 500 == 0:
                        LOG.info("[uavdb] %d/%d anh", k, len(items))
            else:
                tmp = work / "_vid"
                excl = {}
                if isinstance(z, DirArchive) and (z.root / MANIFEST).is_file():         # G6: chi loai dung frame da liet ke
                    excl = json.loads((z.root / MANIFEST).read_text(encoding="utf-8")).get("excluded_invalid_frames", {})
                n_excl = 0
                for k, it in enumerate(items):
                    lab = parse_antiuav(json.loads(z.read(it["label"]).decode("utf-8")), it["label"], frozenset(excl.get(it["label"], [])))
                    tmp.mkdir(exist_ok=True); vp = tmp / PurePosixPath(it["video"]).name
                    with z.open(it["video"]) as s, vp.open("wb") as t:
                        shutil.copyfileobj(s, t)
                    cap = cv2.VideoCapture(str(vp)); f = 0
                    while True:
                        ok, fr = cap.read()
                        if not ok:
                            break
                        if f % STRIDE == 0 and f < len(lab):
                            e, b = lab[f]
                            if e < 0:
                                n_excl += 1                                    # G6: frame nhan khong xac dinh
                            else:
                                wr.add(model, fr, it["video"], it["group"], f, e, [b] if b else [])
                        f += 1
                    cap.release(); vp.unlink()
                    if f < len(lab) - STRIDE:
                        LOG.warning("%s: giai ma %d frame < %d nhan", it["video"], f, len(lab))
                    LOG.info("[antiuav300] %d/%d chuoi, %d frame", k + 1, len(items), f)
                info["excluded_invalid_frames_listed"] = sum(len(v) for v in excl.values())
                info["excluded_invalid_frames_sampled"] = n_excl
        finally:
            wr.close()
    sys.path.insert(0, str(a.tools / "scripts/experiments"))
    import w11_ood_metrics as om  # noqa: E402
    m = om.evaluate(d)
    (d / "ood_metrics.json").write_text(json.dumps(m, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return {"status": "OK", "seconds": round(time.time() - t0, 1), "items": len(items), "images": m["images"], **info, **m["registered"]}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tools", type=Path, required=True)
    ap.add_argument("--weights", type=Path, required=True)
    ap.add_argument("--sources", nargs="+", choices=["uavdb", "antiuav300"], default=["uavdb", "antiuav300"])
    ap.add_argument("--uavdb-zip", type=Path, default=None)
    ap.add_argument("--antiuav-zip", type=Path, default=None)
    ap.add_argument("--antiuav-dir", type=Path, default=None, help="dataset Kaggle chua ban con test RGB + ANTIUAV300_SUBSET_MANIFEST.json")
    ap.add_argument("--max-items", type=int, default=0, help="chi de thu logic")
    ap.add_argument("--work", type=Path, default=Path("/tmp/e1_ood"), help="noi tai zip (khong nam trong Output)")
    ap.add_argument("--out", type=Path, default=Path("/kaggle/working"))
    ap.add_argument("--commit", default="UNKNOWN")
    ap.add_argument("--runner", choices=["manual", "github-actions"], default="manual")
    ap.add_argument("--device", default="0")
    a = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    sys.path.insert(0, str(a.tools / "scripts/experiments"))
    import w11_freeze  # noqa: E402
    root = a.out / ("w11_ood" if not a.max_items else "w11_ood_smoke")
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
    wsha = digest(a.weights)
    if wsha != choice["weights_sha256"]:
        raise SystemExit("weights khac test_model_choice.json")
    import torch
    import ultralytics
    from ultralytics import YOLO
    env = {"python": platform.python_version(), "torch": torch.__version__, "ultralytics": ultralytics.__version__,
           "gpu": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "cpu"}
    (root / "inputs.json").write_text(json.dumps({"plan": "docs/w11/W11_PLAN.md muc D", "license": "#188", "sources": a.sources,
                                                  "model": choice, "weights_sha256": wsha, "predict": PRED, "stride_antiuav": STRIDE,
                                                  "commit": a.commit, "runner": a.runner, "actions_run_id": os.environ.get("GITHUB_RUN_ID", ""),
                                                  "env": env}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    status["inputs"] = {"status": "OK"}; save()
    model = YOLO(str(a.weights))
    PRED["device"] = a.device
    rc = 0
    for src in a.sources:
        try:
            status[src] = run_source(src, a, model, root, a.work, a.max_items)
            LOG.info("%s: %s", src, json.dumps(status[src], ensure_ascii=False)[:400])
        except Exception as e:  # noqa: BLE001 - nguon doc lap: ghi ly do, chay nguon tiep theo
            status[src] = {"status": "FAILED", "error": f"{type(e).__name__}: {e}"[:600]}; rc = 1
            LOG.error("%s FAILED: %s", src, e)
        save()
    zp = a.out / f"{root.name}_evidence.zip"
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(root.rglob("*")):
            if p.is_file():
                if p.suffix.lower() in IMG_EXT + (".mp4", ".avi"):
                    raise SystemExit(f"Output co anh/video: {p}")
                z.write(p, p.relative_to(a.out))
    LOG.info("evidence %s (%.1f MB)", zp, zp.stat().st_size / 2**20)
    return rc


if __name__ == "__main__":
    sys.exit(main())
