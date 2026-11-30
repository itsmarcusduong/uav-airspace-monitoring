#!/usr/bin/env python3
"""E1 W10 Kaggle (#157): tai, kiem, chuan hoa clip am tinh cong khai (Wikimedia Commons) va do canh bao sai tren neg_eval.

Giao thuc: docs/w9/neg_screening_protocol.md muc 4, docs/w10/neg_sources_v2_protocol.md muc 2; ADR-0011 muc 7, ADR-0018.
- Dau vao: manifest da gop hai nguoi sang loc (`commons_manifest.py --finalize`), vd. data/manifests/neg_commons_v1.csv.
  Chi lay dong co `split` = --split (mac dinh neg_eval). neg_train KHONG xu ly o day: khung hinh neg_train chi duoc tao
  ben trong job huan luyen hard negative, de video/frame khong roi khoi phien Kaggle.
- Tai tung tep theo cot `url` (User-Agent rieng, cach nhau >= 1 giay, thu lai khi loi mang/429), kiem SHA-1 voi cot
  `sha1` cua Commons, tinh SHA-256 ghi vao per_clip.csv.
- Chuan hoa giong FBD-SV (W9_PLAN muc D): cat giua 5:4, 640x512, 30 fps, H.264. Video chi nam trong /tmp cua phien.
- e1pipe cau hinh C0 (luat C W9) + R0/R1 nhu run 19b3. Bao rieng nguon; moi canh bao la canh bao sai.

    python w10_neg_public.py --manifest <tools>/data/manifests/neg_commons_v1.csv --source wikimedia_commons \
        --tools <tools> --weights best.pt --weights-sha <sha> --out /kaggle/working --commit <sha>
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import logging
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import w9_neg_fbdsv as fb  # noqa: E402  (sha256, probe, normalize_cmd, progress, VF, CMD_TIMEOUT_S)

LOG = logging.getLogger("w10_neg_public")
UA = "E1-UAV-thesis-negative-set/1.0 (PTIT student project; contact via GitHub itsmarcusduong/uav-airspace-monitoring)"
MIN_INTERVAL, MAX_TRIES = 1.0, 8
MAX_BACKOFF = 300.0                                  # 429 tu upload.wikimedia.org: doi lau hon (toi 5 phut), theo Retry-After
PROGRESS_EVERY = 10


def sha1(p: Path) -> str:
    h = hashlib.sha1()
    with p.open("rb") as fh:
        for c in iter(lambda: fh.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def read_manifest(paths: list[Path], split: str) -> list[dict]:
    """Dong cua cac manifest co split dung, sap theo title (tat dinh); bao loi neu trung title hoac thieu cot."""
    rows, seen = [], set()
    for p in paths:
        with p.open(encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                for k in ("title", "url", "sha1", "split", "duration_s"):
                    if k not in r:
                        raise SystemExit(f"{p.name}: thieu cot {k} (can manifest da --finalize)")
                if r["split"] != split:
                    continue
                if r["title"] in seen:
                    raise SystemExit(f"title trung giua cac manifest: {r['title']}")
                seen.add(r["title"]); rows.append({**r, "_manifest": p.name})
    if not rows:
        raise SystemExit(f"khong co dong nao split={split}")
    return sorted(rows, key=lambda r: r["title"])


def download(url: str, dst: Path, opener=urllib.request.urlopen, sleep=time.sleep, _last=[0.0]) -> None:
    """Tai mot tep, cach lan truoc >= MIN_INTERVAL giay; thu lai khi 429/5xx/loi mang (10, 20, ... toi da 300 giay, hoac Retry-After)."""
    for attempt in range(MAX_TRIES):
        wait = MIN_INTERVAL - (time.monotonic() - _last[0])
        if wait > 0:
            sleep(wait)
        _last[0] = time.monotonic()
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with opener(req, timeout=120) as r, dst.open("wb") as fh:
                shutil.copyfileobj(r, fh, 1 << 20)
            return
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or attempt == MAX_TRIES - 1:
                raise
            ra = (e.headers or {}).get("Retry-After") if e.headers is not None else None
            delay = min(MAX_BACKOFF, max(float(ra) if ra and str(ra).isdigit() else 0.0, 10.0 * 2 ** attempt))
        except (urllib.error.URLError, ConnectionError, TimeoutError):
            if attempt == MAX_TRIES - 1:
                raise
            delay = min(MAX_BACKOFF, 10.0 * 2 ** attempt)
        LOG.warning("%s: loi tai, doi %.0f s roi thu lai (%d/%d)", url.rsplit("/", 1)[-1], delay, attempt + 1, MAX_TRIES - 1)
        sleep(delay)


def clip_key(title: str) -> str:
    return hashlib.sha256(title.encode("utf-8")).hexdigest()[:16]


def prepare(r: dict, work: Path, opener=urllib.request.urlopen, sleep=time.sleep, local: Path | None = None) -> dict:
    """(Ban sao cuc bo <local>/<key>.src neu co, khong thi tai) -> kiem SHA-1 -> SHA-256 -> chuan hoa -> probe.
    Tep goc vua tai xoa ngay sau khi chuan hoa; ban sao cuc bo (dataset Kaggle chi doc) giu nguyen."""
    key = clip_key(r["title"])
    dst = work / f"{key}.mp4"
    cached = local / f"{key}.src" if local else None
    if cached is not None and cached.is_file():
        src, downloaded = cached, False
    else:
        src, downloaded = work / f"{key}.src", True
        download(r["url"], src, opener, sleep)
    got = sha1(src)
    if r["sha1"] and got != r["sha1"]:
        raise ValueError(f"{r['title']}: SHA-1 {got} khac manifest {r['sha1']} (tep tren Commons da doi?)")
    s256 = fb.sha256(src)
    subprocess.run(fb.normalize_cmd(src, dst), check=True, timeout=fb.CMD_TIMEOUT_S * 4)
    ps, pd = fb.probe(src), fb.probe(dst)
    if downloaded:
        src.unlink()
    if (pd["width"], pd["height"]) != (640, 512) or abs(pd["fps"] - 30.0) > 0.01 or pd["frames"] < 1:
        raise ValueError(f"{r['title']}: chuan hoa sai {pd}")
    return {"title": r["title"], "key": key, "manifest": r["_manifest"], "sha256": s256, "src": ps, "out": pd, "path": dst,
            "from_local": not downloaded}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--manifest", type=Path, nargs="+", required=True)
    ap.add_argument("--split", default="neg_eval", choices=["neg_eval"])
    ap.add_argument("--source", default="wikimedia_commons")
    ap.add_argument("--tools", type=Path, required=True)
    ap.add_argument("--weights", type=Path, required=True)
    ap.add_argument("--weights-sha", required=True)
    ap.add_argument("--model-tag", default="v1_s20261030", help="ten mo hinh trong bao cao (W10: v1 va cac seed -hn)")
    ap.add_argument("--device", default="0")
    ap.add_argument("--max-clips", type=int, default=0, help="chi de kiem thu")
    ap.add_argument("--local-dir", type=Path, default=None, help="ban sao tep goc Commons (<key>.src, dataset e1-commons-neg); thieu tep thi tai")
    ap.add_argument("--work", type=Path, default=Path("/tmp/e1_neg_public"))
    ap.add_argument("--out", type=Path, default=Path("/kaggle/working"))
    ap.add_argument("--commit", default="UNKNOWN")
    ap.add_argument("--runner", choices=["manual", "github-actions"], default="manual")
    ap.add_argument("--tag", default="w10_neg_commons")
    ap.add_argument("--overwrite", action="store_true")
    a = ap.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", datefmt="%H:%M:%S", stream=sys.stdout, force=True)
    ev = a.out / a.tag
    if ev.exists():
        if not a.overwrite:
            raise SystemExit(f"{ev} da ton tai; dung --overwrite neu chac chan")
        shutil.rmtree(ev)
    ev.mkdir(parents=True)
    status: dict[str, dict] = {}

    def save_status():
        (ev / "stage_status.json").write_text(json.dumps(status, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise SystemExit("can ffmpeg/ffprobe")
    if fb.sha256(a.weights) != a.weights_sha:
        raise SystemExit("SHA-256 weights khac ky vong")
    man = read_manifest(a.manifest, a.split)
    if a.max_clips:
        man = man[: a.max_clips]
    status["inputs"] = {"status": "OK", "clips": len(man), "minutes_manifest": round(sum(float(r["duration_s"]) for r in man) / 60, 2),
                        "manifests": {p.name: fb.sha256(p) for p in a.manifest}}
    save_status()
    # ------------------------------------------------------------------ tai + chuan hoa (tuan tu: lich su voi may chu Commons)
    shutil.rmtree(a.work, ignore_errors=True)
    a.work.mkdir(parents=True)
    clips, t0 = [], time.time()
    for i, r in enumerate(man, 1):
        try:
            clips.append(prepare(r, a.work, local=a.local_dir))
        except (ValueError, subprocess.SubprocessError, urllib.error.URLError) as e:
            status["prepare"] = {"status": "FAIL", "clip": r["title"], "error": str(e)[:500], "done": len(clips)}
            save_status()
            raise SystemExit(f"{r['title']}: {e}")
        if i % PROGRESS_EVERY == 0 or i == len(man):
            fb.progress("prepare", i, len(man), t0, sum(c["out"]["frames"] for c in clips))
    status["prepare"] = {"status": "OK", "clips": len(clips), "seconds": round(time.time() - t0, 1),
                         "from_local": sum(1 for c in clips if c.get("from_local")),
                         "source_sizes": sorted({f"{c['src']['width']}x{c['src']['height']}@{c['src']['fps']}" for c in clips})}
    save_status()
    # ------------------------------------------------------------------ e1pipe C0 (giong run 19b3)
    for sub in ("scripts/pipeline", "scripts/alert"):
        sys.path.insert(0, str(a.tools / sub))
    import alert_engine as ae  # noqa: E402
    import e1pipe  # noqa: E402
    import evaluate_alerts as ea  # noqa: E402
    import torch
    import ultralytics
    import yaml
    from ultralytics.utils import IterableSimpleNamespace
    cfg_tr = yaml.safe_load((a.tools / "configs/tracker_bytetrack_e1.yaml").read_text(encoding="utf-8"))
    rois = yaml.safe_load((a.tools / "configs/roi_w6.yaml").read_text(encoding="utf-8"))
    poly = next(x["polygon"] for x in rois["rois"] if x["name"] == rois["primary"])
    acfg = yaml.safe_load((a.tools / "configs/alert_e1.yaml").read_text(encoding="utf-8"))
    env = {"torch": torch.__version__, "ultralytics": ultralytics.__version__, "gpu": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "",
           "commit": a.commit, "runner": a.runner, "ffmpeg_vf": fb.VF, "model_tag": a.model_tag, "weights_sha256": a.weights_sha}
    (ev / "env.json").write_text(json.dumps(env, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    det = e1pipe.UltralyticsDetector(str(a.weights), conf=0.1, iou=0.5, imgsz=640, device=a.device)
    sink_dir = a.work.parent / f"{a.tag}_sink"
    shutil.rmtree(sink_dir, ignore_errors=True)
    sink = e1pipe.Sink(sink_dir, a.tag, a.commit, a.weights_sha, {"config": "C0", "source": a.source}, a.device, f"{a.source} {a.split}", save_csv=True)
    rows, t1, nf = [], time.time(), 0
    for i, c in enumerate(clips, 1):
        o = c["out"]
        s = e1pipe.run_source(e1pipe.read_frames(c["path"]), c["key"], "Negative", 30.0, 640, 512, o["frames"], det,
                              e1pipe.make_tracker(IterableSimpleNamespace(**cfg_tr)), sink, poly, acfg, rois["primary"], a.weights_sha)
        dets, tracks = sink.dets, sink.tracks
        r0 = ae.r0_alerts(dets, s["frames"], 30.0, poly, 640, 512, acfg)
        drone_frames = len({d["frame"] for d in dets if d["cls"] == acfg["drone_class"] and d["conf"] >= acfg["conf_min"]})
        cls_tracks: dict[int, list[int]] = {}
        for t in tracks:
            cls_tracks.setdefault(t["id"], []).append(t["cls"])
        rows.append({"title": c["title"], "key": c["key"], "manifest": c["manifest"], "sha256": c["sha256"], "frames": s["frames"],
                     "seconds": round(s["frames"] / 30.0, 3), "r1_false_alerts": s["events"], "r0_false_alerts": len(r0),
                     "frames_drone_det_conf025": drone_frames, "tracks": len(cls_tracks),
                     "tracks_majority_drone": sum(1 for v in cls_tracks.values() if max(set(v), key=v.count) == acfg["drone_class"]),
                     "src_w": c["src"]["width"], "src_h": c["src"]["height"], "src_fps": c["src"]["fps"], "src_frames": c["src"]["frames"]})
        nf += s["frames"]
        c["path"].unlink()
        if i % PROGRESS_EVERY == 0 or i == len(clips) or i == 1:
            fb.progress("measure", i, len(clips), t1, nf)
    sink.close()
    shutil.rmtree(a.work, ignore_errors=True)
    shutil.rmtree(sink_dir, ignore_errors=True)
    status["measure"] = {"status": "OK", "clips": len(rows), "seconds": round(time.time() - t1, 1), "frames": nf}
    with (ev / "per_clip.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    save_status()
    hours = sum(r["seconds"] for r in rows) / 3600
    k1, k0 = sum(r["r1_false_alerts"] for r in rows), sum(r["r0_false_alerts"] for r in rows)
    nfr = sum(r["frames"] for r in rows); ndf = sum(r["frames_drone_det_conf025"] for r in rows)
    per_hour = lambda k: (round(k / hours, 2) if hours else None, round(ea.poisson_upper(k) / hours, 2) if hours else None)  # noqa: E731
    summ = {"source": a.source, "split": a.split, "config": "C0", "model_tag": a.model_tag, "clips": len(rows), "frames": nfr,
            "hours": round(hours, 4), "minutes": round(hours * 60, 2),
            "R1": {"false_alerts": k1, "per_hour": per_hour(k1)[0], "per_hour_upper95": per_hour(k1)[1], "clips_with_false_alert": sum(1 for r in rows if r["r1_false_alerts"])},
            "R0": {"false_alerts": k0, "per_hour": per_hour(k0)[0], "per_hour_upper95": per_hour(k0)[1], "clips_with_false_alert": sum(1 for r in rows if r["r0_false_alerts"])},
            "frames_drone_det_conf025": ndf, "frac_frames_drone_det": round(ndf / nfr, 5) if nfr else None,
            "normalization": {"vf": fb.VF, "source_sizes": status["prepare"]["source_sizes"]}}
    (ev / "neg_summary.json").write_text(json.dumps(summ, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    status["summary"] = {"status": "OK", "minutes": summ["minutes"], "r1_false": k1, "r0_false": k0}
    save_status()
    z = a.out / f"{a.tag}_evidence.zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(ev.rglob("*")):
            zf.write(p, p.relative_to(a.out))
    LOG.info("%s", json.dumps({k: summ[k] for k in ("clips", "minutes", "R1", "R0", "frac_frames_drone_det")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
