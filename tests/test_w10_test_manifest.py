"""W10-03: danh sach test giu/loai phai theo dung luat run 03b va khop tep da commit."""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts/experiments"))
import w10_test_manifest as m  # noqa: E402


def test_label_kind():
    assert [m.label_kind(e, 10) for e in (10, 11, 9, 13)] == ["equal", "plus1", "minus", "plusN"]


def test_val_reproduces_run03b():
    ref = {r["video_id"]: r for r in m.rows(m.DECIDED) if r["split"] == "val"}
    got = m.decide("val")
    assert len(got) == len(ref) == 43
    assert all(str(g["include"]) == ref[g["video_id"]]["include"] for g in got)


def test_test_manifest_matches_committed(tmp_path):
    out = tmp_path / "t.csv"
    assert m.main(["--out", str(out)]) == 0
    committed = ROOT / "data/manifests/test_manifest_v1.csv"
    assert out.read_text(encoding="utf-8") == committed.read_text(encoding="utf-8")
    s = json.loads(out.with_suffix(".json").read_text(encoding="utf-8"))
    assert (s["videos"], s["kept"]) == (43, 32)
    rows = list(csv.DictReader(out.open(encoding="utf-8")))
    # khong dung cot split cu cua tep review: moi video thuoc split test cua video_split_v1
    split = {r["video_id"]: r["split"] for r in m.rows(m.SPLIT)}
    assert all(split[r["video_id"]] == "test" for r in rows)
    assert all(r["include"] == "False" for r in rows if r["review_value"] == "SAI_NHAN" or r["kind"] in ("minus", "plusN"))
