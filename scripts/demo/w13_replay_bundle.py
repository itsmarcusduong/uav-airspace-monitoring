#!/usr/bin/env python3
"""W13 muc B (#217): dung bundle dashboard phat lai tu bang chung test DA MO va DA CHAM (Kaggle run 24), khong suy luan lai.

    python scripts/demo/w13_replay_bundle.py --evidence results/W10/kaggle_run_24/w10_test --commit <sha> --out bundles/w13 \
        --demo-index <run 30>/w13_demo/demo_index.json --media-dir <run 30>/w13_demo/media

Danh sach video lay tu demo_index.json cua run 30 (khong nhap tay). Moi video phai co media/<video>.mp4 voi SHA-256 trung
demo_index; thieu hay lech -> dung, khong dung bundle thieu du lieu (review cua An o PR #223).

build_bundle.py va evaluate_alerts.py da khoa (freeze_w11) va chi nhan bang chung val. Script nay KHONG sua hai tep do: no thay ham
nap bang chung bang ban chi nhan test da cham (split=test, test_used=True, co stage metrics) roi goi build_bundle.build nguyen ven.
Khong chon hay chinh gi tren test; sau khi dung, kiem so su kien R1 tung video bang events.sqlite cua run 24 (sai -> ma thoat 1).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/pipeline"))
import build_bundle as bb  # noqa: E402

LOG = logging.getLogger("w13_replay_bundle")
RUN_ID = "run24"


def load_test_evidence(ev: Path, tracker: str, expect_sha: str = "") -> tuple[list[dict], dict]:
    st = json.loads((ev / "stage_status.json").read_text(encoding="utf-8"))
    bad = {k: v.get("status") for k, v in st.items() if v.get("status") != "OK"}
    if bad:
        raise ValueError(f"stage khong OK: {bad}")
    if "metrics" not in st or "dump" not in st:
        raise ValueError("chi phat lai bang chung test da cham (can stage dump va metrics)")
    inp = json.loads((ev / "inputs.json").read_text(encoding="utf-8"))
    if inp.get("split") != "test" or inp.get("test_used") is not True:
        raise ValueError(f"chi nhan bang chung test da mo (split=test, test_used=True), nhan {inp.get('split')!r}/{inp.get('test_used')!r}")
    if tracker not in inp["trackers"]:
        raise ValueError(f"khong co tracker {tracker}")
    from evaluate_alerts import rcsv  # noqa: E402  (cung ham doc CSV voi ban val)
    vids = []
    for m in rcsv(ev / "meta.csv"):
        v = m["video_id"]
        vids.append({"video_id": v, "class_name": m["class_name"], "frames": int(m["frames"]), "fps": float(m["fps"]),
                     "width": int(m["width"]), "height": int(m["height"]),
                     "gt": rcsv(ev / "gt" / f"{v}.csv"), "dets": rcsv(ev / "dets" / f"{v}.csv"),
                     "tracks": rcsv(ev / "tracks" / tracker / f"{v}.csv")})
    return vids, inp


def demo_videos(index: Path, media_dir: Path) -> list[str]:
    """Video cua run 30 theo luat W13_W14_PLAN muc A (luat 1-3 bat buoc, luat 4 neu co); kiem media day du, dung SHA-256."""
    idx = json.loads(index.read_text(encoding="utf-8"))
    rules = [d["rule_no"] for d in idx]
    if rules not in ([1, 2, 3], [1, 2, 3, 4]):
        raise ValueError(f"demo_index phai co luat 1-3 (va 4 neu co), nhan {rules}")
    vids = [d["video_id"] for d in idx]
    if len(set(vids)) != len(vids):
        raise ValueError(f"video trung trong demo_index: {vids}")
    for d in idx:
        f = media_dir / f"{d['video_id']}.mp4"
        if not f.is_file():
            raise ValueError(f"thieu media {f}")
        h = hashlib.sha256()
        with f.open("rb") as fh:
            for c in iter(lambda: fh.read(1 << 20), b""):
                h.update(c)
        if h.hexdigest() != d["media"]["sha256"]:
            raise ValueError(f"{f.name}: SHA-256 khac demo_index run 30")
    return vids


def events_per_video(db: Path) -> dict:
    c = sqlite3.connect(str(db))
    try:
        return dict(c.execute("SELECT source_id, COUNT(*) FROM events GROUP BY source_id").fetchall())
    finally:
        c.close()


def build(evidence: Path, out: Path, commit: str, demo_index: Path, media_dir: Path) -> dict:
    videos = demo_videos(demo_index, media_dir)
    orig = bb.load_evidence
    bb.load_evidence = load_test_evidence
    try:
        man = bb.build(evidence, out, RUN_ID, commit, ROOT / "configs/roi_w6.yaml", ROOT / "configs/alert_e1.yaml", media_dir, videos,
                       actor="w13_replay_bundle")
    finally:
        bb.load_evidence = orig
    src = man["runs"][RUN_ID]["sources"]
    if sorted(src) != sorted(videos) or not all(v["media"] for v in src.values()):
        bad = {k: v["media"] for k, v in src.items()}
        raise ValueError(f"bundle thieu nguon hoac media (can {videos}): {bad}")
    got = {k: v["events"] for k, v in src.items()}
    want = events_per_video(evidence / "events.sqlite")
    diff = {k: (n, want.get(k, 0)) for k, n in got.items() if n != want.get(k, 0)}
    if diff:
        raise ValueError(f"su kien bundle khac events.sqlite run 24: {diff}")
    return man


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--evidence", type=Path, required=True)
    ap.add_argument("--commit", required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--demo-index", type=Path, required=True, help="w13_demo/demo_index.json cua run 30")
    ap.add_argument("--media-dir", type=Path, required=True, help="w13_demo/media cua run 30 (H.264)")
    a = ap.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    try:
        man = build(a.evidence, a.out, a.commit, a.demo_index, a.media_dir)
    except ValueError as e:
        LOG.error("%s", e)
        return 1
    r = man["runs"][RUN_ID]
    LOG.info("bundle %s: %d nguon, %d su kien R1, khop events.sqlite run 24", a.out, len(r["sources"]), sum(s["events"] for s in r["sources"].values()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
