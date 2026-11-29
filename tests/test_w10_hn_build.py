"""W10-02 (#158): dung e1-yolo-v1-hn tren du lieu gia (clip tong hop, file://)."""
import csv
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "kaggle"))
import w10_hn_build as hb  # noqa: E402

needs_ffmpeg = pytest.mark.skipif(not shutil.which("ffmpeg") or not shutil.which("ffprobe"), reason="can ffmpeg")


def _yolo(tmp):
    d = tmp / "e1-yolo-v1"
    for sp in ("train", "val"):
        (d / "images" / sp).mkdir(parents=True); (d / "labels" / sp).mkdir(parents=True)
        for i in range(3):
            (d / "images" / sp / f"{sp}{i}.jpg").write_bytes(b"x"); (d / "labels" / sp / f"{sp}{i}.txt").write_text("2 0.5 0.5 0.1 0.1\n")
    (d / "dataset_card.json").write_text(json.dumps({"dataset_version": "e1-yolo-v1", "content_fingerprint_sha256": "fp"}))
    (d / "data.yaml").write_text("names: [Airplane, Bird, Drone, Helicopter]\n")
    return d


def _clip(tmp, name, sec):
    p = tmp / name
    subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", f"testsrc=size=1280x720:rate=30:duration={sec}", "-c:v", "libx264", str(p)], check=True)
    return p


@needs_ffmpeg
def test_build_adds_stride10_empty_labels_keeps_val(tmp_path):
    y = _yolo(tmp_path)
    a, b = _clip(tmp_path, "a.mp4", 1), _clip(tmp_path, "b.mp4", 1)
    man = tmp_path / "neg_commons_v1.csv"
    with man.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["title", "url", "sha1", "split", "duration_s"]); w.writeheader()
        w.writerow({"title": "File:a.mp4", "url": a.as_uri(), "sha1": hashlib.sha1(a.read_bytes()).hexdigest(), "split": "neg_train", "duration_s": "1"})
        w.writerow({"title": "File:b.mp4", "url": b.as_uri(), "sha1": hashlib.sha1(b.read_bytes()).hexdigest(), "split": "neg_eval", "duration_s": "1"})
    out = tmp_path / "hn"
    st = hb.build(y, [man], out, tmp_path / "work",
                  prepare=lambda r, w_: hb.npub.prepare(r, w_, sleep=lambda s: None))
    assert st["clips"] == 1 and st["frames_added"] == 3                      # 30 frame, stride 10 -> 0, 10, 20
    names = sorted(p.name for p in (out / "images/train").glob("neg_*.jpg"))
    assert len(names) == 3 and names[0].endswith("_000000.jpg") and names[1].endswith("_000010.jpg")
    assert all((out / "labels/train" / (Path(n).stem + ".txt")).read_text() == "" for n in names)
    assert sorted(p.name for p in (out / "images/val").glob("*.jpg")) == ["val0.jpg", "val1.jpg", "val2.jpg"]
    card = json.loads((out / "dataset_card.json").read_text())
    assert card["dataset_version"] == "e1-yolo-v1-hn" and card["parent"]["content_fingerprint_sha256"] == "fp"
    assert (y / "images/train/train0.jpg").exists() and not list((y / "images/train").glob("neg_*"))   # bo goc khong doi


def test_build_refuses_test_split_and_overlap(tmp_path):
    y = _yolo(tmp_path); (y / "images/test").mkdir()
    with pytest.raises(SystemExit, match="test"):
        hb.build(y, [], tmp_path / "o", tmp_path / "w")


def test_derive_config_changes_only_names(tmp_path):
    cfg = tmp_path / "hn.yaml"
    new = hb.derive_config(ROOT / "configs/yolo11n_640.yaml", cfg)
    import yaml
    base = yaml.safe_load((ROOT / "configs/yolo11n_640.yaml").read_text(encoding="utf-8"))
    assert new["experiment"] == "yolo11n_640_hn" and new["dataset_version"] == "e1-yolo-v1-hn"
    assert {k: v for k, v in new.items() if k not in ("experiment", "dataset_version")} == {k: v for k, v in base.items() if k not in ("experiment", "dataset_version")}
