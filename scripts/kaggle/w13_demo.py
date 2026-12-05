#!/usr/bin/env python3
"""E1 W13 Kaggle run 30 (#217): video demo voi he thong cuoi (docs/w13/W13_W14_PLAN.md muc A). Khong suy luan lai, khong chon gi them.

Doc bang chung test run 24 trong dataset tools (results/W10/kaggle_run_24/w10_test: track, detection, GT, meta, events.sqlite,
metrics/test_per_video.csv). Tinh lai canh bao R0/R1 bang alert_engine (ROI center_hex, diem tam hop) va kiem R1 khop events.sqlite
cua run 24. Chon video theo luat W13_W14_PLAN muc A (dua tren luat W6) ap len run 24, ve bang w6_alert_demo.render, roi ma hoa H.264:
  w13_demo/overlay/<video>_alert.mp4   video co ve ROI, nhan goc, track + ID, dai canh bao (Drive, khong vao Git)
  w13_demo/media/<video>.mp4           video goc ma hoa lai H.264 cho dashboard phat lai (Drive, khong vao Git)
  w13_demo/demo_index.json, demo_alerts.csv, stage_status.json, inputs.json  (vao repo)

    python w13_demo.py --data-root /kaggle/input --tools <tools> --out /kaggle/working --commit <sha> --runner manual
"""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import os
import platform
import shutil
import sqlite3
import subprocess
import sys
import zipfile
from pathlib import Path

LOG = logging.getLogger("w13_demo")
RUN24 = "results/W10/kaggle_run_24/w10_test"


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for c in iter(lambda: fh.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def h264(src: Path, dst: Path) -> None:
    """Ma hoa lai H.264 (yuv420p, khong am thanh), giu so frame va fps (khong bo/them frame)."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-map", "0:v:0", "-c:v", "libx264", "-preset", "veryfast",
                    "-crf", "23", "-pix_fmt", "yuv420p", "-fps_mode", "passthrough", "-an", "-movflags", "+faststart", str(dst)], check=True, timeout=1800)


def probe(p: Path) -> dict:
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
                        "stream=codec_name,nb_read_frames,width,height,r_frame_rate", "-of", "json", str(p)], capture_output=True, text=True, check=True)
    s = json.loads(r.stdout)["streams"][0]
    return {"codec": s["codec_name"], "frames": int(s["nb_read_frames"]), "width": int(s["width"]), "height": int(s["height"]), "r_frame_rate": s["r_frame_rate"]}


def select(vids: list[dict], al: dict, per: dict) -> list[dict]:
    """Luat W13_W14_PLAN muc A (dua tren luat W6): moi luat mot video; hoa thi lay video_id lon hon; trung video da chon thi lay
    video ke tiep theo cung tieu chi."""
    rules = [
        ("Drone, canh bao R1 dai nhat", lambda v: v["class_name"] == "Drone" and al[v["video_id"]]["R1"],
         lambda v: max(a["end"] - a["start"] + 1 for a in al[v["video_id"]]["R1"])),
        ("khong phai Drone, canh bao sai R0 dai nhat, R1 khong canh bao",
         lambda v: v["class_name"] != "Drone" and al[v["video_id"]]["R0"] and not al[v["video_id"]]["R1"],
         lambda v: sum(a["end"] - a["start"] + 1 for a in al[v["video_id"]]["R0"])),
        ("Drone, track recall thap nhat (run 24, ca kho)", lambda v: v["class_name"] == "Drone", lambda v: -float(per[v["video_id"]]["track_recall"])),
        ("khong phai Drone, canh bao sai R1 dai nhat (ca loi)", lambda v: v["class_name"] != "Drone" and al[v["video_id"]]["R1"],
         lambda v: sum(a["end"] - a["start"] + 1 for a in al[v["video_id"]]["R1"])),
    ]
    pick = []
    for k, (name, ok, key) in enumerate(rules, 1):
        cand = sorted(((key(v), v["video_id"]) for v in vids if ok(v) and v["video_id"] not in {p["video_id"] for p in pick}), reverse=True)
        if cand:
            pick.append({"rule_no": k, "video_id": cand[0][1], "rule": name, "score": cand[0][0]})
    return pick


def events_run24(db: Path) -> set:
    c = sqlite3.connect(str(db))
    try:
        return {(s, int(a), int(b)) for s, a, b in c.execute("SELECT source_id, start_frame, end_frame FROM events")}
    finally:
        c.close()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-root", type=Path, required=True)
    ap.add_argument("--tools", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=Path("/kaggle/working"))
    ap.add_argument("--commit", default="UNKNOWN")
    ap.add_argument("--runner", choices=["manual", "github-actions"], default="manual")
    a = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    for sub in ("scripts/kaggle", "scripts/alert", "scripts/experiments"):
        sys.path.insert(0, str(a.tools / sub))
    import w6_alert_demo as w6  # noqa: E402
    import w11_freeze  # noqa: E402
    import yaml  # noqa: E402
    from w3_export_yolo import find_video_dir  # noqa: E402
    root = a.out / "w13_demo"
    if root.exists():
        raise SystemExit(f"{root} da ton tai; khong chay de len ket qua cu")
    root.mkdir(parents=True)
    status: dict[str, dict] = {}

    def save():
        (root / "stage_status.json").write_text(json.dumps(status, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    diff = w11_freeze.check(a.tools)
    if diff:
        status["freeze"] = {"status": "FAILED", "diff": diff[:20]}; save()
        raise SystemExit(f"freeze_w11 lech: {diff[:3]}")
    status["freeze"] = {"status": "OK"}; save()
    ev = a.tools / RUN24
    st24 = json.loads((ev / "stage_status.json").read_text(encoding="utf-8"))
    if any(v.get("status") != "OK" for v in st24.values()):
        raise SystemExit("bang chung run 24 khong day du")
    rc = yaml.safe_load((a.tools / "configs/roi_w6.yaml").read_text(encoding="utf-8"))
    poly = next(r["polygon"] for r in rc["rois"] if r["name"] == rc["primary"])
    cfg = {**yaml.safe_load((a.tools / "configs/alert_e1.yaml").read_text(encoding="utf-8")), "point": "center"}
    expect = {r["relative_path"]: r["expected"] for r in w6.rcsv(a.tools / "results/W02/kaggle_run_01/checksum_verification.csv")}
    vdir = find_video_dir(a.data_root) / "Video_V"
    vids = []
    for m in w6.rcsv(ev / "meta.csv"):
        vid = m["video_id"]
        vids.append({"video_id": vid, "class_name": m["class_name"], "frames": int(m["frames"]), "fps": float(m["fps"]),
                     "width": int(m["width"]), "height": int(m["height"]), "mp4": vdir / f"{vid}.mp4",
                     "gt": w6.rcsv(ev / "gt" / f"{vid}.csv"), "dets": w6.rcsv(ev / "dets" / f"{vid}.csv"),
                     "tracks": w6.rcsv(ev / "tracks" / "tracker_bytetrack_e1" / f"{vid}.csv")})
    per = {r["video_id"]: r for r in w6.rcsv(ev / "metrics" / "test_per_video.csv")}
    inp24 = json.loads((ev / "inputs.json").read_text(encoding="utf-8"))
    (root / "inputs.json").write_text(json.dumps({
        "plan": "docs/w13/W13_W14_PLAN.md muc A", "evidence": RUN24, "videos": len(vids), "weights_sha256": inp24["weights_sha256"],
        "roi": rc["primary"], "roi_sha256": sha256(a.tools / "configs/roi_w6.yaml"), "alert_sha256": sha256(a.tools / "configs/alert_e1.yaml"),
        "commit": a.commit, "runner": a.runner, "actions_run_id": os.environ.get("GITHUB_RUN_ID", ""),
        "env": {"python": platform.python_version(), "ffmpeg": subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True).stdout.split("\n")[0]}},
        indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    status["inputs"] = {"status": "OK", "videos": len(vids)}; save()

    al = {v["video_id"]: w6.compute(v, poly, cfg) for v in vids}
    got = {(vid, x["start"], x["end"]) for vid, d in al.items() for x in d["R1"]}
    want = events_run24(ev / "events.sqlite")
    if got != want:
        status["alerts"] = {"status": "FAILED", "error": f"R1 tinh lai {len(got)} su kien, run 24 co {len(want)}; lech {sorted(got ^ want)[:5]}"}; save()
        return 1
    rows = [{"video_id": vid, "rule": rule, "alert": i, "start_f": x["start"], "end_f": x["end"], "tracks": " ".join(map(str, x["tracks"])),
             "kind": x["kind"]} for vid, d in al.items() for rule in ("R0", "R1") for i, x in enumerate(d[rule])]
    w6.wcsv(root / "demo_alerts.csv", rows, ["video_id", "rule", "alert", "start_f", "end_f", "tracks", "kind"])
    status["alerts"] = {"status": "OK", "r1_events": len(got), "r1_identical_run24": True}; save()
    pick = select(vids, al, per)
    if [p["rule_no"] for p in pick][:3] != [1, 2, 3]:
        status["select"] = {"status": "FAILED", "error": f"luat 1-3 phai chon du video, chon duoc {pick}"}; save()
        return 1
    status["select"] = {"status": "OK", "picked": [p["video_id"] for p in pick]}; save()

    by = {v["video_id"]: v for v in vids}
    done = []
    try:
        for p in pick:
            v = by[p["video_id"]]
            s = sha256(v["mp4"])
            if s != expect.get(f"Data/Video_V/{v['video_id']}.mp4"):
                raise ValueError(f"{v['video_id']}: SHA-256 khac checksum W2")
            tmp = a.out / "_tmp" / f"{v['video_id']}_mp4v.mp4"; tmp.parent.mkdir(parents=True, exist_ok=True)
            n = w6.render(v["mp4"], v, al[v["video_id"]], poly, tmp)
            ov, md = root / "overlay" / f"{v['video_id']}_alert.mp4", root / "media" / f"{v['video_id']}.mp4"
            h264(tmp, ov); h264(v["mp4"], md); tmp.unlink()
            po, pm = probe(ov), probe(md)
            for q, name in ((po, "overlay"), (pm, "media")):
                if q["frames"] != v["frames"] or (q["width"], q["height"]) != (v["width"], v["height"]) or q["codec"] != "h264":
                    raise ValueError(f"{v['video_id']} {name}: {q} khac meta ({v['frames']} frame, {v['width']}x{v['height']})")
            done.append({**p, "class_name": v["class_name"], "frames": n, "fps": v["fps"], "source_sha256": s,
                         "r1_alerts": len(al[v["video_id"]]["R1"]), "r0_alerts": len(al[v["video_id"]]["R0"]),
                         "id_switches_run24": int(per[v["video_id"]]["id_switches"]), "track_recall_run24": float(per[v["video_id"]]["track_recall"]),
                         "overlay": {"file": f"overlay/{ov.name}", "bytes": ov.stat().st_size, "sha256": sha256(ov), **po},
                         "media": {"file": f"media/{md.name}", "bytes": md.stat().st_size, "sha256": sha256(md), **pm}})
            LOG.info("%s: %s", v["video_id"], p["rule"])
        status["render"] = {"status": "OK", "videos": len(done)}
    except Exception as e:  # noqa: BLE001
        status["render"] = {"status": "FAILED", "error": f"{type(e).__name__}: {e}"[:800]}; save()
        return 1
    finally:
        shutil.rmtree(a.out / "_tmp", ignore_errors=True)
    (root / "demo_index.json").write_text(json.dumps(done, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    save()
    with zipfile.ZipFile(a.out / "w13_demo_evidence.zip", "w", zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(root.glob("*")):
            if p.is_file():
                zf.write(p, p.relative_to(a.out))
    with zipfile.ZipFile(a.out / "w13_demo_videos.zip", "w", zipfile.ZIP_STORED) as zf:
        for p in sorted(root.rglob("*.mp4")):
            zf.write(p, p.relative_to(a.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
