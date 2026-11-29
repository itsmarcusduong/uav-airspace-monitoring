#!/usr/bin/env python3
"""W10-03 (#159): danh sach video kha kien test duoc giu/loai, TRUOC khi chay mo hinh (docs/w10/test_eval_protocol.md muc 1.1).

Ap dung dung luat chon video cua scripts/kaggle/w3_export_yolo.py::stage_decide (run 03b) cho split test:
- review: uu tien verdict > review_quang_v2 > review_quang; SAI_NHAN -> loai; KHONG_RO / khong co review -> giu.
  Tep review_assignment_w3.csv co cot `split` cua mot ban chia CU (W2): KHONG dung cot do; chi noi theo video_id voi
  data/splits/video_split_v1.csv.
- label_kind (annotation_audit W2): minus / plusN -> loai; plus1 -> giu voi offset0 neu nhom (modality|lop|plus1) dat do nhay
  IoU cua run 03a (offset_sensitivity_summary.json; tinh tren train/val, dong bang tu W3) hoac video all_absent.
Kiem cheo: cung ham ap len split val phai tai tao dung inclusion_decisions.csv cua run 03b (38/43).

    python scripts/experiments/w10_test_manifest.py --out data/manifests/test_manifest_v1.csv
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import logging
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LOG = logging.getLogger("w10_test_manifest")
SPLIT = ROOT / "data/splits/video_split_v1.csv"
AUDIT = ROOT / "results/W02/kaggle_run_01/annotation_audit.csv"
REVIEW = ROOT / "results/W03/review/review_assignment_w3.csv"
SENS = ROOT / "results/W03/kaggle_run_03a/export_evidence/offset_sensitivity_summary.json"
DECIDED = ROOT / "results/W03/kaggle_run_03b/export_evidence/inclusion_decisions.csv"
RUN03B_INPUTS = ROOT / "results/W03/kaggle_run_03b/export_evidence/inputs.json"
REVIEW_COLUMNS = ("verdict", "review_quang_v2", "review_quang")


def rows(p: Path) -> list[dict]:
    with p.open(encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def sha256_crlf(p: Path) -> str:
    """SHA-256 sau khi doi LF -> CRLF (run 03b doc tep checkout tren Windows)."""
    b = p.read_bytes()
    return hashlib.sha256(b if b"\r\n" in b else b.replace(b"\n", b"\r\n")).hexdigest()


def label_kind(entries: int, frames: int) -> str:
    d = entries - frames
    return "equal" if d == 0 else "plus1" if d == 1 else "minus" if d < 0 else "plusN"


def decide(split: str, modality: str = "V") -> list[dict]:
    sp = {r["video_id"]: r for r in rows(SPLIT)}
    au = {r["video_id"]: r for r in rows(AUDIT)}
    rv = {r["video_id"]: r for r in rows(REVIEW)}
    sens = json.loads(SENS.read_text(encoding="utf-8"))["groups"]
    out = []
    for vid in sorted(v for v, s in sp.items() if s["split"] == split and s["modality"] == modality):
        s, a, r = sp[vid], au[vid], rv.get(vid, {})
        kind = label_kind(int(a["label_entries"]), int(a["frames_decoded"]))
        rcol = next((c for c in REVIEW_COLUMNS if r.get(c, "").strip()), "")
        rval = r.get(rcol, "").strip().upper() if rcol else ""
        gkey = f"{s['modality']}|{s['class_name']}|{kind}"
        include, reason = True, ""
        if rval == "SAI_NHAN":
            include, reason = False, f"{rcol}=SAI_NHAN"
        elif kind in ("minus", "plusN"):
            include, reason = False, f"label_entries-frames={int(a['label_entries']) - int(a['frames_decoded'])}: khong biet canh nhan"
        elif kind == "plus1":
            if not sens.get(gkey, {}).get("passes", False) and s["all_absent"] != "True":
                include, reason = False, f"plus1: nhom {gkey} khong dat nguong nhay cam IoU"
            else:
                reason = "plus1, offset0"
        out.append({"video_id": vid, "split": split, "modality": s["modality"], "class_name": s["class_name"], "kind": kind,
                    "all_absent": s["all_absent"], "include": include, "label_offset": 0, "reason": reason,
                    "review_column": rcol, "review_value": rval, "frames_decoded": a["frames_decoded"], "label_entries": a["label_entries"]})
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    val = decide("val")
    ref = {r["video_id"]: r for r in rows(DECIDED) if r["split"] == "val"}
    mism = [v["video_id"] for v in val if str(v["include"]) != ref[v["video_id"]]["include"] or v["reason"] != ref[v["video_id"]]["reason"]]
    if len(val) != len(ref) or mism:
        raise SystemExit(f"luat khong tai tao duoc quyet dinh val cua run 03b: {mism[:5]}")
    rec = json.loads(RUN03B_INPUTS.read_text(encoding="utf-8"))
    same_inputs = {"split_csv": sha256_crlf(SPLIT) == rec["split_csv_sha256"], "audit": sha256_crlf(AUDIT) == rec["audit_sha256"]}
    if not all(same_inputs.values()):
        raise SystemExit(f"split/audit khac tep run 03b da dung: {same_inputs}")
    test = decide("test")
    fields = list(test[0])
    a.out.parent.mkdir(parents=True, exist_ok=True)
    with a.out.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields); w.writeheader(); w.writerows(test)
    kept = [r for r in test if r["include"]]
    summ = {"split": "test", "modality": "V", "videos": len(test), "kept": len(kept), "excluded": len(test) - len(kept),
            "kept_by_class": {c: sum(1 for r in kept if r["class_name"] == c) for c in sorted({r["class_name"] for r in test})},
            "excluded_reasons": sorted({r["reason"] for r in test if not r["include"]}),
            "val_reproduced": {"videos": len(val), "kept": sum(1 for r in val if r["include"]), "identical_to_run03b": True},
            "inputs_sha256": {p.relative_to(ROOT).as_posix(): sha256(p) for p in (SPLIT, AUDIT, REVIEW, SENS, DECIDED)},
            "run03b_inputs_match": {**same_inputs, "review": "run 03b dung ban review cua commit e143e66 (W3); ban hien tai chi them cot verdict cua An (W4, #24); quyet dinh giu/loai cua val va test giong nhau o ca hai ban"},
            "note": "lap truoc khi chay bat ky mo hinh nao tren test; chi dung nhan/metadata, khong dung du doan"}
    a.out.with_suffix(".json").write_text(json.dumps(summ, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    LOG.info("test V: %d video, giu %d, loai %d; val tai tao %d/%d", len(test), len(kept), len(test) - len(kept), summ["val_reproduced"]["kept"], len(val))
    return 0


if __name__ == "__main__":
    sys.exit(main())
