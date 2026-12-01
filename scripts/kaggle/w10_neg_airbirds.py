#!/usr/bin/env python3
"""E1 W10 Kaggle run 23 (#157): do canh bao sai tren AirBirds `neg_eval` (docs/w10/neg_sources_v2_protocol.md muc 3, 3b).

Anh KHONG ghi xuong dia va KHONG nam trong dau ra (CC BY-NC-SA 4.0, khong phan phoi lai): moi anh duoc doc bang HTTP Range
tu images<k>.zip tai revision co dinh, giai nen trong bo nho, kiem CRC-32 voi muc luc zip, cat giua 5:4 (1350x1080, giong
crop cua w9_neg_fbdsv.VF) va resize 640x512 (bicubic, giong mac dinh scale cua ffmpeg), roi dua vao e1pipe C0 nhu video 5 fps.

Chi xu ly chuoi ca hai nguoi sang loc 'keep' (airbirds_keep_v*.csv, moi dot sang loc mot tep). So do chinh: chuoi >= 10 anh; do nhay: moi chuoi
>= 3 anh da sang loc. Moi mo hinh chay tren cung frame da giai ma.

    python w10_neg_airbirds.py --tools <tools> --model v1_s20261030=<best.pt>:<sha> [--model hn=...] --parts 0 1 2 3 \
        --out /kaggle/working --commit <sha>
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import logging
import shutil
import sys
import threading
import time
import urllib.error
import urllib.request
import zipfile
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

LOG = logging.getLogger("w10_neg_airbirds")
FPS = 5.0
W, H = 640, 512
BIRD_IOU = 0.3
UA = "e1-uav-thesis/1.0 (PTIT; research; w10_neg_airbirds.py)"


# ----------------------------------------------------------------------------- doc zip tu xa
class RemoteZip:
    """Doc tung muc cua mot tep zip tren Hugging Face bang HTTP Range. Giu URL CDN sau chuyen huong de khong goi
    huggingface.co cho moi anh; URL het han (403) thi lay lai."""

    def __init__(self, url: str, opener=None, tries: int = 6, sleep=time.sleep):
        self.url, self.opener, self.tries, self.sleep = url, opener or urllib.request.urlopen, tries, sleep
        self.cdn, self.lock = None, threading.Lock()

    def _get(self, u: str, rng: str):
        with self.opener(urllib.request.Request(u, headers={"Range": rng, "User-Agent": UA}), timeout=120) as r:
            if r.status != 206:
                raise ValueError(f"khong tra 206 (status {r.status})")
            return r.read(), r.geturl()

    def read_range(self, start: int, end: int | None) -> bytes:
        """Byte [start, end]; end=None: toi het tep."""
        rng = f"bytes={start}-" if end is None else f"bytes={start}-{end}"
        for k in range(self.tries):
            u = self.cdn or self.url
            try:
                data, final = self._get(u, rng)
                if self.cdn is None:
                    with self.lock:
                        self.cdn = final
                return data
            except urllib.error.HTTPError as e:
                if e.code in (401, 403, 410) and self.cdn is not None:      # URL CDN het han -> quay lai huggingface.co
                    with self.lock:
                        self.cdn = None
                    continue
                if e.code not in (429, 500, 502, 503, 504) or k == self.tries - 1:
                    raise
                wait = float(e.headers.get("Retry-After") or 3 * 2 ** k)
            except (urllib.error.URLError, TimeoutError, ConnectionError):
                if k == self.tries - 1:
                    raise
                wait = 3 * 2 ** k
            LOG.warning("Range %s loi, thu lai sau %.0f s", rng, wait)
            self.sleep(wait)
        raise RuntimeError("het so lan thu")

    def entry(self, e: dict) -> bytes:
        """e: name, offset, csize, method, crc32 (hex) tu chi muc. Tra ve byte da giai nen, da kiem CRC-32."""
        raw = self.read_range(e["offset"], e["offset"] + 30 + len(e["name"].encode()) + 1024 + e["csize"] - 1)
        if raw[:4] != b"PK\x03\x04":
            raise ValueError(f"{e['name']}: khong phai local header")
        s = 30 + int.from_bytes(raw[26:28], "little") + int.from_bytes(raw[28:30], "little")
        data = raw[s:s + e["csize"]]
        if len(data) != e["csize"]:
            raise ValueError(f"{e['name']}: doc thieu {len(data)}/{e['csize']} byte")
        out = data if e["method"] == 0 else zlib.decompressobj(-15).decompress(data)
        if f"{zlib.crc32(out) & 0xFFFFFFFF:08x}" != e["crc32"]:
            raise ValueError(f"{e['name']}: CRC-32 khac muc luc zip")
        return out


# ----------------------------------------------------------------------------- anh, nhan
def mask_osd(im: np.ndarray, rect: tuple[int, int, int, int] | None) -> np.ndarray:
    """Xoa chu OSD cua camera (ngay gio, ten camera in chim tren anh) trong vung rect = (x1, y1, x2, y2) tren anh goc:
    to bang hang pixel ngay duoi vung (bau troi), khong de lai mep den. Sai lech 6.3 cua giao thuc, chi cho AirBirds."""
    if rect is None:
        return im
    x1, y1, x2, y2 = rect
    im = im.copy()
    im[y1:y2, x1:x2] = im[y2:y2 + 1, x1:x2]
    return im


def to_frame(png: bytes, osd: tuple[int, int, int, int] | None = None) -> np.ndarray:
    import cv2
    im = cv2.imdecode(np.frombuffer(png, np.uint8), cv2.IMREAD_COLOR)
    if im is None:
        raise ValueError("khong giai ma duoc PNG")
    return crop_resize(mask_osd(im, osd))


def crop_box(w: int, h: int) -> tuple[int, int, int, int]:
    """Cat giua ti le 5:4 (giong crop='min(iw,ih*5/4)':'min(ih,iw*4/5)' cua ffmpeg)."""
    cw, ch = min(w, int(h * 5 / 4)), min(h, int(w * 4 / 5))
    return (w - cw) // 2, (h - ch) // 2, cw, ch


def crop_resize(im: np.ndarray) -> np.ndarray:
    import cv2
    x, y, cw, ch = crop_box(im.shape[1], im.shape[0])
    return cv2.resize(im[y:y + ch, x:x + cw], (W, H), interpolation=cv2.INTER_CUBIC)


def yolo_to_frame(lines: str, src_w: int = 1920, src_h: int = 1080) -> tuple[list[tuple], int]:
    """Nhan YOLO (chuan hoa tren anh goc) -> hop (x, y, w, h) tren frame 640x512 sau crop; tra (hop trong khung, tong hop)."""
    x0, y0, cw, ch = crop_box(src_w, src_h)
    sx, sy = W / cw, H / ch
    out, n = [], 0
    for ln in lines.split("\n"):
        p = ln.split()
        if len(p) < 5:
            continue
        n += 1
        cx, cy, bw, bh = (float(v) for v in p[1:5])
        x1, y1 = (cx - bw / 2) * src_w - x0, (cy - bh / 2) * src_h - y0
        x2, y2 = x1 + bw * src_w, y1 + bh * src_h
        x1, y1, x2, y2 = max(x1, 0), max(y1, 0), min(x2, cw), min(y2, ch)
        if x2 > x1 and y2 > y1:
            out.append((x1 * sx, y1 * sy, (x2 - x1) * sx, (y2 - y1) * sy))
    return out, n


def iou(a, b) -> float:
    ix = max(0.0, min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0])); iy = max(0.0, min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1]))
    u = a[2] * a[3] + b[2] * b[3] - ix * iy
    return ix * iy / u if u > 0 else 0.0


def drones_with_bird_center(birds: list[tuple], drones: list[tuple]) -> int:
    """(Tham do) so hop Drone chua tam cua it nhat mot hop chim co nhan. Chim AirBirds rat nho (< 10 px) nen IoU voi hop
    detection thuong < 0,3 du la cung mot con chim; dem nay bo sung cho chi so IoU >= 0,3 da dang ky."""
    k = 0
    for dx, dy, dw, dh in drones:
        if any(dx <= bx + bw / 2 <= dx + dw and dy <= by + bh / 2 <= dy + dh for bx, by, bw, bh in birds):
            k += 1
    return k


def birds_called_drone(birds: list[tuple], drones: list[tuple]) -> int:
    """So hop chim co nhan duoc ghep voi mot detection Drone (conf >= 0,25) IoU >= 0,3; ghep tham lam, moi hop mot lan."""
    used, k = set(), 0
    for b in birds:
        best, bj = BIRD_IOU, None
        for j, d in enumerate(drones):
            if j not in used and iou(b, d) >= best:
                best, bj = iou(b, d), j
        if bj is not None:
            used.add(bj); k += 1
    return k


# ----------------------------------------------------------------------------- chinh
def rcsv(p: Path) -> list[dict]:
    with p.open(encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def load_plan(tools: Path, parts: list[int], max_chains: int = 0) -> tuple[list[dict], dict]:
    d = tools / "data/manifests/airbirds"
    info = json.loads((d / "airbirds_index_v1.json").read_text(encoding="utf-8"))
    keep: dict[str, dict] = {}
    files = sorted(d.glob("airbirds_keep_v*.csv"))               # v1: phan 0-3, v2: phan 4 (muc 3c, 3d) - moi dot sang loc mot tep
    if not files:
        raise SystemExit("chua co airbirds_keep_v*.csv (gop sang loc hai nguoi)")
    for f in files:
        for r in rcsv(f):
            if r["chain_id"] in keep:
                raise SystemExit(f"{r['chain_id']} co trong hai tep keep")
            keep[r["chain_id"]] = r
    chains = {r["chain_id"]: r for r in rcsv(d / "airbirds_chains_v1.csv") if int(r["part"]) in parts}
    imgs: dict[str, list[dict]] = {}
    for r in rcsv(d / "airbirds_images_v1.csv"):
        if r["chain_id"] in chains:
            imgs.setdefault(r["chain_id"], []).append({"name": r["name"], "seq": int(r["seq"]), "offset": int(r["offset"]),
                                                      "csize": int(r["csize"]), "method": int(r["method"]), "crc32": r["crc32"]})
    plan = []
    for cid in sorted(chains, key=lambda c: (int(chains[c]["part"]), c)):
        k = keep.get(cid)
        if not k or k["keep"] != "True":
            continue
        es = sorted(imgs[cid], key=lambda e: e["seq"])
        if len(es) != int(chains[cid]["n_images"]):
            raise SystemExit(f"{cid}: chi muc co {len(es)} anh, chuoi ghi {chains[cid]['n_images']}")
        plan.append({"chain_id": cid, "part": int(chains[cid]["part"]), "main": chains[cid]["main"] == "True", "images": es})
    if max_chains:
        plan = plan[:max_chains]
    return plan, info


def labels_for_part(rz: RemoteZip) -> dict[str, str]:
    """Tai ca labels<k>.zip (nho) vao bo nho; stem -> noi dung txt."""
    data = rz.read_range(0, None)
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        return {Path(n).stem: z.read(n).decode("utf-8", "replace") for n in z.namelist() if n.endswith(".txt")}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tools", type=Path, required=True)
    ap.add_argument("--model", action="append", required=True, help="ten=duong_dan_best.pt:sha256 (lap lai cho nhieu mo hinh)")
    ap.add_argument("--parts", type=int, nargs="+", required=True)
    ap.add_argument("--threads", type=int, default=8)
    ap.add_argument("--max-chains", type=int, default=0, help="chi de thu")
    ap.add_argument("--device", default="0")
    ap.add_argument("--out", type=Path, default=Path("/kaggle/working"))
    ap.add_argument("--tag", default="w10_neg_airbirds")
    ap.add_argument("--commit", default="UNKNOWN")
    ap.add_argument("--runner", choices=["manual", "github-actions"], default="manual")
    ap.add_argument("--mask-osd", default="", help="x1,y1,x2,y2 tren anh goc: xoa chu OSD camera (sai lech 6.3); de trong = khong xoa")
    a = ap.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", datefmt="%H:%M:%S", stream=sys.stdout, force=True)
    if a.parts != list(range(len(a.parts))):
        raise SystemExit("--parts phai la 0, 1, 2, ... (muc 3: theo thu tu)")
    osd = tuple(int(v) for v in a.mask_osd.split(",")) if a.mask_osd else None
    if osd is not None and (len(osd) != 4 or not (0 <= osd[0] < osd[2] and 0 <= osd[1] < osd[3])):
        raise SystemExit("--mask-osd can x1,y1,x2,y2 voi x1 < x2, y1 < y2")
    ev = a.out / a.tag
    if ev.exists():
        raise SystemExit(f"{ev} da ton tai")
    ev.mkdir(parents=True)
    status: dict[str, dict] = {}

    def save_status():
        (ev / "stage_status.json").write_text(json.dumps(status, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    for sub in ("scripts/pipeline", "scripts/alert", "scripts/kaggle"):
        sys.path.insert(0, str(a.tools / sub))
    import alert_engine as ae  # noqa: E402
    import e1pipe  # noqa: E402
    import evaluate_alerts as ea  # noqa: E402
    import yaml  # noqa: E402
    from w9_neg_fbdsv import sha256  # noqa: E402
    models = []
    for m in a.model:
        name, rest = m.split("=", 1); path, sha = rest.rsplit(":", 1)
        if sha256(Path(path)) != sha:
            raise SystemExit(f"{name}: SHA-256 weights khac")
        models.append({"name": name, "path": path, "sha": sha})
    plan, info = load_plan(a.tools, a.parts, a.max_chains)
    parts_info = {p["part"]: p for p in info["parts"]}
    missing = [p for p in a.parts if p not in parts_info]
    if missing:
        raise SystemExit(f"chi muc chua co phan {missing}")
    status["inputs"] = {"status": "OK", "chains": len(plan), "images": sum(len(c["images"]) for c in plan),
                        "chains_main": sum(c["main"] for c in plan), "models": [m["name"] for m in models], "revision": info["revision"]}
    (ev / "inputs.json").write_text(json.dumps({**status["inputs"], "parts": a.parts, "commit": a.commit, "runner": a.runner,
                                                "models": models, "mask_osd": osd, "index": {k: v for k, v in info.items() if k != "parts"},
                                                "parts_info": [parts_info[p] for p in a.parts]}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    save_status()

    cfg_tr = yaml.safe_load((a.tools / "configs/tracker_bytetrack_e1.yaml").read_text(encoding="utf-8"))
    rois = yaml.safe_load((a.tools / "configs/roi_w6.yaml").read_text(encoding="utf-8"))
    poly = next(x["polygon"] for x in rois["rois"] if x["name"] == rois["primary"])
    acfg = yaml.safe_load((a.tools / "configs/alert_e1.yaml").read_text(encoding="utf-8"))
    from ultralytics.utils import IterableSimpleNamespace
    dets = {m["name"]: e1pipe.UltralyticsDetector(m["path"], conf=0.1, iou=0.5, imgsz=640, device=a.device) for m in models}
    sink_dir = Path("/tmp") / f"{a.tag}_sink"
    shutil.rmtree(sink_dir, ignore_errors=True)
    sinks = {m["name"]: e1pipe.Sink(sink_dir / m["name"], f"{a.tag}_{m['name']}", a.commit, m["sha"], {"config": "C0", "source": "airbirds"},
                                    a.device, "airbirds neg_eval", save_csv=True) for m in models}
    rows: list[dict] = []
    drone_rows: list[dict] = []
    t0, n_img = time.time(), 0
    pool = ThreadPoolExecutor(a.threads)
    try:
        for part in a.parts:
            pc = [c for c in plan if c["part"] == part]
            if not pc:
                continue
            base = f"https://huggingface.co/datasets/{info['repo']}/resolve/{info['revision']}"
            rz = RemoteZip(f"{base}/images{part}.zip")
            lz = RemoteZip(f"{base}/labels{part}.zip")
            labels = labels_for_part(lz)
            status.setdefault("labels", {})[str(part)] = {"files": len(labels), "empty": sum(1 for t in labels.values() if not t.strip())}
            for ci, c in enumerate(pc, 1):
                frames = list(pool.map(lambda e: to_frame(rz.entry(e), osd), c["images"]))          # giu thu tu; chi trong bo nho
                birds = [yolo_to_frame(labels.get(Path(e["name"]).stem, "")) for e in c["images"]]
                n_img += len(frames)
                for m in models:
                    sk = sinks[m["name"]]
                    s = e1pipe.run_source(iter(frames), c["chain_id"], "Negative", FPS, W, H, len(frames), dets[m["name"]],
                                          e1pipe.make_tracker(IterableSimpleNamespace(**cfg_tr)), sk, poly, acfg, rois["primary"], m["sha"])
                    if s["frames"] != len(frames):
                        raise RuntimeError(f"{c['chain_id']}: {s['frames']} != {len(frames)}")
                    dd = [d for d in sk.dets if d["cls"] == acfg["drone_class"] and d["conf"] >= acfg["conf_min"]]
                    r0 = ae.r0_alerts(sk.dets, s["frames"], FPS, poly, W, H, acfg)
                    byf: dict[int, list[tuple]] = {}
                    for d in dd:
                        byf.setdefault(d["frame"], []).append((d["x"], d["y"], d["w"], d["h"]))
                    called = sum(birds_called_drone(b[0], byf.get(f, [])) for f, b in enumerate(birds))
                    with_bird = sum(drones_with_bird_center(b[0], byf.get(f, [])) for f, b in enumerate(birds))
                    in_roi = {d["frame"] for d in dd if ae.box_in_roi((d["x"], d["y"], d["w"], d["h"]), poly, W, H, "center")}
                    for d in sk.dets:                                 # toa do hop Drone (khong anh) de phan tich lai ngoai Kaggle
                        if d["cls"] == acfg["drone_class"]:
                            drone_rows.append({"model": m["name"], "chain_id": c["chain_id"], "frame": d["frame"], "conf": d["conf"],
                                               "x": d["x"], "y": d["y"], "w": d["w"], "h": d["h"]})
                    # canh bao con mo luc het chuoi (chot tai EOF): last_in >= n - 1 - timeout (chua du timeout de dong)
                    ends = [e for (e,) in sk.db.execute("SELECT end_frame FROM events WHERE run_id=? AND source_id=?", (sk.run_id, c["chain_id"]))]
                    if len(ends) != s["events"]:
                        raise RuntimeError(f"{c['chain_id']}: kho su kien {len(ends)} != {s['events']}")
                    eof = sum(1 for e in ends if e >= s["frames"] - 1 - ae.frames(acfg["end_timeout_s"], FPS))
                    rows.append({"model": m["name"], "chain_id": c["chain_id"], "part": part, "main": c["main"], "frames": s["frames"],
                                 "seconds": round(s["frames"] / FPS, 3), "r1_false_alerts": s["events"], "r1_closed_at_eof": eof,
                                 "r0_false_alerts": len(r0), "frames_drone_det_conf025": len({d["frame"] for d in dd}),
                                 "bird_boxes_labeled": sum(b[1] for b in birds), "bird_boxes_in_crop": sum(len(b[0]) for b in birds),
                                 "bird_boxes_called_drone_iou03": called, "frames_drone_det_conf025_in_roi": len(in_roi),
                                 "drone_boxes_conf025": len(dd), "drone_boxes_with_bird_center": with_bird})
                del frames
                if ci % 20 == 0 or ci == len(pc):
                    LOG.info("phan %d: %d/%d chuoi, %d anh, %.0f s", part, ci, len(pc), n_img, time.time() - t0)
        status["measure"] = {"status": "OK", "chains": len(plan), "images": n_img, "seconds": round(time.time() - t0, 1)}
    except Exception as ex:  # noqa: BLE001 - ghi loi, dung
        status["measure"] = {"status": "FAILED", "error": f"{type(ex).__name__}: {str(ex)[:800]}", "images_done": n_img}
        save_status()
        return 1
    finally:
        pool.shutdown()
        for sk in sinks.values():
            sk.close()
        shutil.rmtree(sink_dir, ignore_errors=True)
    with (ev / "per_chain.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    import gzip
    with gzip.open(ev / "drone_dets.csv.gz", "wt", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["model", "chain_id", "frame", "conf", "x", "y", "w", "h"]); w.writeheader(); w.writerows(drone_rows)
    summ = {"source": "airbirds", "split": "neg_eval", "config": "C0", "fps": FPS, "revision": info["revision"], "parts": a.parts,
            "normalization": "crop giua 5:4 (1350x1080), resize 640x512 bicubic, 5 fps", "mask_osd": osd, "models": {}}
    for m in models:
        mine = [r for r in rows if r["model"] == m["name"]]
        p0 = [r for r in mine if r["part"] == 0]
        summ["models"][m["name"]] = {"weights_sha256": m["sha"], "main_ge10": block([r for r in mine if r["main"]], ea),
                                     "sens_part0_ge10": block([r for r in p0 if r["main"]], ea),     # do nhay (muc 3c): cung phan 0
                                     "sens_part0_ge3": block(p0, ea)}
    (ev / "neg_summary.json").write_text(json.dumps(summ, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    status["summary"] = {"status": "OK", **{k: v["main_ge10"]["minutes"] for k, v in summ["models"].items()}}
    save_status()
    z = a.out / f"{a.tag}_evidence.zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(ev.rglob("*")):
            zf.write(p, p.relative_to(a.out))
    LOG.info("%s", json.dumps({k: {kk: v["main_ge10"][kk] for kk in ("chains", "minutes", "R1", "R0")} for k, v in summ["models"].items()}, ensure_ascii=False))
    return 0


def block(rows: list[dict], ea) -> dict:
    hours = sum(r["seconds"] for r in rows) / 3600
    nfr = sum(r["frames"] for r in rows)

    def rate(k):
        return {"false_alerts": k, "per_hour": round(k / hours, 2) if hours else None,
                "per_hour_upper95": round(ea.poisson_upper(k) / hours, 2) if hours else None}
    k1, k0 = sum(r["r1_false_alerts"] for r in rows), sum(r["r0_false_alerts"] for r in rows)
    bl = sum(r["bird_boxes_in_crop"] for r in rows); bc = sum(r["bird_boxes_called_drone_iou03"] for r in rows)
    fr = sum(r.get("frames_drone_det_conf025_in_roi", 0) for r in rows); nb_ = sum(r.get("drone_boxes_conf025", 0) for r in rows)
    wb = sum(r.get("drone_boxes_with_bird_center", 0) for r in rows)
    return {"chains": len(rows), "frames": nfr, "minutes": round(hours * 60, 2),
            "R1": {**rate(k1), "chains_with_false_alert": sum(1 for r in rows if r["r1_false_alerts"]),
                   "closed_at_eof": sum(r["r1_closed_at_eof"] for r in rows)},
            "R0": {**rate(k0), "chains_with_false_alert": sum(1 for r in rows if r["r0_false_alerts"])},
            "frames_drone_det_conf025": sum(r["frames_drone_det_conf025"] for r in rows),
            "frac_frames_drone_det": round(sum(r["frames_drone_det_conf025"] for r in rows) / nfr, 5) if nfr else None,
            "bird_boxes_labeled": sum(r["bird_boxes_labeled"] for r in rows), "bird_boxes_in_crop": bl,
            "bird_boxes_called_drone_iou03": bc, "frac_bird_boxes_called_drone": round(bc / bl, 5) if bl else None,
            "exploratory": {"frac_frames_drone_det_in_roi": round(fr / nfr, 5) if nfr else None, "drone_boxes_conf025": nb_,
                            "drone_boxes_with_bird_center": wb, "frac_drone_boxes_with_bird_center": round(wb / nb_, 5) if nb_ else None}}


if __name__ == "__main__":
    sys.exit(main())
