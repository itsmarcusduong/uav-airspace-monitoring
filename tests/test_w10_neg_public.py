"""W10-01 (#157): tai, kiem SHA-1, chuan hoa clip Commons tren du lieu gia (file://, video tong hop bang ffmpeg)."""
import csv
import hashlib
import io
import shutil
import subprocess
import sys
import urllib.error
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "kaggle"))
import w10_neg_public as np_  # noqa: E402

FIELDS = ["title", "url", "sha1", "split", "duration_s", "group_key"]
needs_ffmpeg = pytest.mark.skipif(not shutil.which("ffmpeg") or not shutil.which("ffprobe"), reason="can ffmpeg")


def _man(p, rows):
    with p.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS); w.writeheader(); w.writerows(rows)
    return p


def test_read_manifest_filters_split_sorts_and_rejects_duplicates(tmp_path):
    a = _man(tmp_path / "a.csv", [{"title": "File:B.webm", "url": "u", "sha1": "x", "split": "neg_eval", "duration_s": "12", "group_key": "g"},
                                  {"title": "File:A.webm", "url": "u", "sha1": "x", "split": "neg_train", "duration_s": "12", "group_key": "g"}])
    b = _man(tmp_path / "b.csv", [{"title": "File:C.webm", "url": "u", "sha1": "x", "split": "neg_eval", "duration_s": "12", "group_key": "h"}])
    assert [r["title"] for r in np_.read_manifest([a, b], "neg_eval")] == ["File:B.webm", "File:C.webm"]
    with pytest.raises(SystemExit, match="trung"):
        np_.read_manifest([a, a], "neg_eval")
    bad = tmp_path / "c.csv"; bad.write_text("title,url\nx,y\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="finalize"):
        np_.read_manifest([bad], "neg_eval")


def test_download_retries_on_503(tmp_path):
    calls = []

    class Resp(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    def opener(req, timeout):
        calls.append(1)
        if len(calls) == 1:
            raise urllib.error.HTTPError(req.full_url, 503, "busy", {}, None)
        return Resp(b"abc")

    np_.download("https://x/y.webm", tmp_path / "f", opener=opener, sleep=lambda s: None)
    assert (tmp_path / "f").read_bytes() == b"abc" and len(calls) == 2


@needs_ffmpeg
def test_prepare_checks_sha1_and_normalizes(tmp_path):
    src = tmp_path / "clip.webm"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc=size=1280x720:rate=25:duration=1", "-c:v", "libvpx-vp9",
                    "-b:v", "200k", str(src)], check=True)
    s1 = hashlib.sha1(src.read_bytes()).hexdigest()
    work = tmp_path / "w"; work.mkdir()
    r = {"title": "File:clip.webm", "url": src.as_uri(), "sha1": s1, "_manifest": "m.csv"}
    c = np_.prepare(r, work, sleep=lambda s: None)
    assert (c["out"]["width"], c["out"]["height"], c["out"]["fps"]) == (640, 512, 30.0) and c["out"]["frames"] == 30
    assert c["sha256"] == hashlib.sha256(src.read_bytes()).hexdigest() and not list(work.glob("*.src"))
    with pytest.raises(ValueError, match="SHA-1"):
        np_.prepare({**r, "sha1": "0" * 40}, work, sleep=lambda s: None)
