#!/usr/bin/env python3
"""W10-01 (#157): chi muc AirBirds tu muc luc zip tren Hugging Face, KHONG tai anh (docs/w10/neg_sources_v2_protocol.md muc 3, 3b).

Chi doc phan cuoi tep images<k>.zip (EOCD zip64 + muc luc, khoang 1 MB) bang HTTP Range tai revision co dinh, roi ap quy tac
chuoi muc 3b len ten tep. Dau ra chi la ten tep, vi tri trong zip va chuoi: khong co anh, khong co nhan (CC BY-NC-SA 4.0,
khong phan phoi lai du lieu).

    python scripts/dataset/airbirds_index.py index --parts 0 1 2 3 --out data/manifests/airbirds
    python scripts/dataset/airbirds_index.py screen-html --index data/manifests/airbirds --parts 0 1 2 3 --sens-parts 0 --sens-limit 200 \
        --out docs/w10/screening/sang_loc_airbirds_v1.html
    python scripts/dataset/airbirds_index.py finalize --index data/manifests/airbirds \
        --screens neg_airbirds_screen_quang.csv neg_airbirds_screen_an.csv --out data/manifests/airbirds/airbirds_keep_v1.csv

Quy tac (muc 3b, dat truoc khi xem anh):
  1. chi ten `images<k>/Dxx_<YYYYMMDDhhmmss>_<frame>.png`; bo ten chi co so;
  2. chuoi = cung `Dxx_<thoi diem>`, sap theo frame; khoang cach > 25 frame thi bat dau chuoi moi;
  3. so do chinh: chuoi >= 10 anh; phan tich do nhay: chuoi >= 3 anh (chi bao cao).
Phan k chi dung theo thu tu 0, 1, 2, ... (khong chon theo noi dung).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import logging
import re
import struct
import sys
import time
import urllib.error
import urllib.request
from collections import defaultdict
from pathlib import Path

LOG = logging.getLogger("airbirds_index")
REPO = "auniquesun/AirBirds"
REVISION = "731763887c6966e467f98d3e6426438ece52988b"
NAME_RE = re.compile(r"^images(\d+)/(D\d{2})_(\d{14})_(\d+)\.png$")
GAP = 25
MAIN_MIN, SENS_MIN = 10, 3
UA = "e1-uav-thesis/1.0 (PTIT; research; airbirds_index.py)"


def url(part: int, kind: str = "images", revision: str = REVISION) -> str:
    return f"https://huggingface.co/datasets/{REPO}/resolve/{revision}/{kind}{part}.zip"


def http_range(u: str, start: int, end: int | None = None, opener=None, tries: int = 5, sleep=time.sleep) -> tuple[bytes, dict]:
    """Doc byte [start, end] (end=None: toi het; start < 0: |start| byte cuoi). Thu lai khi 429/5xx/loi mang."""
    opener = opener or urllib.request.urlopen
    rng = f"bytes={start}-" if end is None and start >= 0 else (f"bytes={start}" if start < 0 else f"bytes={start}-{end}")
    for k in range(tries):
        try:
            with opener(urllib.request.Request(u, headers={"Range": rng, "User-Agent": UA}), timeout=120) as r:
                if r.status != 206:
                    raise ValueError(f"may chu khong tra 206 cho Range (status {r.status})")
                return r.read(), {k2.lower(): v for k2, v in r.headers.items()}
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or k == tries - 1:
                raise
            wait = float(e.headers.get("Retry-After") or 5 * 2 ** k)
        except urllib.error.URLError:
            if k == tries - 1:
                raise
            wait = 5 * 2 ** k
        LOG.warning("Range %s loi, thu lai sau %.0f s", rng, wait)
        sleep(wait)
    raise RuntimeError("khong toi day")


# ----------------------------------------------------------------------------- muc luc zip (zip64)
def parse_eocd(tail: bytes, total: int) -> tuple[int, int, int]:
    """Tra ve (so muc, kich thuoc muc luc, vi tri muc luc) tu phan cuoi tep. Ho tro zip64."""
    i = tail.rfind(b"PK\x05\x06")
    if i < 0:
        raise ValueError("khong thay EOCD")
    n, size, off = struct.unpack("<HII", tail[i + 10:i + 20])
    if n == 0xFFFF or size == 0xFFFFFFFF or off == 0xFFFFFFFF:
        j = tail.rfind(b"PK\x06\x07", 0, i)
        if j < 0:
            raise ValueError("zip64 nhung khong thay locator")
        z64 = struct.unpack("<Q", tail[j + 8:j + 16])[0]
        k = z64 - (total - len(tail))
        if not (0 <= k < len(tail)) or tail[k:k + 4] != b"PK\x06\x06":
            raise ValueError("zip64 EOCD nam ngoai phan cuoi da doc")
        n, size, off = struct.unpack("<QQQ", tail[k + 32:k + 56])
    return n, size, off


def parse_central(cd: bytes) -> list[dict]:
    out, p = [], 0
    while p < len(cd):
        if cd[p:p + 4] != b"PK\x01\x02":
            raise ValueError(f"muc luc hong o byte {p}")
        (method, _t, _d, crc, csize, usize, nlen, xlen, clen) = struct.unpack("<HHHIIIHHH", cd[p + 10:p + 34])
        local = struct.unpack("<I", cd[p + 42:p + 46])[0]
        name = cd[p + 46:p + 46 + nlen].decode("utf-8")
        extra = cd[p + 46 + nlen:p + 46 + nlen + xlen]
        q = 0
        while q + 4 <= len(extra):                         # zip64 extra: chi chua cac truong dang 0xFFFFFFFF, theo thu tu
            hid, hl = struct.unpack("<HH", extra[q:q + 4]); body = extra[q + 4:q + 4 + hl]
            if hid == 0x0001:
                vals, r = [], 0
                for need in (usize == 0xFFFFFFFF, csize == 0xFFFFFFFF, local == 0xFFFFFFFF):
                    if need:
                        vals.append(struct.unpack("<Q", body[r:r + 8])[0]); r += 8
                    else:
                        vals.append(None)
                usize = vals[0] if vals[0] is not None else usize
                csize = vals[1] if vals[1] is not None else csize
                local = vals[2] if vals[2] is not None else local
            q += 4 + hl
        out.append({"name": name, "method": method, "crc32": f"{crc:08x}", "csize": csize, "usize": usize, "offset": local})
        p += 46 + nlen + xlen + clen
    return out


def read_index(part: int, opener=None, revision: str = REVISION) -> tuple[list[dict], dict]:
    u = url(part, revision=revision)
    tail, h = http_range(u, -(1 << 16), opener=opener)
    total = int(h["content-range"].rsplit("/", 1)[1])
    n, size, off = parse_eocd(tail, total)
    cd, _ = http_range(u, off, off + size - 1, opener=opener)
    ents = parse_central(cd)
    if len(ents) != n:
        raise ValueError(f"images{part}.zip: {len(ents)} muc != EOCD {n}")
    info = {"part": part, "url": u, "revision": revision, "bytes": total, "entries": n, "central_dir_bytes": size,
            "central_dir_sha256": hashlib.sha256(cd).hexdigest(), "x_linked_etag": h.get("x-linked-etag", "").strip('"'),
            "etag": h.get("etag", "").strip('"')}
    return ents, info


# ----------------------------------------------------------------------------- chuoi
def parse_name(name: str):
    m = NAME_RE.match(name)
    return None if not m else {"part": int(m.group(1)), "camera": m.group(2), "ts": m.group(3), "frame": int(m.group(4))}


def make_chains(entries: list[dict], gap: int = GAP) -> list[dict]:
    """entries: muc zip da parse_name. Tra ve danh sach chuoi (theo camera, thoi diem, frame dau)."""
    by = defaultdict(list)
    for e in entries:
        by[(e["camera"], e["ts"])].append(e)
    out = []
    for (cam, ts), es in sorted(by.items()):
        es.sort(key=lambda e: e["frame"])
        cur = [es[0]]
        for e in es[1:]:
            if e["frame"] == cur[-1]["frame"]:
                raise ValueError(f"trung frame {cam}_{ts}_{e['frame']}")
            if e["frame"] - cur[-1]["frame"] > gap:
                out.append(cur); cur = [e]
            else:
                cur.append(e)
        out.append(cur)
    chains = []
    for es in out:
        f0 = es[0]
        chains.append({"chain_id": f"p{f0['part']}_{f0['camera']}_{f0['ts']}_{f0['frame']:07d}", "part": f0["part"], "camera": f0["camera"],
                       "ts": f0["ts"], "first_frame": f0["frame"], "last_frame": es[-1]["frame"], "n_images": len(es),
                       "max_gap": max((b["frame"] - a["frame"] for a, b in zip(es, es[1:])), default=0),
                       "main": len(es) >= MAIN_MIN, "sens": len(es) >= SENS_MIN, "images": es})
    return chains


def screen_samples(ch: dict) -> list[dict]:
    """Anh dau, giua, cuoi cua chuoi (muc 3: sang loc mau)."""
    es = ch["images"]
    idx = sorted({0, (len(es) - 1) // 2, len(es) - 1})
    return [es[i] for i in idx]


def cmd_index(a) -> int:
    a.out.mkdir(parents=True, exist_ok=True)
    infos, chains_all, skipped = [], [], {}
    for part in a.parts:
        ents, info = read_index(part, revision=a.revision)
        files = [e for e in ents if not e["name"].endswith("/")]
        named = []
        for e in files:
            p = parse_name(e["name"])
            if p is None:
                continue
            if p["part"] != part:
                raise ValueError(f"{e['name']} nam trong images{part}.zip")
            if e["method"] not in (0, 8):
                raise ValueError(f"{e['name']}: nen kieu {e['method']} chua ho tro")
            named.append({**e, **p})
        ch = make_chains(named)
        skipped[part] = len(files) - len(named)
        info.update({"files": len(files), "named": len(named), "unnamed_skipped": skipped[part], "chains": len(ch),
                     "chains_main": sum(c["main"] for c in ch), "images_main": sum(c["n_images"] for c in ch if c["main"]),
                     "chains_sens": sum(c["sens"] for c in ch), "images_sens": sum(c["n_images"] for c in ch if c["sens"])})
        LOG.info("images%d.zip: %d tep, %d co ten thoi gian, %d chuoi; chinh %d chuoi / %d anh; do nhay %d / %d", part, info["files"],
                 info["named"], info["chains"], info["chains_main"], info["images_main"], info["chains_sens"], info["images_sens"])
        infos.append(info); chains_all += ch
    keep = [c for c in chains_all if c["sens"]]
    with (a.out / "airbirds_chains_v1.csv").open("w", newline="", encoding="utf-8") as fh:
        f = ["chain_id", "part", "camera", "ts", "first_frame", "last_frame", "n_images", "max_gap", "main", "sens", "seconds_5fps"]
        w = csv.DictWriter(fh, fieldnames=f); w.writeheader()
        for c in keep:
            w.writerow({**{k: c[k] for k in f if k != "seconds_5fps"}, "seconds_5fps": c["n_images"] / 5})
    with (a.out / "airbirds_images_v1.csv").open("w", newline="", encoding="utf-8") as fh:
        f = ["chain_id", "seq", "name", "frame", "offset", "csize", "usize", "method", "crc32", "screen_sample"]
        w = csv.DictWriter(fh, fieldnames=f); w.writeheader()
        for c in keep:
            smp = {e["name"] for e in screen_samples(c)}
            for i, e in enumerate(c["images"]):
                w.writerow({"chain_id": c["chain_id"], "seq": i, **{k: e[k] for k in ("name", "frame", "offset", "csize", "usize", "method", "crc32")},
                            "screen_sample": e["name"] in smp})
    summ = {"repo": REPO, "revision": a.revision, "rule": "docs/w10/neg_sources_v2_protocol.md muc 3b", "gap_frames": GAP,
            "main_min_images": MAIN_MIN, "sens_min_images": SENS_MIN, "parts": infos,
            "note": "chi ten tep va vi tri trong zip; khong co anh, khong co nhan"}
    (a.out / "airbirds_index_v1.json").write_text(json.dumps(summ, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return 0


# ----------------------------------------------------------------------------- gop sang loc hai nguoi
def finalize(chains: list[dict], screens: list[list[dict]]) -> list[dict]:
    """Giu chuoi ca hai nguoi deu 'keep' (muc 3). Chuoi so do chinh (>= 10 anh) bat buoc co keep/reject trong ca hai tep;
    chuoi 3-9 anh (chi cho phan tich do nhay) chua co quyet dinh cua ca hai nguoi thi la 'unscreened' va khong dung."""
    dec = []
    for k, s in enumerate(screens):
        d = {r["chain_id"]: r["decision"].strip().lower() for r in s}
        bad = sorted(v for v in set(d.values()) if v not in ("keep", "reject"))
        if bad:
            raise SystemExit(f"tep sang loc {k + 1}: gia tri khong hop le {bad[:3]}")
        miss = [c["chain_id"] for c in chains if c["main"] and c["chain_id"] not in d]
        if miss:
            raise SystemExit(f"tep sang loc {k + 1}: {len(miss)} chuoi chinh chua co keep/reject (vd. {miss[:3]})")
        dec.append(d)
    out = []
    for c in chains:
        ds = [d.get(c["chain_id"], "") for d in dec]
        out.append({"chain_id": c["chain_id"], "part": c["part"], "n_images": c["n_images"], "main": c["main"],
                    **{f"decision_{k + 1}": v for k, v in enumerate(ds)}, "screened": all(ds),
                    "keep": all(v == "keep" for v in ds)})
    return out


def cmd_screen_html(a) -> int:
    """Nhung danh sach chuoi (ten tep + vi tri trong zip cua 3 anh mau) vao trang sang loc. Khong nhung anh."""
    with (a.index / "airbirds_chains_v1.csv").open(encoding="utf-8") as fh:
        chains = [r for r in csv.DictReader(fh) if int(r["part"]) in a.parts]
    with (a.index / "airbirds_images_v1.csv").open(encoding="utf-8") as fh:
        smp = defaultdict(list)
        for r in csv.DictReader(fh):
            if r["screen_sample"] == "True":
                smp[r["chain_id"]].append({"name": r["name"], "offset": int(r["offset"]), "csize": int(r["csize"]), "method": int(r["method"])})
    short = sorted((c for c in chains if c["main"] != "True" and int(c["part"]) in (a.sens_parts or [])),
                   key=lambda c: (int(c["part"]), c["chain_id"]))[: a.sens_limit or None]    # theo chain_id, khong theo noi dung
    sel = sorted((c for c in chains if c["main"] == "True"), key=lambda c: (int(c["part"]), c["chain_id"])) + short   # chuoi chinh truoc
    info = json.loads((a.index / "airbirds_index_v1.json").read_text(encoding="utf-8"))
    data = {"repo": REPO, "revision": info["revision"], "version": a.version,
            "chains": [{"id": c["chain_id"], "part": int(c["part"]), "n": int(c["n_images"]), "main": c["main"] == "True",
                        "samples": smp[c["chain_id"]]} for c in sel]}
    if any(len(c["samples"]) != 3 for c in data["chains"]):
        raise SystemExit("moi chuoi can dung 3 anh mau")
    tpl = a.template.read_text(encoding="utf-8")
    if tpl.count("/*__DATA__*/null") != 1:
        raise SystemExit("template thieu cho chen du lieu")
    a.out.write_text(tpl.replace("/*__DATA__*/null", json.dumps(data, ensure_ascii=False, separators=(",", ":"))), encoding="utf-8")
    LOG.info("%s: %d chuoi (%d chinh), phan %s, do nhay phan %s", a.out, len(sel), sum(c["main"] for c in data["chains"]), a.parts, a.sens_parts)
    return 0


def cmd_finalize(a) -> int:
    with (a.index / "airbirds_chains_v1.csv").open(encoding="utf-8") as fh:
        chains = [{**r, "part": int(r["part"]), "n_images": int(r["n_images"]), "main": r["main"] == "True"} for r in csv.DictReader(fh)]
    if a.parts:
        chains = [c for c in chains if c["part"] in a.parts]
    screens = []
    for p in a.screens:
        with p.open(encoding="utf-8-sig") as fh:
            screens.append(list(csv.DictReader(fh)))
    rows = finalize(chains, screens)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    with a.out.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    k = [r for r in rows if r["keep"]]
    LOG.info("giu %d/%d chuoi; chinh: %d chuoi, %.1f phut", len(k), len(rows), sum(r["main"] for r in k), sum(r["n_images"] for r in k if r["main"]) / 5 / 60)
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("index"); i.add_argument("--parts", type=int, nargs="+", required=True)
    i.add_argument("--revision", default=REVISION); i.add_argument("--out", type=Path, required=True)
    f = sub.add_parser("finalize"); f.add_argument("--index", type=Path, required=True)
    f.add_argument("--screens", type=Path, nargs=2, required=True); f.add_argument("--parts", type=int, nargs="*")
    f.add_argument("--out", type=Path, required=True)
    h = sub.add_parser("screen-html"); h.add_argument("--index", type=Path, required=True)
    h.add_argument("--parts", type=int, nargs="+", required=True); h.add_argument("--sens-parts", type=int, nargs="*", default=[])
    h.add_argument("--sens-limit", type=int, default=0, help="so chuoi 3-9 anh dau tien (theo chain_id) dua vao sang loc; 0 = tat ca")
    h.add_argument("--version", default="v1"); h.add_argument("--out", type=Path, required=True)
    h.add_argument("--template", type=Path, default=Path(__file__).resolve().parents[2] / "docs/w10/screening/airbirds_screen_template.html")
    a = ap.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    if a.cmd == "index":
        if a.parts != list(range(len(a.parts))):
            raise SystemExit("--parts phai la 0, 1, 2, ... lien tiep tu 0 (muc 3: theo thu tu, khong chon)")
        return cmd_index(a)
    if a.cmd == "screen-html":
        return cmd_screen_html(a)
    return cmd_finalize(a)


if __name__ == "__main__":
    sys.exit(main())
