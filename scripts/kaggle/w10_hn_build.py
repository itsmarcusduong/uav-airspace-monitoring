#!/usr/bin/env python3
"""E1 W10 Kaggle (#158): dung bo du lieu e1-yolo-v1-hn = e1-yolo-v1 + khung hinh neg_train (nhan rong) cua Commons.

docs/w10/hn_experiment.md muc 1, 2, 5; ADR-0011 muc 4. Chay trong job huan luyen (run 22): video va khung hinh neg_train
chi nam trong /tmp cua phien, khong vao Output.
- Tai + kiem SHA-1 + chuan hoa clip neg_train giong neg_eval (w10_neg_public.prepare: 5:4, 640x512, 30 fps).
- Lay frame 0, 10, 20, ... (stride 10) -> images/train/neg_<khoa>_<frame>.jpg, labels/train/<cung ten>.txt rong.
- Val giu nguyen (kiem bang SHA-256 danh sach anh val); khong co images/test.
- Config huan luyen: ban sao configs/yolo11n_640.yaml chi doi `experiment` va `dataset_version`; train/val giu nguyen.

    python w10_hn_build.py --yolo-dir /tmp/e1data/e1-yolo-v1 --manifest <tools>/data/manifests/neg_commons_v1.csv \
        --config <tools>/configs/yolo11n_640.yaml --out-dir /tmp/e1data/e1-yolo-v1-hn --out-config /tmp/yolo11n_640_hn.yaml
"""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import w10_neg_public as npub  # noqa: E402
import w9_neg_fbdsv as fb  # noqa: E402

LOG = logging.getLogger("w10_hn_build")
STRIDE = 10


def list_sha(paths: list[Path]) -> str:
    return hashlib.sha256("\n".join(sorted(p.name for p in paths)).encode("utf-8")).hexdigest()


def extract_frames(video: Path, dst_dir: Path, prefix: str, stride: int = STRIDE) -> list[Path]:
    """Frame co chi so chia het cho stride (0, stride, 2*stride, ...), JPEG chat luong cao (-q:v 2)."""
    tmp = dst_dir / f"_{prefix}"
    tmp.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", str(video), "-vf", f"select='not(mod(n\\,{stride}))'",
                    "-vsync", "vfr", "-q:v", "2", str(tmp / "%06d.jpg")], check=True, timeout=fb.CMD_TIMEOUT_S * 4)
    out = []
    for k, p in enumerate(sorted(tmp.glob("*.jpg"))):
        q = dst_dir / f"{prefix}_{k * stride:06d}.jpg"
        p.rename(q); out.append(q)
    tmp.rmdir()
    return out


def derive_config(base: Path, out: Path) -> dict:
    import yaml
    cfg = yaml.safe_load(base.read_text(encoding="utf-8"))
    new = {**cfg, "experiment": cfg["experiment"] + "_hn", "dataset_version": "e1-yolo-v1-hn"}
    if new["train"] != cfg["train"] or new["val"] != cfg["val"] or new["model"] != cfg["model"]:
        raise SystemExit("config -hn khac config goc ngoai experiment/dataset_version")
    out.write_text(yaml.safe_dump(new, allow_unicode=True, sort_keys=False), encoding="utf-8")
    return new


def build(yolo_dir: Path, manifests: list[Path], out_dir: Path, work: Path, prepare=npub.prepare) -> dict:
    if (yolo_dir / "images" / "test").exists():
        raise SystemExit("e1-yolo-v1 co images/test: test phai khoa")
    train_rows = npub.read_manifest(manifests, "neg_train")
    eval_titles = set()
    for p in manifests:
        try:
            eval_titles |= {r["title"] for r in npub.read_manifest([p], "neg_eval")}
        except SystemExit:
            pass
    clash = {r["title"] for r in train_rows} & eval_titles
    if clash:
        raise SystemExit(f"clip vua neg_train vua neg_eval: {sorted(clash)[:3]}")
    if out_dir.exists():
        shutil.rmtree(out_dir)
    shutil.copytree(yolo_dir, out_dir)
    tr_img, tr_lab = out_dir / "images" / "train", out_dir / "labels" / "train"
    n_train0 = len(list(tr_img.glob("*.jpg")))
    val0 = list_sha(list((yolo_dir / "images" / "val").glob("*.jpg")))
    work.mkdir(parents=True, exist_ok=True)
    clips, added = [], 0
    for r in train_rows:
        c = prepare(r, work)
        frames = extract_frames(c["path"], tr_img, f"neg_{c['key']}")
        for f in frames:
            (tr_lab / (f.stem + ".txt")).write_text("", encoding="utf-8")
        c["path"].unlink()
        added += len(frames)
        clips.append({"title": c["title"], "key": c["key"], "manifest": c["manifest"], "sha256": c["sha256"], "frames_video": c["out"]["frames"],
                      "frames_added": len(frames)})
        LOG.info("%s: %d frame", c["title"], len(frames))
    n_train1 = len(list(tr_img.glob("*.jpg")))
    if n_train1 != n_train0 + added:
        raise SystemExit(f"so anh train {n_train1} != {n_train0} + {added}")
    if list_sha(list((out_dir / "images" / "val").glob("*.jpg"))) != val0:
        raise SystemExit("danh sach anh val bi doi")
    card_path = out_dir / "dataset_card.json"
    parent = json.loads(card_path.read_text(encoding="utf-8"))
    card = {**parent, "dataset_version": "e1-yolo-v1-hn", "parent": {"dataset_version": parent.get("dataset_version"),
            "content_fingerprint_sha256": parent.get("content_fingerprint_sha256")},
            "hard_negative": {"source": "wikimedia_commons", "split": "neg_train", "stride": STRIDE, "clips": len(clips), "frames_added": added,
                              "minutes": round(sum(c["frames_video"] for c in clips) / 30 / 60, 2), "manifests": [p.name for p in manifests],
                              "train_images_before": n_train0, "train_images_after": n_train1, "val_list_sha256": val0, "per_clip": clips}}
    card_path.write_text(json.dumps(card, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (out_dir / "dataset_card_hn.json").write_text(json.dumps(card["hard_negative"], indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return card["hard_negative"]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--yolo-dir", type=Path, required=True)
    ap.add_argument("--manifest", type=Path, nargs="+", required=True)
    ap.add_argument("--config", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, required=True)
    ap.add_argument("--out-config", type=Path, required=True)
    ap.add_argument("--work", type=Path, default=Path("/tmp/e1_hn_work"))
    ap.add_argument("--evidence", type=Path, default=None, help="chep dataset_card_hn.json vao day (Output)")
    ap.add_argument("--local-dir", type=Path, default=None, help="ban sao tep goc Commons (<key>.src, dataset e1-commons-neg)")
    a = ap.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", datefmt="%H:%M:%S", stream=sys.stdout, force=True)
    if not shutil.which("ffmpeg"):
        raise SystemExit("can ffmpeg")
    derive_config(a.config, a.out_config)
    import functools
    st = build(a.yolo_dir, a.manifest, a.out_dir, a.work, prepare=functools.partial(npub.prepare, local=a.local_dir))
    shutil.rmtree(a.work, ignore_errors=True)
    if a.evidence:
        a.evidence.mkdir(parents=True, exist_ok=True)
        shutil.copy2(a.out_dir / "dataset_card_hn.json", a.evidence / "dataset_card_hn.json")
        shutil.copy2(a.out_config, a.evidence / a.out_config.name)
    LOG.info("e1-yolo-v1-hn: %d clip, %d frame them, train %d -> %d", st["clips"], st["frames_added"], st["train_images_before"], st["train_images_after"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
