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


@needs_ffmpeg
def test_prepare_uses_local_copy_and_keeps_it(tmp_path):
    src = tmp_path / "clip.webm"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc=size=640x480:rate=30:duration=1", "-c:v", "libvpx-vp9",
                    "-b:v", "100k", str(src)], check=True)
    r = {"title": "File:clip.webm", "url": "https://upload.example/never", "sha1": hashlib.sha1(src.read_bytes()).hexdigest(), "_manifest": "m.csv"}
    local = tmp_path / "local"; local.mkdir()
    shutil.copy(src, local / f"{np_.clip_key(r['title'])}.src")
    work = tmp_path / "w"; work.mkdir()

    def no_net(*a, **k):
        raise AssertionError("khong duoc tai khi co ban sao cuc bo")
    c = np_.prepare(r, work, opener=no_net, sleep=lambda s: None, local=local)
    assert c["from_local"] and (local / f"{np_.clip_key(r['title'])}.src").is_file() and c["out"]["frames"] == 30
    with pytest.raises(ValueError, match="SHA-1"):
        np_.prepare({**r, "sha1": "0" * 40}, work, opener=no_net, sleep=lambda s: None, local=local)


def test_download_429_waits_retry_after(tmp_path):
    waits = []

    class Resp(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False
    n = []

    def opener(req, timeout):
        n.append(1)
        if len(n) == 1:
            raise urllib.error.HTTPError(req.full_url, 429, "slow down", {"Retry-After": "120"}, None)
        return Resp(b"ok")
    np_.download("https://x/z.webm", tmp_path / "g", opener=opener, sleep=waits.append)
    assert (tmp_path / "g").read_bytes() == b"ok" and max(waits) >= 120


def test_commons_download_writes_index_and_skips_existing(tmp_path):
    sys.path.insert(0, str(ROOT / "scripts" / "dataset"))
    import commons_download as cd
    blobs = {"https://u/a": b"aaa", "https://u/b": b"bbbb"}
    man = tmp_path / "m.csv"
    with man.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS + ["license", "artist"]); w.writeheader()
        w.writerow({"title": "File:A.webm", "url": "https://u/a", "sha1": hashlib.sha1(b"aaa").hexdigest(), "split": "neg_train", "duration_s": "5", "group_key": "g", "license": "CC0", "artist": "x"})
        w.writerow({"title": "File:B.webm", "url": "https://u/b", "sha1": hashlib.sha1(b"bbbb").hexdigest(), "split": "neg_eval", "duration_s": "5", "group_key": "h", "license": "CC BY 4.0", "artist": "y"})
    got = []

    def dl(url, dst):
        got.append(url); dst.write_bytes(blobs[url])
    out = tmp_path / "out"
    idx = cd.run([man], out, download=dl)
    assert len(idx) == 2 and got == ["https://u/a", "https://u/b"] and (out / "COMMONS_LOCAL_INDEX.csv").is_file()
    assert (out / f"{np_.clip_key('File:A.webm')}.src").read_bytes() == b"aaa"
    cd.run([man], out, download=dl)
    assert len(got) == 2                                   # chay lai: khong tai lai tep da dung SHA-1


def _commons_manifest(path, rows, fields=None):
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields or (FIELDS + ["license", "artist"]), extrasaction="ignore"); w.writeheader()
        for r in rows:
            w.writerow({"url": "https://u/x", "sha1": "0" * 40, "duration_s": "5", "group_key": "g", "license": "CC0", "artist": "x", **r})
    return path


def test_commons_download_rejects_missing_column_and_duplicates(tmp_path):
    """An review #173: loi kiem manifest khong duoc bi nuot."""
    sys.path.insert(0, str(ROOT / "scripts" / "dataset"))
    import commons_download as cd
    no_sha = _commons_manifest(tmp_path / "a.csv", [{"title": "File:A.webm", "split": "neg_train"}],
                               fields=[f for f in FIELDS if f != "sha1"] + ["license", "artist"])
    with pytest.raises(SystemExit, match="thieu cot"):
        cd.run([no_sha], tmp_path / "o1", download=lambda u, d: None)
    m1 = _commons_manifest(tmp_path / "b.csv", [{"title": "File:A.webm", "split": "neg_train"}])
    m2 = _commons_manifest(tmp_path / "c.csv", [{"title": "File:A.webm", "split": "neg_eval"}])
    with pytest.raises(SystemExit, match="title trung"):          # trung giua hai split o hai manifest: truoc day lot qua
        cd.run([m1, m2], tmp_path / "o2", download=lambda u, d: None)
    bad = _commons_manifest(tmp_path / "d.csv", [{"title": "File:B.webm", "split": "train"}])
    with pytest.raises(SystemExit, match="split"):
        cd.run([bad], tmp_path / "o3", download=lambda u, d: None)
    empty = _commons_manifest(tmp_path / "e.csv", [])
    with pytest.raises(SystemExit, match="khong co dong nao"):
        cd.run([empty], tmp_path / "o4", download=lambda u, d: None)
    assert len(cd.read_rows([m1])) == 1                          # manifest chi co mot split van hop le
