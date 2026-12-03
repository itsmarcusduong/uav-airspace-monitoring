#!/usr/bin/env python3
"""W11 muc D (#187) - PHAN TICH THAM DO sau khi thay chi so OOD dang ky truoc (khong dung de chon hay doi luat).

Cau hoi: AP@0.5 / recall Drone gan 0 tren UAVDB la vi mo hinh khong thay UAV, hay vi hop du doan khac quy uoc hop nhan
(UAVDB dung hop vuong "trajectory-guided adaptable"), hay vi sai lop? Do tren du doan da luu (khong anh):
- center_hit: tam hop GT nam trong mot hop du doan conf >= 0,25 (bat ky lop), va lop cua du doan conf cao nhat chua tam;
- best_iou: IoU lon nhat giua GT va moi du doan (moi conf);
- size_ratio: canh dai du doan / canh dai GT, voi du doan conf cao nhat chua tam GT;
- theo nhom (bo/camera).

    python scripts/experiments/w11_ood_explore.py --dir results/W11/kaggle_run_27d/w11_ood/uavdb --out results/W11/ood
"""
from __future__ import annotations

import argparse
import json
import statistics as stx
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from w10_test_metrics import CLASSES, iou  # noqa: E402
from w11_ood_metrics import OP, load  # noqa: E402


def explore(d: Path) -> dict:
    imgs, gt, pr = load(d)
    grp = {r["image_id"]: r["group"] for r in imgs}
    n = hit = 0
    hit_cls, by_grp, best, ratio = Counter(), defaultdict(lambda: [0, 0]), [], []
    for r in imgs:
        i = r["image_id"]
        for g in gt[i]:
            n += 1
            cx, cy = g[0] + g[2] / 2, g[1] + g[3] / 2
            inside = [p for p in pr[i] if p[1] >= OP and p[2][0] <= cx <= p[2][0] + p[2][2] and p[2][1] <= cy <= p[2][1] + p[2][3]]
            by_grp[grp[i]][0] += 1
            if inside:
                top = max(inside, key=lambda p: p[1])
                hit += 1; hit_cls[CLASSES[top[0]]] += 1; by_grp[grp[i]][1] += 1
                ratio.append(max(top[2][2], top[2][3]) / max(g[2], g[3]))
            best.append(max([iou(p[2], g) for p in pr[i]] or [0.0]))
    q = lambda xs, f: sorted(xs)[min(len(xs) - 1, int(f * len(xs)))] if xs else None  # noqa: E731
    return {"note": "tham do, sau khi xem chi so dang ky; khong doi luat", "gt_boxes": n,
            "gt_side_px": {"median": stx.median([max(g[2], g[3]) for v in gt.values() for g in v])},
            "center_hit_at_0.25": {"count": hit, "frac": round(hit / n, 6) if n else None, "top_class": dict(hit_cls)},
            "best_iou_any_conf": {"median": round(stx.median(best), 4), "frac_ge_0.3": round(sum(b >= 0.3 for b in best) / n, 6),
                                  "frac_ge_0.5": round(sum(b >= 0.5 for b in best) / n, 6)},
            "size_ratio_pred_over_gt": {"median": round(stx.median(ratio), 3) if ratio else None, "p10": q(ratio, 0.1), "p90": q(ratio, 0.9)},
            "center_hit_by_group": {k: {"gt": v[0], "frac": round(v[1] / v[0], 4)} for k, v in sorted(by_grp.items())}}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    res = explore(a.dir)
    a.out.mkdir(parents=True, exist_ok=True)
    name = f"ood_explore_{a.dir.name}.json"
    (a.out / name).write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False)[:600])
    return 0


if __name__ == "__main__":
    sys.exit(main())
