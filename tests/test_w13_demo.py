"""W13-01 (#217): luat chon video demo (W13_W14_PLAN muc A) tren bang chung run 24 da commit, cong R1 = events.sqlite, ma hoa H.264."""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
for sub in ("scripts/kaggle", "scripts/alert", "scripts/experiments"):
    sys.path.insert(0, str(ROOT / sub))
import w13_demo as d  # noqa: E402
import w6_alert_demo as w6  # noqa: E402

EV = ROOT / d.RUN24


def _run24():
    rc = yaml.safe_load((ROOT / "configs/roi_w6.yaml").read_text(encoding="utf-8"))
    poly = next(r["polygon"] for r in rc["rois"] if r["name"] == rc["primary"])
    cfg = {**yaml.safe_load((ROOT / "configs/alert_e1.yaml").read_text(encoding="utf-8")), "point": "center"}
    vids = [{"video_id": m["video_id"], "class_name": m["class_name"], "frames": int(m["frames"]), "width": int(m["width"]), "height": int(m["height"]), "fps": float(m["fps"]),
             "gt": w6.rcsv(EV / "gt" / f"{m['video_id']}.csv"), "dets": w6.rcsv(EV / "dets" / f"{m['video_id']}.csv"),
             "tracks": w6.rcsv(EV / "tracks" / "tracker_bytetrack_e1" / f"{m['video_id']}.csv")} for m in w6.rcsv(EV / "meta.csv")]
    per = {r["video_id"]: r for r in w6.rcsv(EV / "metrics" / "test_per_video.csv")}
    return vids, {v["video_id"]: w6.compute(v, poly, cfg) for v in vids}, per


@pytest.fixture(scope="module")
def run24():
    if not (EV / "events.sqlite").is_file():
        pytest.skip("thieu bang chung run 24")
    return _run24()


def test_r1_recomputed_equals_run24_events(run24):
    _, al, _ = run24
    got = {(vid, x["start"], x["end"]) for vid, a in al.items() for x in a["R1"]}
    assert got == d.events_run24(EV / "events.sqlite") and len(got) == 14


def test_select_rules_on_run24(run24):
    vids, al, per = run24
    pick = d.select(vids, al, per)
    assert [p["rule_no"] for p in pick] == [1, 2, 3, 4]
    assert len({p["video_id"] for p in pick}) == 4
    by = {v["video_id"]: v for v in vids}
    assert by[pick[0]["video_id"]]["class_name"] == "Drone" and al[pick[0]["video_id"]]["R1"]
    assert by[pick[1]["video_id"]]["class_name"] != "Drone" and not al[pick[1]["video_id"]]["R1"]
    r3 = min((float(per[v["video_id"]]["track_recall"]), v["video_id"]) for v in vids
             if v["class_name"] == "Drone" and v["video_id"] not in {pick[0]["video_id"], pick[1]["video_id"]})
    assert pick[2]["video_id"] == r3[1]
    assert by[pick[3]["video_id"]]["class_name"] != "Drone" and al[pick[3]["video_id"]]["R1"]


def test_select_tie_takes_larger_id_and_skips_picked():
    al = {"V_DRONE_001": {"R1": [{"start": 0, "end": 9}], "R0": []}, "V_DRONE_002": {"R1": [{"start": 5, "end": 14}], "R0": []},
          "V_BIRD_001": {"R1": [], "R0": [{"start": 0, "end": 3}]}}
    vids = [{"video_id": k, "class_name": "Drone" if "DRONE" in k else "Bird"} for k in al]
    per = {"V_DRONE_001": {"track_recall": "0.5"}, "V_DRONE_002": {"track_recall": "0.4"}, "V_BIRD_001": {"track_recall": "0"}}
    pick = d.select(vids, al, per)
    assert [(p["rule_no"], p["video_id"]) for p in pick] == [(1, "V_DRONE_002"), (2, "V_BIRD_001"), (3, "V_DRONE_001")]


@pytest.mark.skipif(not (shutil.which("ffmpeg") and shutil.which("ffprobe")), reason="can ffmpeg")
def test_h264_keeps_frames(tmp_path):
    import cv2
    import numpy as np
    src = tmp_path / "a.mp4"
    w = cv2.VideoWriter(str(src), cv2.VideoWriter_fourcc(*"mp4v"), 25, (64, 48))
    for i in range(37):
        w.write(np.full((48, 64, 3), i * 5, np.uint8))
    w.release()
    dst = tmp_path / "o" / "b.mp4"
    d.h264(src, dst)
    p = d.probe(dst)
    assert p == {"codec": "h264", "frames": 37, "width": 64, "height": 48, "r_frame_rate": "25/1"}
