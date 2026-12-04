"""build_evidence.actions_manifest_match: chi tep trong danh sach cho phep moi duoc vang mat (gop y cua An o #204)."""
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "reporting"))
import build_evidence as be  # noqa: E402


def _run(tmp: Path, files: dict, listed: list) -> Path:
    for name, data in files.items():
        p = tmp / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
    man = {"files": [{"path": n, "sha256": hashlib.sha256(d).hexdigest()} for n, d in listed]}
    (tmp / "ACTIONS_OUTPUT_MANIFEST.json").write_text(json.dumps(man), encoding="utf-8")
    return tmp


def test_allowed_missing_passes(tmp_path):
    d = _run(tmp_path, {"a/x.json": b"1"}, [("a/x.json", b"1"), ("w11_ood_evidence.zip", b"zip")])
    ok, det = be.actions_manifest_match(d, be.ALLOWED_MISSING_W11)
    assert ok and "w11_ood_evidence.zip" in det


def test_other_missing_fails(tmp_path):
    d = _run(tmp_path, {"a/x.json": b"1"}, [("a/x.json", b"1"), ("a/preds.csv.gz", b"p")])
    ok, det = be.actions_manifest_match(d, be.ALLOWED_MISSING_W11)
    assert not ok and "KHONG duoc phep" in det and "a/preds.csv.gz" in det


def test_sha_mismatch_fails(tmp_path):
    d = _run(tmp_path, {"a/x.json": b"1"}, [("a/x.json", b"2")])
    ok, det = be.actions_manifest_match(d, be.ALLOWED_MISSING_W11)
    assert not ok and "lech SHA" in det


def test_nothing_present_fails(tmp_path):
    d = _run(tmp_path, {}, [("w11_ood_evidence.zip", b"zip")])
    ok, _ = be.actions_manifest_match(d, be.ALLOWED_MISSING_W11)
    assert not ok


def test_real_w11_runs_pass():
    root = Path(__file__).resolve().parents[1]
    for run in ("27c", "27d"):
        ok, det = be.actions_manifest_match(root / f"results/W11/kaggle_run_{run}", be.ALLOWED_MISSING_W11)
        assert ok, det
