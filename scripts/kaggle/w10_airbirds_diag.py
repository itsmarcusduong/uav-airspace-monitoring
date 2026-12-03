#!/usr/bin/env python3
"""W10 (#157) chan doan sau run 23 (THAM DO, khong doi so do): vi sao 97,7% frame AirBirds co detection Drone conf >= 0,25.

Lay anh dau, giua, cuoi cua N chuoi chinh da giu (deu tren cac phan, thu tu chain_id), chay detector C0 (conf 0,1), ghi
toa do moi hop Drone (tren frame 640x512 va quy doi ve anh goc 1920x1080). KHONG ghi anh (CC BY-NC-SA 4.0).

    python w10_airbirds_diag.py --tools <tools> --weights best.pt --weights-sha <sha> --chains 60 --out /kaggle/working
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tools", type=Path, required=True)
    ap.add_argument("--weights", type=Path, required=True)
    ap.add_argument("--weights-sha", required=True)
    ap.add_argument("--chains", type=int, default=60)
    ap.add_argument("--out", type=Path, default=Path("/kaggle/working"))
    a = ap.parse_args(argv)
    for sub in ("scripts/pipeline", "scripts/kaggle"):
        sys.path.insert(0, str(a.tools / sub))
    import e1pipe  # noqa: E402
    import w10_neg_airbirds as nb  # noqa: E402
    from w9_neg_fbdsv import sha256  # noqa: E402
    if sha256(a.weights) != a.weights_sha:
        raise SystemExit("SHA-256 weights khac")
    plan, info = nb.load_plan(a.tools, [0, 1, 2, 3, 4])
    main_chains = [c for c in plan if c["main"]]
    step = max(1, len(main_chains) // a.chains)
    pick = main_chains[::step][: a.chains]
    det = e1pipe.UltralyticsDetector(str(a.weights), conf=0.1, iou=0.5, imgsz=640, device="0")
    x0, y0, cw, ch = nb.crop_box(1920, 1080)
    sx, sy = cw / nb.W, ch / nb.H
    rows, base = [], f"https://huggingface.co/datasets/{info['repo']}/resolve/{info['revision']}"
    zips = {}
    for c in pick:
        rz = zips.setdefault(c["part"], nb.RemoteZip(f"{base}/images{c['part']}.zip"))
        es = c["images"]
        for k in sorted({0, (len(es) - 1) // 2, len(es) - 1}):
            e = es[k]
            out = det(nb.to_frame(rz.entry(e)))
            for x1, y1, x2, y2, s, cl in out:
                rows.append({"chain_id": c["chain_id"], "part": c["part"], "name": e["name"], "seq": k, "cls": int(cl), "conf": round(float(s), 4),
                             "x1": round(float(x1), 1), "y1": round(float(y1), 1), "x2": round(float(x2), 1), "y2": round(float(y2), 1),
                             "orig_x1": round(x0 + float(x1) * sx), "orig_y1": round(y0 + float(y1) * sy),
                             "orig_x2": round(x0 + float(x2) * sx), "orig_y2": round(y0 + float(y2) * sy)})
    ev = a.out / "w10_airbirds_diag"; ev.mkdir(parents=True, exist_ok=True)
    with (ev / "detections.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]) if rows else ["chain_id"]); w.writeheader(); w.writerows(rows)
    drone = [r for r in rows if r["cls"] == 2 and r["conf"] >= 0.25]
    summ = {"chains": len(pick), "images": sum(len({0, (len(c['images']) - 1) // 2, len(c['images']) - 1}) for c in pick),
            "detections": len(rows), "drone_conf025": len(drone), "weights_sha256": a.weights_sha, "note": "tham do sau run 23; khong co anh"}
    (ev / "summary.json").write_text(json.dumps(summ, indent=2) + "\n", encoding="utf-8")
    print("PASS w10 airbirds diag:", json.dumps(summ))
    return 0


if __name__ == "__main__":
    sys.exit(main())
