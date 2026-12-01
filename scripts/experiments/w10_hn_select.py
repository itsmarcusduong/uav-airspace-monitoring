#!/usr/bin/env python3
"""W10-02 (#158): ap luat ADR-0011 muc 4 (cach do trong docs/w10/hn_experiment.md muc 3) len ket qua run 22, ngoai Kaggle.

    python scripts/experiments/w10_hn_select.py --run22 results/W10/kaggle_run_22 \
        --v1-commons results/W10/kaggle_run_21/w10_neg_commons --out results/W10/hn

Moc v1 (seed trung vi s20261030):
- mAP@0.5:0.95 trung binh 3 seed: results/W05/seed_comparison.csv (yolo11n_640);
- recall Drone, event recall R1: results/W09/benchmark/benchmark_summary.json accuracy.C0 (run 18, cung pipeline C0);
- frame co Drone tren neg_eval: run 19b3 (FBD-SV) + run 21 (Commons) - phai cung tap clip voi -hn.
"""
from __future__ import annotations

import argparse
import csv
import json
import logging
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1].parent
LOG = logging.getLogger("w10_hn_select")
SEEDS = [20261013, 20261029, 20261030]
V1_FBDSV = ROOT / "results/W09/kaggle_run_19/w9_neg_fbdsv"


def rj(p: Path) -> dict:
    return json.loads(p.read_text(encoding="utf-8"))


def v1_map_mean() -> float:
    rows = [r for r in csv.DictReader((ROOT / "results/W05/seed_comparison.csv").open(encoding="utf-8")) if r["family"] == "yolo11n_640"]
    if sorted(int(r["seed"]) for r in rows) != SEEDS:
        raise SystemExit("seed_comparison.csv khong co du 3 seed v1")
    return round(statistics.mean(float(r["map50_95"]) for r in rows), 5)


def neg_counts(dirs: list[Path]) -> dict:
    """Tong frame va frame co Drone (conf >= 0,25) tren cac nguon; kem danh sach clip de doi chieu hai ben."""
    frames = drone = 0
    clips: set[str] = set()
    for d in dirs:
        s = rj(d / "neg_summary.json")
        frames += s["frames"]; drone += s["frames_drone_det_conf025"]
        with (d / "per_clip.csv").open(encoding="utf-8") as fh:
            clips |= {r.get("clip") or r.get("title") for r in csv.DictReader(fh)}
    return {"frames": frames, "drone_frames": drone, "frac": round(drone / frames, 5) if frames else None, "clips": clips}


def decide(v1: dict, hn: dict) -> dict:
    """v1/hn: map_mean, drone_recall, r1_detected, r1_events, neg (neg_counts). Dieu kien ADR-0011 muc 4."""
    red = 1 - hn["neg"]["drone_frames"] / v1["neg"]["drone_frames"] if v1["neg"]["drone_frames"] else None
    cond = {
        "1_map_mean_drop_le_0.01": {"v1": v1["map_mean"], "hn": hn["map_mean"], "pass": hn["map_mean"] >= v1["map_mean"] - 0.01},
        "2_drone_recall_drop_le_0.02": {"v1": v1["drone_recall"], "hn": hn["drone_recall"], "pass": hn["drone_recall"] >= v1["drone_recall"] - 0.02},
        "3_r1_event_recall_not_lower": {"v1": f"{v1['r1_detected']}/{v1['r1_events']}", "hn": f"{hn['r1_detected']}/{hn['r1_events']}",
                                        "pass": hn["r1_events"] == v1["r1_events"] and hn["r1_detected"] >= v1["r1_detected"]},
        "4_neg_eval_drone_frames_reduction_ge_30pct": {"v1": v1["neg"]["drone_frames"], "hn": hn["neg"]["drone_frames"],
                                                        "reduction": round(red, 4) if red is not None else None, "pass": red is not None and red >= 0.30},
    }
    return {"conditions": cond, "choose_hn": all(c["pass"] for c in cond.values())}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run22", type=Path, required=True)
    ap.add_argument("--v1-commons", type=Path, nargs="+", required=True, help="thu muc neg_summary cua v1 tren Commons (run 21)")
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    sys.path.insert(0, str(ROOT / "scripts/experiments"))
    import w9_bench_select as bs  # noqa: E402
    import yaml  # noqa: E402
    import w7_postproc as w7  # noqa: E402
    rois = [r for r in yaml.safe_load((ROOT / "configs/roi_w6.yaml").read_text(encoding="utf-8"))["rois"] if r["name"] == "center_hex"]
    acfg = yaml.safe_load((ROOT / "configs/alert_e1.yaml").read_text(encoding="utf-8"))
    with w7.NEG.open(encoding="utf-8-sig") as fh:                                  # 40 anh loi nhan (giong w9_bench_select)
        ignore = {f"{r['video_id']}_f{int(r['frame']):05d}" for r in csv.DictReader(fh)}
    per = {}
    for s in SEEDS:
        exp = f"yolo11n_640_hn_s{s}"
        m = rj(next((a.run22 / f"train_{exp}").glob("*_val_metrics.json")))["overall"]
        wsha = rj(a.run22 / f"w10_hn_s{s}_val" / "inputs.json")["weights_sha256"]     # weights -hn cua seed nay (khong phai v1)
        acc = bs.accuracy(a.run22 / f"w10_hn_s{s}_val", rois, acfg, ignore, expect_sha=wsha)
        neg = neg_counts([a.run22 / f"w10_hn_s{s}_fbdsv", a.run22 / f"w10_hn_s{s}_commons"])
        per[s] = {"map50_95": m["map50_95"], "map50": m["map50"], **acc, "neg": neg}
    rep = sorted(SEEDS, key=lambda s: per[s]["map50_95"])[1]                   # seed trung vi (ADR-0007)
    bench = rj(ROOT / "results/W09/benchmark/benchmark_summary.json")["accuracy"]["C0"]
    v1neg = neg_counts([V1_FBDSV, *a.v1_commons])
    if v1neg["clips"] != per[rep]["neg"]["clips"]:
        raise SystemExit("tap clip neg_eval cua v1 va -hn khac nhau - khong so sanh duoc")
    v1 = {"map_mean": v1_map_mean(), "drone_recall": bench["drone_recall"], "r1_detected": bench["r1_detected"], "r1_events": bench["r1_events"], "neg": v1neg}
    hn = {"map_mean": round(statistics.mean(per[s]["map50_95"] for s in SEEDS), 5), **{k: per[rep][k] for k in ("drone_recall", "r1_detected", "r1_events")},
          "neg": per[rep]["neg"]}
    d = decide(v1, hn)
    out = {"rule": "ADR-0011 muc 4; docs/w10/hn_experiment.md muc 3", "representative_seed": rep, **d,
           "per_seed": {str(s): {k: v for k, v in per[s].items() if k != "neg"} | {"neg_frames": per[s]["neg"]["frames"],
                                                                                     "neg_drone_frames": per[s]["neg"]["drone_frames"]} for s in SEEDS},
           "v1": {k: v for k, v in v1.items() if k != "neg"} | {"neg_frames": v1neg["frames"], "neg_drone_frames": v1neg["drone_frames"]}}
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "hn_decision.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    LOG.info("seed dai dien %s, chon -hn: %s", rep, d["choose_hn"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
