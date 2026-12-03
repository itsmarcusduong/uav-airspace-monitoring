#!/usr/bin/env python3
"""W10-01 (#157): tai ban sao tep goc Commons (neg_train + neg_eval) tren may co Internet de tao dataset Kaggle rieng tu.

Ly do: upload.wikimedia.org tra HTTP 429 cho Kaggle (run 21, 30/11: "Too many requests ... less disruptive approach").
Tep goc giu nguyen (khong chuan hoa), dat ten <key>.src voi key = SHA-256(title)[:16] nhu w10_neg_public.prepare, kiem
SHA-1 voi cot `sha1` cua manifest. Job Kaggle (--local-dir) kiem lai SHA-1 truoc khi dung.

    python scripts/dataset/commons_download.py --manifest data/manifests/neg_commons_v1.csv data/manifests/neg_commons_v2.csv \
        --out D:/code_source/Do_an_tot_nghiep/data/raw/e1-commons-neg

Tai tuan tu, User-Agent rieng, cach nhau >= 1 giay, doi theo Retry-After khi 429. Chay lai thi bo qua tep da dung SHA-1.
Giay phep: moi tep giu giay phep Commons (CC0 / CC BY / CC BY-SA, cot license, artist) - dataset Kaggle de Private.
"""
from __future__ import annotations

import argparse
import csv
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kaggle"))
import w10_neg_public as npub  # noqa: E402

LOG = logging.getLogger("commons_download")
FIELDS = ["key", "title", "split", "manifest", "sha1", "bytes", "license", "license_url", "artist", "page"]


REQUIRED = ("title", "url", "sha1", "split", "duration_s")
SPLITS = ("neg_train", "neg_eval")


def read_rows(manifests: list[Path]) -> list[dict]:
    """Moi dong cua cac manifest (ca hai split). Bao loi, khong bo qua: thieu cot, split la, title trung (ke ca giua hai split).

    Ban truoc (PR #173) goi npub.read_manifest tung split va bat moi SystemExit de cho phep manifest chi co mot split; nhu
    vay cung nuot loi thieu cot va title trung (An review #173). Gio chi "khong co dong nao" cua ca bo manifest moi la loi
    tong; manifest chi co mot split van hop le.
    """
    rows, seen = [], {}
    for p in manifests:
        with p.open(encoding="utf-8") as fh:
            rd = csv.DictReader(fh)
            miss = [k for k in REQUIRED if k not in (rd.fieldnames or [])]
            if miss:
                raise SystemExit(f"{p.name}: thieu cot {miss} (can manifest da --finalize)")
            for i, r in enumerate(rd, 2):
                if r["split"] not in SPLITS:
                    raise SystemExit(f"{p.name} dong {i}: split {r['split']!r} khong thuoc {SPLITS}")
                if r["title"] in seen:
                    raise SystemExit(f"title trung: {r['title']} ({seen[r['title']]} va {p.name} dong {i})")
                seen[r["title"]] = f"{p.name} dong {i}"
                rows.append({**r, "_manifest": p.name, "_split": r["split"]})
    if not rows:
        raise SystemExit("manifest khong co dong nao")
    return rows


def run(manifests: list[Path], out: Path, download=npub.download) -> list[dict]:
    rows = read_rows(manifests)
    out.mkdir(parents=True, exist_ok=True)
    idx = []
    for i, r in enumerate(sorted(rows, key=lambda r: r["title"]), 1):
        key = npub.clip_key(r["title"])
        dst = out / f"{key}.src"
        if dst.is_file() and npub.sha1(dst) == r["sha1"]:
            LOG.info("%d/%d da co: %s", i, len(rows), r["title"])
        else:
            tmp = dst.with_suffix(".part")
            download(r["url"], tmp)
            got = npub.sha1(tmp)
            if got != r["sha1"]:
                tmp.unlink()
                raise SystemExit(f"{r['title']}: SHA-1 {got} khac manifest {r['sha1']}")
            tmp.replace(dst)
            LOG.info("%d/%d tai xong (%.1f MB): %s", i, len(rows), dst.stat().st_size / 1e6, r["title"])
        idx.append({"key": key, "title": r["title"], "split": r["_split"], "manifest": r["_manifest"], "sha1": r["sha1"],
                    "bytes": dst.stat().st_size, **{k: r.get(k, "") for k in ("license", "license_url", "artist", "page")}})
    with (out / "COMMONS_LOCAL_INDEX.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS); w.writeheader(); w.writerows(idx)
    LOG.info("xong: %d tep, %.1f MB trong %s", len(idx), sum(r["bytes"] for r in idx) / 1e6, out)
    return idx


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--manifest", type=Path, nargs="+", required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", datefmt="%H:%M:%S")
    run(a.manifest, a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
