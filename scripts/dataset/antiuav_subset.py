#!/usr/bin/env python3
"""W11 (#187, W11_PLAN G4): tach ban con test RGB cua Anti-UAV300 tu zip Quang tai tay (Google Drive chan gdown tu Kaggle).

Dung CUNG ham tim chuoi va doc nhan voi job run 27 (scripts/kaggle/w11_ood.py: plan_antiuav, parse_antiuav): chi giu thu muc
test co dung mot video va mot json ten chua "visible"/"rgb"; kiem nhan ngay tren may; frame exist = 1 ma gt_rect hong duoc LIET KE vao manifest
(excluded_invalid_frames, G6) de job loai dung cac frame do, khong sua nhan. Chep giu nguyen duong dan tuong doi, ghi ANTIUAV300_SUBSET_MANIFEST.json (SHA-256 zip goc va tung
tep) de job Kaggle kiem lai. Ban con chi dung cho danh gia noi bo (#188); dataset Kaggle phai de Private.

    python scripts/dataset/antiuav_subset.py --zip <Anti-UAV300.zip> --out <thu_muc_ban_con>
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import logging
import shutil
import sys
from pathlib import Path, PurePosixPath

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kaggle"))
import w11_ood as ood  # noqa: E402

LOG = logging.getLogger("antiuav_subset")


def build(src: Path, out: Path) -> dict:
    if out.exists() and any(out.iterdir()):
        raise SystemExit(f"{out} da co tep; chon thu muc trong")
    out.mkdir(parents=True, exist_ok=True)
    LOG.info("SHA-256 %s ...", src.name)
    src_info = {"name": src.name, "bytes": src.stat().st_size, "sha256": ood.digest(src)} if src.is_file() else {"name": src.name, "bytes": None, "sha256": None}
    files, seqs, excl = [], [], {}
    with ood.open_archive(src) as z:
        items = ood.plan_antiuav(z)
        for k, it in enumerate(items, 1):
            js = json.loads(z.read(it["label"]).decode("utf-8"))
            bad = ood.invalid_frames(js)                     # G6: liet ke frame exist = 1 ma hop hong, khong sua nhan
            if bad:
                excl[PurePosixPath(it["label"]).as_posix()] = bad
                LOG.warning("%s: %d frame exist=1 nhung gt_rect hong (loai theo G6): %s", it["label"], len(bad), bad[:10])
            lab = ood.parse_antiuav(js, it["label"], frozenset(bad))
            for name in (it["video"], it["label"]):
                dst = out / PurePosixPath(name)
                dst.parent.mkdir(parents=True, exist_ok=True)
                with z.open(name) as s, dst.open("wb") as t:
                    shutil.copyfileobj(s, t, 1 << 22)
                files.append({"path": PurePosixPath(name).as_posix(), "bytes": dst.stat().st_size, "sha256": ood.digest(dst)})
            seqs.append({"group": it["group"], "video": it["video"], "label": it["label"], "frames_labelled": len(lab),
                         "frames_exist": sum(e == 1 for e, _ in lab), "frames_invalid_excluded": len(bad)})
            LOG.info("%d/%d %s: %d frame nhan", k, len(items), it["group"], len(lab))
    man = {"source": src_info, "created": dt.datetime.now().isoformat(timespec="seconds"), "rule": "docs/w11/W11_PLAN.md G4, G6; license #188",
           "excluded_invalid_frames": excl, "excluded_invalid_frames_total": sum(len(v) for v in excl.values()),
           "sequences": seqs, "files": files}
    (out / ood.MANIFEST).write_text(json.dumps(man, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    ood.verify_subset(out)
    LOG.info("xong: %d chuoi, %d tep, %.1f MB -> %s", len(seqs), len(files), sum(f["bytes"] for f in files) / 2**20, out)
    return man


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--zip", type=Path, required=True, help="zip Anti-UAV300 tai tu link chinh thuc (hoac thu muc da giai nen)")
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    build(a.zip, a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
