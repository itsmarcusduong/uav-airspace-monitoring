"""W10-01: chi muc AirBirds - doc muc luc zip64 qua HTTP Range (may chu gia), quy tac chuoi muc 3b, gop sang loc."""
import csv
import io
import sys
import urllib.error
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts/dataset"))
import airbirds_index as ai  # noqa: E402


class FakeResp(io.BytesIO):
    def __init__(self, data, headers, status=206):
        super().__init__(data); self.headers = headers; self.status = status

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def server(blob: bytes, calls=None):
    def opener(req, timeout=0):
        rng = req.headers["Range"][6:]
        if calls is not None:
            calls.append(rng)
        if rng.startswith("-"):
            s = max(0, len(blob) - int(rng[1:])); e = len(blob) - 1
        else:
            a, b = rng.split("-"); s = int(a); e = int(b) if b else len(blob) - 1
        return FakeResp(blob[s:e + 1], {"Content-Range": f"bytes {s}-{e}/{len(blob)}", "X-Linked-Etag": '"abc"'})
    return opener


def make_zip(names, part=0, force64=True) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(f"images{part}/", b"")
        for n in names:
            zi = zipfile.ZipInfo(n); zi.compress_type = zipfile.ZIP_DEFLATED
            with z.open(zi, "w", force_zip64=force64) as fh:
                fh.write(n.encode() * 50)
    return buf.getvalue()


def test_read_index_zip64_and_entries(monkeypatch):
    names = [f"images0/D01_20210222150209_{f:07d}.png" for f in (100, 105, 110)] + ["images0/0004722.png"]
    blob = make_zip(names)
    ents, info = ai.read_index(0, opener=server(blob))
    assert [e["name"] for e in ents][1:] == names and info["entries"] == 5 and info["x_linked_etag"] == "abc"
    e = ents[1]
    z = zipfile.ZipFile(io.BytesIO(blob))
    zi = z.getinfo(names[0])
    assert (e["offset"], e["csize"], e["method"]) == (zi.header_offset, zi.compress_size, 8)


def test_chain_rule_3b():
    mk = lambda ts, f: {"part": 0, "camera": "D01", "ts": ts, "frame": f, "name": f"x{ts}{f}"}  # noqa: E731
    es = [mk("20210222150209", f) for f in (0, 5, 10, 35, 61, 66)] + [mk("20210222160000", 0)]
    ch = ai.make_chains(es)
    assert [c["n_images"] for c in ch] == [4, 2, 1]                 # 10 -> 35 = 25 (cung chuoi); 35 -> 61 = 26 (chuoi moi)
    assert ch[0]["chain_id"] == "p0_D01_20210222150209_0000000" and ch[0]["max_gap"] == 25
    assert [e["frame"] for e in ai.screen_samples({"images": [mk("t", f) for f in range(11)]})] == [0, 5, 10]
    assert ai.parse_name("images3/D02_20210101000000_0000123.png")["frame"] == 123 and ai.parse_name("images0/0004722.png") is None


def test_finalize_requires_both_keep():
    ch = [{"chain_id": "a", "part": 0, "n_images": 12, "main": True}, {"chain_id": "b", "part": 0, "n_images": 4, "main": False},
          {"chain_id": "c", "part": 0, "n_images": 5, "main": False}]
    rows = ai.finalize(ch, [[{"chain_id": "a", "decision": "keep"}, {"chain_id": "b", "decision": "keep"}, {"chain_id": "c", "decision": "keep"}],
                            [{"chain_id": "a", "decision": "Keep"}, {"chain_id": "b", "decision": "reject"}]])
    assert [r["keep"] for r in rows] == [True, False, False] and [r["screened"] for r in rows] == [True, True, False]
    with pytest.raises(SystemExit):                                   # thieu chuoi chinh
        ai.finalize(ch, [[{"chain_id": "b", "decision": "keep"}], [{"chain_id": "a", "decision": "keep"}]])
    with pytest.raises(SystemExit):
        ai.finalize(ch, [[{"chain_id": "a", "decision": "maybe"}], [{"chain_id": "a", "decision": "keep"}]])


def test_index_and_screen_html_end_to_end(tmp_path, monkeypatch):
    names = [f"images0/D01_20210222150209_{f:07d}.png" for f in range(0, 60, 5)] + \
            [f"images0/D01_20210222170000_{f:07d}.png" for f in (0, 5, 10)] + ["images0/0000001.png"]
    blob = make_zip(names)
    monkeypatch.setattr(ai.urllib.request, "urlopen", server(blob))
    out = tmp_path / "idx"
    assert ai.main(["index", "--parts", "0", "--out", str(out)]) == 0
    ch = list(csv.DictReader((out / "airbirds_chains_v1.csv").open()))
    assert [(c["n_images"], c["main"]) for c in ch] == [("12", "True"), ("3", "False")]
    html = tmp_path / "s.html"
    assert ai.main(["screen-html", "--index", str(out), "--parts", "0", "--out", str(html)]) == 0
    t = html.read_text()
    assert "/*__DATA__*/" not in t and "D01_20210222150209_0000000.png" in t and "D01_20210222170000" not in t   # chuoi ngan: khong co --sens-parts
    assert ai.main(["screen-html", "--index", str(out), "--parts", "0", "--sens-parts", "0", "--out", str(html)]) == 0
    assert "D01_20210222170000" in html.read_text()
    assert ai.main(["screen-html", "--index", str(out), "--parts", "0", "--sens-parts", "0", "--sens-limit", "0", "--out", str(html)]) == 0


def test_http_range_retries_then_rejects_200():
    blob = b"0123456789"
    calls = {"n": 0}

    def flaky(req, timeout=0):
        calls["n"] += 1
        if calls["n"] == 1:
            raise urllib.error.HTTPError("u", 503, "busy", {"Retry-After": "0"}, None)
        return server(blob)(req)
    data, _ = ai.http_range("http://u", 2, 4, opener=flaky, sleep=lambda s: None)
    assert data == b"234" and calls["n"] == 2
    with pytest.raises(ValueError):
        ai.http_range("http://u", 0, 1, opener=lambda req, timeout=0: FakeResp(blob, {}, status=200))


def test_cmd_index_parts_must_start_at_zero(tmp_path):
    with pytest.raises(SystemExit):
        ai.main(["index", "--parts", "1", "2", "--out", str(tmp_path)])


def test_zip64_end_record(monkeypatch):
    """images<k>.zip that la zip64 (EOCD 0xFFFFFFFF + locator): ep zipfile ghi ban ghi zip64 bang gioi han nho."""
    monkeypatch.setattr(zipfile, "ZIP64_LIMIT", 64)
    names = [f"images0/D01_20210222150209_{f:07d}.png" for f in range(0, 50, 5)]
    blob = make_zip(names)
    assert b"PK\x06\x06" in blob and b"PK\x06\x07" in blob
    ents, info = ai.read_index(0, opener=server(blob))
    assert info["entries"] == 11 and [e["name"] for e in ents][1:] == names
    z = zipfile.ZipFile(io.BytesIO(blob))
    assert all(e["offset"] == z.getinfo(e["name"]).header_offset for e in ents[1:])
