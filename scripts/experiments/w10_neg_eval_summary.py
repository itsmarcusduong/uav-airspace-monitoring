#!/usr/bin/env python3
"""W10 (#157): tong hop neg_eval moi nguon voi mo hinh v1 s20261030, cau hinh C0 (ADR-0011 muc 2, 7; ADR-0018).

Chi doc ket qua da commit. Bao rieng tung nguon; dong tong ghi HAI so (khong gom / gom AirBirds, giao thuc 3b.5).
AirBirds: run 23 (dung giao thuc) la so chinh; run 23c (xoa chu OSD, sai lech 6.3) bao kem.

    python scripts/experiments/w10_neg_eval_summary.py --out results/W10/neg_eval
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/alert"))
SRC = {
    "fbd_sv_2024": "results/W09/kaggle_run_19/w9_neg_fbdsv/neg_summary.json",
    "svanstrom_val_nondrone": "results/W08/v2_verify/v2_verify.json",
    "svanstrom_test_nondrone": "results/W10/kaggle_run_24/w10_test/metrics/test_metrics.json",
    "wikimedia_commons_v1_v2": "results/W10/kaggle_run_21/w10_neg_commons/neg_summary.json",
    "airbirds_run23": "results/W10/kaggle_run_23/w10_neg_airbirds/neg_summary.json",
    "airbirds_run23c_osd_masked": "results/W10/kaggle_run_23c/w10_neg_airbirds/neg_summary.json",
}


def rj(rel: str) -> dict:
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def rows() -> list[dict]:
    out = []
    f = rj(SRC["fbd_sv_2024"])
    out.append({"source": "fbd_sv_2024", "minutes": f["minutes"], "r1": f["R1"]["false_alerts"], "r0": f["R0"]["false_alerts"],
                "frac_frames_drone": f["frac_frames_drone_det"], "file": SRC["fbd_sv_2024"]})
    v = rj(SRC["svanstrom_val_nondrone"])["runs"]["run17"]["alerts"]
    out.append({"source": "svanstrom_val_nondrone", "minutes": round(v["center_hex|center|R1"]["hours_nondrone"] * 60, 2),
                "r1": v["center_hex|center|R1"]["false_alerts_nondrone"], "r0": v["center_hex|center|R0"]["false_alerts_nondrone"],
                "frac_frames_drone": None, "file": SRC["svanstrom_val_nondrone"] + " (run 17 = cung pipeline C0)"})
    t = rj(SRC["svanstrom_test_nondrone"])["alerts"]
    out.append({"source": "svanstrom_test_nondrone", "minutes": round(t["hours_nondrone"] * 60, 2), "r1": t["R1"]["false_alerts_nondrone"],
                "r0": t["R0"]["false_alerts_nondrone"], "frac_frames_drone": None, "file": SRC["svanstrom_test_nondrone"]})
    c = rj(SRC["wikimedia_commons_v1_v2"])
    out.append({"source": "wikimedia_commons_v1_v2", "minutes": c["minutes"], "r1": c["R1"]["false_alerts"], "r0": c["R0"]["false_alerts"],
                "frac_frames_drone": c["frac_frames_drone_det"], "file": SRC["wikimedia_commons_v1_v2"]})
    for k in ("airbirds_run23", "airbirds_run23c_osd_masked"):
        a = rj(SRC[k])["models"]["v1_s20261030"]["main_ge10"]
        out.append({"source": k, "minutes": a["minutes"], "r1": a["R1"]["false_alerts"], "r0": a["R0"]["false_alerts"],
                    "frac_frames_drone": a["frac_frames_drone_det"], "file": SRC[k],
                    "exploratory": a.get("exploratory")})
    return out


def total(rs: list[dict], name: str) -> dict:
    import evaluate_alerts as ea
    m = sum(r["minutes"] for r in rs); k1 = sum(r["r1"] for r in rs); k0 = sum(r["r0"] for r in rs); h = m / 60
    return {"name": name, "sources": [r["source"] for r in rs], "minutes": round(m, 2), "ge_120_min": m >= 120,
            "R1": {"false_alerts": k1, "per_hour": round(k1 / h, 2), "per_hour_upper95": round(ea.poisson_upper(k1) / h, 2)},
            "R0": {"false_alerts": k0, "per_hour": round(k0 / h, 2), "per_hour_upper95": round(ea.poisson_upper(k0) / h, 2)}}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    rs = rows()
    base = [r for r in rs if not r["source"].startswith("airbirds")]
    res = {"model": "v1 yolo11n_640_s20261030 (a3de1e01...)", "config": "C0, ByteTrack-e1, R0/R1, ROI center_hex",
           "sources": rs, "total_without_airbirds": total(base, "khong gom AirBirds"),
           "total_with_airbirds_run23": total(base + [r for r in rs if r["source"] == "airbirds_run23"], "gom AirBirds (run 23, dung giao thuc)"),
           "total_with_airbirds_run23c": total(base + [r for r in rs if r["source"] == "airbirds_run23c_osd_masked"], "gom AirBirds (run 23c, xoa OSD, sai lech 6.3)"),
           "notes": ["Moi nguon do o fps goc cua nguon: Svanstrom/FBD-SV/Commons 30 fps sau chuan hoa, AirBirds 5 fps (chuoi anh).",
                     "AirBirds la cac doan CO CHIM do nhom tac gia chon: truong hop bat loi, khong phai giam sat lien tuc (giao thuc 3b.5)."]}
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "neg_eval_summary.json").write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for k in ("total_without_airbirds", "total_with_airbirds_run23", "total_with_airbirds_run23c"):
        t = res[k]; print(f"{t['name']}: {t['minutes']} phut, R1 {t['R1']['false_alerts']} ({t['R1']['per_hour']}/gio), R0 {t['R0']['false_alerts']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
