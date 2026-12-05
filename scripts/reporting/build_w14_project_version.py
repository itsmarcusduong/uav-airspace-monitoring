#!/usr/bin/env python3
"""Quyen do an v1.0 (dot tuan 14, release): dien E1_Template_QuyenDoAn_2026_v0.docx -> E1_DoAn_v1.0_W14.docx, giu style template.

Ke thua toan bo noi dung v0.13 (build_w13_project_version.py giu nguyen) va them (W14):
- Phu luc A-E (cai dat va chay; API, luoc do, cau hinh; dataset/model card va giay phep; phan chia cong viec va minh chung GitHub;
  kich ban kiem thu va giao thuc benchmark), doc tu README, freeze_w11.json, e1store.SCHEMA, license_matrix.csv, Evidence/W01-W13,
  docs/w8/e2e_test_cases.md va results/W13/e2e/;
- ghi chu phien ban v1.0, bang phan chia cong viec va bang san pham toi tuan 14.

Phan duoi la docstring cua v0.13:

Ke thua toan bo noi dung v0.12 (build_w12_project_version.py giu nguyen de file tuan cu bat bien) va them (W13):
- muc 5.2: video demo he thong cuoi (Kaggle run 30, phat lai bang chung test run 24) va tap duot E2E tren dashboard (#217, #218);
- Chuong VI (6.1-6.3): ban nhap cua Le Ngoc An (docs/w13/chuong6_nhap_An.md, #219), Quang doi chieu tung so voi tep ket qua.
So lieu W13 doc tu results/W13/ (kaggle_run_30, e2e).

Phan duoi la docstring cua v0.12:

Ke thua toan bo noi dung v0.11 (build_w11_project_version.py giu nguyen de file tuan cu bat bien) va them (W12):
- muc 5.3.13: ablation mot yeu to tren val (run 28) va ablation suy luan tren UAVDB val (run 29a, luat B.4);
- muc 5.4.12: thao luan ablation - lay tu ban nhap cua Le Ngoc An (docs/w12/analysis_5.4.12_draft.md, #208) neu co, neu chua
  thi dung ban tam cua Duong Minh Quang va ghi ro;
- cap nhat Mo dau, 1.4, 3.1, 5.1.
So lieu W12 doc tu results/W12/ (ablation/, uavdb/, kaggle_run_28, kaggle_run_29a); hinh tu make_w12_figures.py.

Noi dung v0.11 (W11):
- muc 5.3.12: feature freeze (freeze_w11.json) va benchmark co dinh C0 tren test, chay on dinh 60 phut (run 26);
- muc 5.4.11: do ben duoi 10 bien doi tong hop (run 25, so sanh ghep cap) tu ban nhap cua Le Ngoc An (docs/w11/analysis_5.4.11_draft.md,
  PR #202) va danh gia ngoai phan phoi UAVDB (run 27d), Anti-UAV300 RGB (run 27c);
- cap nhat Mo dau, 1.1 (Bang nguon du lieu), 1.2, 1.4, 3.1, 3.2.6, 5.1; tai lieu [24].
So lieu W11 doc tu results/W11/ (benchmark/, robustness/, ood/, kaggle_run_25-27d), data/manifests/freeze_w11.json; hinh tu make_w11_figures.py.

Noi dung v0.10 (W10):
- muc 3.2.6: trang thai tap am tinh v2 (Commons v1+v2, AirBirds; ADR-0018) va ket qua hard negative;
- muc 5.3.10: thi nghiem hard negative e1-yolo-v1-hn 3 seed (run 22), ap luat ADR-0011 muc 4 -> giu v1;
- muc 5.3.11: danh gia test mot lan (run 24) theo giao thuc viet truoc cua Le Ngoc An (PR #168);
- muc 5.4.9: canh bao sai theo nguon am tinh (run 21, 23, 23c; neg_eval_summary.json);
- muc 5.4.10: phan tich loi hau nghiem tren test cua Le Ngoc An (PR #180, w10_test_error_analysis.py);
- cap nhat Mo dau, 1.1, 1.2, 1.4, 3.1, 5.1 (cac cau "tuan 9" cu), tai lieu [22], [23].
So lieu W10 doc tu results/W10/ (kaggle_run_24, hn/, neg_eval/, kaggle_run_23, 23c), data/manifests/; hinh tu make_w10_figures.py.

Noi dung v0.9 (W9):
- muc 4.3, 4.4 tu ban nhap cua Le Ngoc An (docs/w9/chuong4_4.3_4.4_nhap_An.md, PR #140);
  doan "Ket qua benchmark" cua ban nhap duoc thay bang so lieu cuoi (run 18, 18b, 20) - xem FIX9;
- muc 5.2: pipeline tung frame e1pipe; 5.3.9: benchmark C0/C1/C2/CPU, luat C, chay on dinh 60 phut;
  5.4.8: tap am tinh FBD-SV-2024 (run 19b3), kich hoat dieu kien ADR-0011;
- cap nhat Mo dau, 1.4, 3.1, 3.2.6, 5.1 (cac cau "tuan 8" cu).
So lieu W9 doc tu results/W09/ (benchmark/, kaggle_run_18, 18b, 19, 20); hinh tu make_w9_figures.py.

Noi dung v0.8 (W8):
- muc 4.1, 4.2 tu ban nhap cua Le Ngoc An (docs/w8/chuong4_4.1_4.2_nhap_An.md, PR #122); Quang chi sua cac cho lech voi
  cai dat va ADR-0015 da Accepted, danh sach sua o scripts/reporting/w8_chapter4.py (moi cau sua kiem bang assert);
- muc 5.2: pipeline phat lai (PR #124) va ket qua kich ban E2E (An chay tay #118 + fixture tu dong);
- muc 5.3.8: kiem lai V2 tren video that (run 17, luat W8_PLAN muc B); 5.4.7: chan doan hop trung (luat muc C);
- cap nhat Mo dau, 1.1, 1.2, 1.4, 3.1, 3.2.6, 4.3, 5.1, 5.3.7, 5.4.6 (cac cau "tuan 8" cu).
So lieu W8 doc tu results/W08/ (v2_verify/v2_verify.json, kaggle_run_17/, e2e/).

Noi dung v0.7 (W7):
- muc 3.1 (Quang): yeu cau chuc nang / phi chuc nang, doi chieu Thuyet minh 6.3, 9, 12, 13.3 va trang thai minh chung;
- muc 3.3, 3.4 tu ban nhap cua Le Ngoc An (docs/w7/chuong3_3.3_3.4_nhap_An.md, PR #107); Quang chi sua cac cau
  "ADR-0012 dang Proposed" (da Accepted o PR #105) - moi cho sua duoc kiem bang assert;
- muc 1.2: ba cau hoi nghien cuu theo dung Thuyet minh muc 6.2 (v0.6 ghi khac, phat hien khi review #107);
- muc 3.2.6: nguon video cong khai thay video tu quay (ADR-0013), FBD-SV-2024 tam loai (PR #106);
- muc 5.3.7 (thi nghiem hau xu ly V0/V1/V2, ADR-0012, #97) va 5.4.6 (phan tich nham lan cua An #108 + tham do);
- cap nhat Mo dau, 1.1, 1.4, 3.2.3, 4.3, 5.1, 5.3.6, 5.4.1-5.4.5 (cac cau "tuan 7" cu).
So lieu W7 doc tu results/W07/postproc/ (postproc_summary.json, V*/summary.json, exploratory.json) va
results/W07/confusion_analysis.json; hinh tu make_w7_figures.py.

Noi dung v0.6 (W6):
- muc 4.3 (ban nhap): mo-dun canh bao theo vung (ADR-0009);
- muc 5.2: job run 14 va bo danh gia canh bao; 5.3.5 (doi detector, cung ByteTrack-e1), 5.3.6 (canh bao R0/R1);
- muc 5.4.4 (loi canh bao, phan tich cua Le Ngoc An #78), 5.4.5 (40 anh val am tinh, run 16, An xem bang mat);
- muc 3.2.6 (ke hoach du lieu bo sung, ADR-0011); cap nhat Mo dau, 1.1, 1.2, 1.4, 3.2.5, 5.1, 5.3.3, 5.4.3; muc 2.3 theo PR #72.
So lieu W6 doc tu results/W06/ (alert_eval, kaggle_run_14, detector_swap_tracking, duplicate_boxes.json,
dataset_coverage.json, val_negative_frames/). Noi dung v0.5 duoc ke thua:
- muc 2.3 tu ban nhap cua Le Ngoc An (docs/w5/muc_2_3_nhap_An.md, PR #66; Quang cap nhat so lieu W5 theo review);
- muc 5.2: pipeline video -> detector -> tracker (run 12/12b);
- muc 5.3.3 (chon lai detector sau 3 seed, run 13), 5.3.4 (so sanh tracker, ADR-0008), 5.4.3 (loi lien ket);
- cap nhat Mo dau, 1.2, 1.4, 3.2.3, 5.1 theo tuan 5.
So lieu W5 doc tu results/W05/seed_comparison.csv, seed_decision.json, track_comparison.csv, track_decision.json,
track_gaps.json. Noi dung v0.4 duoc ke thua:
- muc 2.1, 2.2 tu ban nhap cua Le Ngoc An (docs/w4/chuong2_nhap_An.md, PR #47): cong thuc va so do Mermaid duoc render
  thanh anh (make_w4_figures.py), bang 2.2, tai lieu [13]-[19];
- muc 3.2.3/3.2.4 cap nhat W4: kiem chung chieu lech nhan (run 06, tap chuan CVAT), dong bang split v1;
- muc 5.1, 5.3, 5.4 cap nhat W4: so sanh 6 cau hinh detector (run 09), ap luat chon dat truoc (ADR-0007).
So lieu W4 doc truc tiep tu file ket qua (comparison_w4.csv, offset_check_summary.json, gold_score.json,
review_v2_agreement.json), khong nhap tay. So hinh/bang trong cau van tham chieu bang khoa, dung lai hai luot de khop
voi truong SEQ cua chu thich.

    python scripts/reporting/make_w12_figures.py --out results/W12
    python scripts/reporting/build_w14_project_version.py --template <E1_Template_QuyenDoAn_2026_v0.docx> \
        --out reports/w14/E1_DoAn_v1.0_W14_raw.docx
    python scripts/reporting/update_docx_fields.py reports/w14/E1_DoAn_v1.0_W14_raw.docx \
        reports/w14/E1_DoAn_v1.0_W14.docx reports/w14/E1_DoAn_v1.0_W14.pdf
"""
from __future__ import annotations

import argparse
import copy
import csv
import json
import re
from pathlib import Path

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

ROOT = Path(__file__).resolve().parents[2]
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--template", type=Path, required=True)
ap.add_argument("--out", type=Path, required=True)
ap.add_argument("--fig-w2", type=Path, default=ROOT / "reports/w2/figures")
ap.add_argument("--fig-w3", type=Path, default=ROOT / "reports/w3/figures")
ap.add_argument("--fig-w4", type=Path, default=ROOT / "reports/w4/figures")
ap.add_argument("--kaggle-w2", type=Path, default=ROOT / "results/W02/kaggle_run_01")
ap.add_argument("--chapter2", type=Path, default=ROOT / "docs/w4/chuong2_nhap_An.md")
ap.add_argument("--section23", type=Path, default=ROOT / "docs/w5/muc_2_3_nhap_An.md")
ap.add_argument("--fig-w5", type=Path, default=ROOT / "results/W05")
ap.add_argument("--fig-w6", type=Path, default=ROOT / "results/W06")
ap.add_argument("--fig-w7", type=Path, default=ROOT / "results/W07")
ap.add_argument("--chapter3", type=Path, default=ROOT / "docs/w7/chuong3_3.3_3.4_nhap_An.md")
ap.add_argument("--fig-w8", type=Path, default=ROOT / "results/W08")
ap.add_argument("--fig-w9", type=Path, default=ROOT / "results/W09")
ap.add_argument("--chapter4b", type=Path, default=ROOT / "docs/w9/chuong4_4.3_4.4_nhap_An.md")
ap.add_argument("--fig-w10", type=Path, default=ROOT / "results/W10")
ap.add_argument("--fig-w11", type=Path, default=ROOT / "results/W11")
ap.add_argument("--fig-w12", type=Path, default=ROOT / "results/W12")
ap.add_argument("--analysis12", type=Path, default=ROOT / "docs/w12/analysis_5.4.12_draft.md")
ap.add_argument("--chapter6", type=Path, default=ROOT / "docs/w13/chuong6_nhap_An.md")
ap.add_argument("--analysis11", type=Path, default=ROOT / "docs/w11/analysis_5.4.11_draft.md")
ap.add_argument("--draft", action="store_true", help="cho phep dung khi chua co ket qua C2 (run 18b)")
a = ap.parse_args()
for p in (a.template, a.chapter2, a.section23, a.fig_w2, a.fig_w3, a.fig_w4, a.fig_w5, a.fig_w6, a.kaggle_w2, a.fig_w7, a.chapter3, a.fig_w8, a.fig_w9, a.chapter4b):
    if not p.exists():
        raise SystemExit(f"khong thay {p}")


def rj(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


CMP = {r["model"]: r for r in csv.DictReader((ROOT / "results/W04/comparison_w4.csv").open(encoding="utf-8"))}
OFF = rj("results/W04/kaggle_run_06/w4_offset_check/offset_check_summary.json")
GS = rj("results/W04/cvat_gold/scoring/gold_score.json")
AG = rj("results/W04/review_v2_agreement.json")
SEED = list(csv.DictReader((ROOT / "results/W05/seed_comparison.csv").open(encoding="utf-8")))
SD = rj("results/W05/seed_decision.json")
TC = list(csv.DictReader((ROOT / "results/W05/track_comparison.csv").open(encoding="utf-8")))
TD = rj("results/W05/track_decision.json")
TG = rj("results/W05/track_gaps.json")
IN12 = rj("results/W05/kaggle_run_12/w5_track/inputs.json")
DEMO = rj("results/W05/kaggle_run_12/w5_track/demo/demo_index.json")
PV12B = list(csv.DictReader((ROOT / "results/W05/kaggle_run_12b/w5_track/per_video_metrics.csv").open(encoding="utf-8")))
ADJ = list(csv.DictReader((ROOT / "results/W04/review_v2_adjudication.csv").open(encoding="utf-8")))
if SD["decision"]["choice"] != "yolo11n_640" or TD["decision"]["choice"] != "tracker_bytetrack_e1":
    raise SystemExit("ket qua quyet dinh W5 khac voi noi dung van ban - cap nhat builder")
# ---- W6
AL = rj("results/W06/alert_eval/alert_summary.json")
R0, R1 = AL["summary"]["center_hex|center|R0"], AL["summary"]["center_hex|center|R1"]
if AL["decision"]["verdict"] != "PASS":
    raise SystemExit("ket qua luat ADR-0009 khac voi noi dung van ban - cap nhat builder")
IN14 = rj("results/W06/kaggle_run_14/w6_run14/inputs.json")
TS14 = rj("results/W06/kaggle_run_14/w6_run14/track_summary.json")["summary"]["tracker_bytetrack_e1@0.5"]
SWAP = list(csv.DictReader((ROOT / "results/W06/detector_swap_tracking/summary.csv").open(encoding="utf-8")))
SWJ = rj("results/W06/detector_swap_tracking/detector_swap.json")
DUP = rj("results/W06/duplicate_boxes.json")
COV = rj("results/W06/dataset_coverage.json")["visible"]
VNS = rj("results/W06/val_negative_frames/val_negative_summary.json")
MR = list(csv.DictReader((ROOT / "results/W06/val_negative_frames/manual_review_classification.csv").open(encoding="utf-8-sig")))
DEMO15 = rj("results/W06/kaggle_run_15/w6_alert_demo/demo_index.json")
ALOG = list(csv.DictReader((ROOT / "results/W06/alert_eval/alert_log.csv").open(encoding="utf-8")))
# ---- W7
PPS = rj("results/W07/postproc/postproc_summary.json")
if PPS["decision"]["choice"] != "nms_iou":
    raise SystemExit("quyet dinh ADR-0012 khac voi noi dung van ban - cap nhat builder")
VS = {t: rj(f"results/W07/postproc/{d}/summary.json") for t, d in (("V0", "V0_none"), ("V1", "V1_agnostic_nms"), ("V2", "V2_nms_iou"))}
EXP = rj("results/W07/postproc/exploratory.json")
REPRO = rj("results/W07/postproc/repro_check.json")
CA = rj("results/W07/confusion_analysis.json")
V2V = rj("results/W08/v2_verify/v2_verify.json")
DUPD = rj("results/W08/kaggle_run_17/w8_dupdiag/dup_diagnostic.json")
E2EF = rj("results/W08/e2e/e2e_fixture_results.json")
E2EM = {r["case"]: r for r in csv.DictReader((ROOT / "results/W08/e2e/e2e_manual_An.csv").open(encoding="utf-8"))}
IN17 = rj("results/W08/kaggle_run_17/w8_run17/inputs.json")
import sys as _sys
_sys.path.insert(0, str(ROOT / "scripts/reporting"))
import w8_chapter4 as C4  # noqa: E402
S41, S42 = C4.sections(C4.fixed_text())
# ---- W9
BS = rj("results/W09/benchmark/benchmark_summary.json")
NEG = rj("results/W09/kaggle_run_19/w9_neg_fbdsv/neg_summary.json")
PC19 = list(csv.DictReader((ROOT / "results/W09/kaggle_run_19/w9_neg_fbdsv/per_clip.csv").open(encoding="utf-8")))
ST20 = rj("results/W09/kaggle_run_20/w9_C0_rep1_stab/summary.json")
RGC = rj("results/W09/benchmark/rss_growth_check.json")
CAND = list(csv.DictReader((ROOT / "data/manifests/neg_commons_candidates.csv").open(encoding="utf-8")))
if not BS["gate_b"]["pass"] or BS["rule_c"]["choice"] not in ("C0", "C2") or not BS["stability"] or not BS["stability"]["pass"]:
    raise SystemExit("ket qua W9 khac voi noi dung van ban - cap nhat builder")
CHOICE = BS["rule_c"]["choice"]
C2OK = BS["rule_c"]["candidates"].get("C2", {}).get("available", False)
CH4B = a.chapter4b.read_text(encoding="utf-8")
if not CA["matches_saved_summary"] or CA["confusion"] != VS["V0"]["detection"]["confusion"]:
    raise SystemExit("confusion_analysis.json khong khop V0 summary")
# ---- W10
TM10 = rj("results/W10/kaggle_run_24/w10_test/metrics/test_metrics.json")
NE10 = rj("results/W10/neg_eval/neg_eval_summary.json")
HN10 = rj("results/W10/hn/hn_decision.json")
RC10 = rj("results/W10/kaggle_run_24/reproduce_offline/reproduce_check.json")
CH10 = rj("data/manifests/test_model_choice.json")
IN24 = rj("results/W10/kaggle_run_24/w10_test/inputs.json")
DCH = rj("results/W10/kaggle_run_22/w10_hn_data/dataset_card_hn.json")
TMAN = list(csv.DictReader((ROOT / "data/manifests/test_manifest_v1.csv").open(encoding="utf-8")))
CV = {v: list(csv.DictReader((ROOT / f"data/manifests/neg_commons_{v}.csv").open(encoding="utf-8"))) for v in ("v1", "v2")}
CVC = {"v1": list(csv.DictReader((ROOT / "data/manifests/neg_commons_candidates.csv").open(encoding="utf-8"))),
       "v2": list(csv.DictReader((ROOT / "data/manifests/neg_commons_v2_candidates.csv").open(encoding="utf-8")))}
ABK = [r for v in ("v1", "v2") for r in csv.DictReader((ROOT / f"data/manifests/airbirds/airbirds_keep_{v}.csv").open(encoding="utf-8")) if r["screened"] == "True"]
AB = {r: rj(f"results/W10/kaggle_run_{r}/w10_neg_airbirds/neg_summary.json")["models"]["v1_s20261030"]["main_ge10"] for r in ("23", "23c")}
import importlib.util as _ilu
import io as _io
import contextlib as _cl
_spec = _ilu.spec_from_file_location("w10ea", ROOT / "scripts/experiments/w10_test_error_analysis.py"); _m = _ilu.module_from_spec(_spec)
_sys.path.insert(0, str(ROOT / "scripts/experiments")); _spec.loader.exec_module(_m)
_buf = _io.StringIO()
with _cl.redirect_stdout(_buf):
    _sys_argv = _sys.argv; _sys.argv = ["w10ea"]; _m.main(); _sys.argv = _sys_argv
EA = json.loads(_buf.getvalue())
if (HN10["choose_hn"] or CH10["model"] != "e1-yolo-v1" or not RC10["pass"] or IN24["weights_sha256"] != CH10["weights_sha256"]
        or not NE10["total_with_airbirds_run23"]["ge_120_min"] or TM10["videos"] != sum(r["include"] == "True" for r in TMAN)):
    raise SystemExit("ket qua W10 khac voi noi dung van ban - cap nhat builder")
UDR = {x["reason"]: x["count"] for x in EA["confusion_errors_test"]["unmatched_drone_reasons"]}
# ---- W11
FZ11 = rj("data/manifests/freeze_w11.json")
BS11 = rj("results/W11/benchmark/benchmark_summary.json")
RB11 = rj("results/W11/robustness/robustness_summary.json")
OOD11 = {"uavdb": rj("results/W11/kaggle_run_27d/w11_ood/uavdb/ood_metrics.json"), "antiuav300": rj("results/W11/kaggle_run_27c/w11_ood/antiuav300/ood_metrics.json")}
OX11 = {k: rj(f"results/W11/ood/ood_explore_{k}.json") for k in OOD11}
S27C = rj("results/W11/kaggle_run_27c/w11_ood/stage_status.json")["antiuav300"]
IN27 = {"uavdb": rj("results/W11/kaggle_run_27d/w11_ood/inputs.json"), "antiuav300": rj("results/W11/kaggle_run_27c/w11_ood/inputs.json")}
IN26 = rj("results/W11/kaggle_run_26/w11_C0_rep1/inputs.json")
IN25 = rj("results/W11/kaggle_run_25/w11_robust/inputs.json")
RC11 = RB11["codes"]; CL11 = RC11["clean"]["point"]
SIG11 = [k for k, x in RC11.items() if k != "clean" and x["paired"]["AP50_Drone"]["significant_degradation"]]
if not (BS11["gate"]["pass"] and BS11["nfr1"]["pass"] and BS11["stability"]["pass"] and RB11["gate_clean_vs_run24"]["pass"] and len(SIG11) == 10
        and FZ11["model"]["weights_sha256"] == CH10["weights_sha256"] and S27C["excluded_invalid_frames_sampled"] == 2):
    raise SystemExit("ket qua W11 khac voi noi dung van ban - cap nhat builder")
AN11 = a.analysis11.read_text(encoding="utf-8")
# ---- W12
AB12 = rj("results/W12/ablation/ablation_summary.json")
SEL12 = rj("results/W12/uavdb/uavdb_selection.json")
IN28 = rj("results/W12/kaggle_run_28/w12_ablation/inputs.json")
IN29 = rj("results/W12/kaggle_run_29a/w12_uavdb_val/inputs.json")
if not (AB12["gate_B0_vs_run17"]["pass"] and SEL12["choice"] == "U0" and not SEL12["shared_groups_val_test"]
        and [c for c, e in AB12["variants"].items() if any(x["direction"] == "better" and not x["tie"] for x in e["delta"].values())] == []):
    raise SystemExit("ket qua W12 khac voi noi dung van ban - cap nhat builder")
# ---- W13
DEMO13 = rj("results/W13/kaggle_run_30/w13_demo/demo_index.json")
ST30 = rj("results/W13/kaggle_run_30/w13_demo/stage_status.json")
E2EF13 = rj("results/W13/e2e/e2e_fixture_results.json")
E2EM13 = rj("results/W13/e2e/e2e_w13_manual.json")
AL13 = list(csv.DictReader((ROOT / "results/W13/kaggle_run_30/w13_demo/demo_alerts.csv").open(encoding="utf-8")))
if not (all(v["status"] == "OK" for v in ST30.values()) and ST30["alerts"]["r1_identical_run24"] and [d_["rule_no"] for d_ in DEMO13] == [1, 2, 3, 4]
        and all(d_[k]["frames"] == d_["frames"] and d_[k]["codec"] == "h264" for d_ in DEMO13 for k in ("overlay", "media"))
        and E2EF13["summary"]["fail"] == [] and "FAIL" not in E2EM13["summary"]):
    raise SystemExit("ket qua W13 khac voi noi dung van ban - cap nhat builder")
# ---- W14: phu luc
FRZ = rj("data/manifests/freeze_w11.json")
LIC = {r["dataset_id"]: r for r in csv.DictReader((ROOT / "data/manifests/license_matrix.csv").open(encoding="utf-8"))}
EVW = {}
for _w in range(1, 14):
    _f = ROOT / f"Evidence/W{_w:02d}/test-results.json"
    _j = json.loads(_f.read_text(encoding="utf-8"))
    EVW[_w] = (sum(c_["status"] == "PASS" for c_ in _j["checks"]), len(_j["checks"]))
_sys.path.insert(0, str(ROOT / "scripts/reporting"))
import build_evidence as BEV  # noqa: E402
E2E_SPEC = {}
for _ln in (ROOT / "docs/w8/e2e_test_cases.md").read_text(encoding="utf-8").splitlines():
    if _ln.startswith("| E2E-"):
        _c = [x.strip() for x in _ln.strip("|").split("|")]
        E2E_SPEC[_c[0]] = re.split(r"[;.:]", _c[1].replace("`", ""), maxsplit=1)[0].strip()
import subprocess as _sp  # noqa: E402
TAGS = _sp.run(["git", "tag", "-l"], cwd=ROOT, capture_output=True, text=True).stdout.split()
_sys.path.insert(0, str(ROOT / "scripts/pipeline"))
import e1store as _st  # noqa: E402
TABLES = re.findall(r"CREATE (TABLE|VIEW) IF NOT EXISTS (\w+)", _st.SCHEMA)
if [t for _, t in TABLES] != ["runs", "sources", "events", "event_reviews", "config_audit", "event_status"]:
    raise SystemExit("luoc do e1store khac phu luc B - cap nhat builder")

CH6 = {}
if a.chapter6.is_file():
    _t6 = a.chapter6.read_text(encoding="utf-8")
    for _k, _h in (("6.1", "### 6.1 Kết quả đạt được"), ("6.2", "### 6.2 Hạn chế"), ("6.3", "### 6.3 Hướng phát triển")):
        if _h not in _t6:
            raise SystemExit(f"ban nhap Chuong VI thieu tieu de {_h}")
        _b = _t6.split(_h, 1)[1].split("\n### ", 1)[0]
        CH6[_k] = [x.strip().replace("`", "") for x in _b.split("\n\n") if x.strip()]

S5412 = None
if a.analysis12.is_file():
    _t = a.analysis12.read_text(encoding="utf-8")
    if "### 5.4.12." in _t:
        _b = _t.split("### 5.4.12.", 1)[1].split("\n", 1)[1].split("**Nguồn đối chiếu:**", 1)[0]
        S5412 = [x.strip().replace("`", "") for x in _b.split("\n\n") if x.strip() and not x.strip().startswith("|") and not x.strip().startswith("#")]
S5411 = AN11.split("### 5.4.11.", 1)[1].split("**Nguồn đối chiếu:**", 1)[0].split("\n", 1)[1]
S5411 = [x.strip().replace("`", "") for x in S5411.split("\n\n") if x.strip()]
if len(S5411) != 4:
    raise SystemExit(f"ban nhap 5.4.11 cua An co {len(S5411)} doan, can kiem lai cach ghep")


def sw(det, cls="all"):
    return next(r for r in SWAP if r["detector"] == det and r["class"] == cls)


def tc(tracker, iou="0.5", cls="all"):
    return next(r for r in TC if r["tracker"] == tracker and r["iou_thr"] == iou and r["class"] == cls)


ORDER = ["baseline_A", "baseline_A_aug", "baseline_A_960", "yolo11n_640", "detector_B", "rtdetr_l_640"]
CHANGE = {"baseline_A": "mốc (tuần 3)", "baseline_A_aug": "A: scale 0,5 → 0,3", "baseline_A_960": "A: imgsz 640 → 960",
          "yolo11n_640": "A: kiến trúc YOLO11n", "detector_B": "A@960: YOLOv8n → YOLOv8s", "rtdetr_l_640": "A: họ RT-DETR-l"}
missing = [m for m in ORDER if m not in CMP]
if missing:
    raise SystemExit(f"comparison_w4.csv thieu {missing}")


def vn(x, n=3):
    """So kieu Viet Nam (dau phay thap phan)."""
    return f"{float(x):.{n}f}".replace(".", ",")


def th(n):
    """So nguyen co dau cham ngan cach hang nghin."""
    return f"{int(n):,}".replace(",", ".")


def pv(p):
    return f"{p:.1e}".replace(".", ",").replace("e-0", "·10⁻").replace("e-", "·10⁻") if p < 0.001 else vn(p, 3)


# ---- W9: ban nhap 4.3-4.4 cua An
C2R = BS["rule_c"]["candidates"].get("C2", {})
if not C2OK and C2R.get("reason") == "khong co ket qua" and not a.draft:
    raise SystemExit("chua co ket qua run 18b (C2); dung --draft de dung ban nhap")
TM = BS["timing"]
ACC = BS["accuracy"]
if C2OK and not C2R["accuracy_ok"]:
    C2_TXT = (f"C2 (TensorRT fp16, run 18b sau khi sửa bộ đo ở PR #141) nhanh nhất, {vn(TM['C2']['fps_median'], 1)} FPS, p95 total "
              f"{vn(TM['C2']['p95_total_median'], 1)} ms, nhưng không đạt giới hạn độ chính xác: recall Drone {vn(ACC['C2']['drone_recall'], 4)} so với "
              f"{vn(ACC['C0']['drone_recall'], 4)} của C0 (giảm {vn(ACC['C0']['drone_recall'] - ACC['C2']['drone_recall'], 3)} > 0,01) và thêm "
              f"{ACC['C2']['r1_false_nondrone'] - ACC['C0']['r1_false_nondrone']} cảnh báo sai R1 trên video không Drone")
elif C2OK:
    C2_TXT = (f"C2 (TensorRT fp16, run 18b sau khi sửa bộ đo ở PR #141) đạt {vn(TM['C2']['fps_median'], 1)} FPS, "
              f"p95 total {vn(TM['C2']['p95_total_median'], 1)} ms")
elif C2R.get("reason") == "khong co ket qua":
    C2_TXT = "C2 (TensorRT fp16) đang chạy lại ở run 18b sau khi sửa bộ đo ở PR #141, chưa có số đo (bản nháp)"
else:
    C2_TXT = f"C2 (TensorRT fp16) chạy lại ở run 18b sau khi sửa bộ đo vẫn không có kết quả hợp lệ ({C2R.get('reason')}), ghi là không khả thi theo W9_PLAN mục C"
# Sua cua Quang khi tich hop ban nhap 4.3-4.4 (moi cau phai con nguyen van trong ban nhap)
FIX9 = [
    (re.search(r"\*\*Trạng thái:\*\*[^\n]*\n", CH4B).group(0), ""),
    (re.search(r"\*\*Kết quả benchmark run 18 \(cập nhật 28/11/2026\):\*\*[^\n]*", CH4B).group(0),
     f"**Kết quả benchmark (tuần 9, chi tiết ở mục 5.3.9):** cổng B đạt: {th(BS['gate_b']['matched'])}/{th(BS['gate_b']['track_rows_run17'])} dòng track khớp run 17 "
     f"và sự kiện R1 {BS['gate_b']['events_e1pipe']}/{BS['gate_b']['events_run17']}. Trung vị ba lần đo trên 38 video val: C0 {vn(TM['C0']['fps_median'], 1)} FPS, "
     f"p95 total {vn(TM['C0']['p95_total_median'], 1)} ms; C1 {vn(TM['C1']['fps_median'], 1)} FPS, chậm hơn C0; {C2_TXT}; CPU {vn(TM['CPU']['fps_median'], 1)} FPS (chỉ báo cáo). "
     f"Theo luật C, cấu hình vận hành là {CHOICE}. Chạy liên tục 60 phút với C0 không lỗi, RSS phút 60 / phút 10 = {vn(BS['stability']['rss_ratio'], 3)} (ngưỡng 1,10). "
     "Số đo trên tập âm tính FBD-SV-2024 ở mục 5.4.8. Mọi kết quả được báo theo tập dữ liệu và cấu hình; tập val dùng để đánh giá không đồng nghĩa với dữ liệu triển khai thực tế."),
    ("theo cập nhật được báo cùng PR #141, đường dẫn xuất đã được sửa, nhưng chưa có số đo C2 sau sửa.",
     "PR #141 sửa bộ đo để sao chép weights sang thư mục ghi được trước khi xuất; chạy lại cùng cấu hình (run 18b) thì xuất engine thành công, kết quả ở mục 5.3.9."),
    ("Bảng trên giữ nguyên các hàng và giá trị của bảng `t_alert_rules` trong bản v0.8.", "Bảng trên giữ nguyên các hàng và giá trị của bảng luật cảnh báo trong bản v0.8."),
    ("Bản sửa nhãn trạng thái của ADR đang được theo dõi trong PR #152.", "Dòng trạng thái trong tệp ADR được sửa thành Accepted ở PR #152."),
]
for old, new in FIX9:
    if CH4B.count(old) != 1:
        raise SystemExit(f"ban nhap 4.3-4.4 da doi, kiem lai cho sua: {old[:60]}")
    CH4B = CH4B.replace(old, new)
S43 = CH4B.split("## 4.3.", 1)[1].split("## 4.4.", 1)[0].split("\n", 1)[1]
S44 = CH4B.split("## 4.4.", 1)[1].split("\n", 1)[1]


# ----------------------------------------------------------------------------- chương II từ bản nháp của An
MD = a.chapter2.read_text(encoding="utf-8")
part21 = MD.split("## 2.1.", 1)[1].split("## 2.2.", 1)[0].split("\n", 1)[1]
part22 = MD.split("## 2.2.", 1)[1].split("### Tài liệu tham khảo bổ sung", 1)[0].split("\n", 1)[1]
REFS_AN = [re.sub(r"\*(.+?)\*", r"\1", ln.strip()) for ln in MD.split("### Tài liệu tham khảo bổ sung", 1)[1].splitlines()
           if re.match(r"^\[\d+\]", ln.strip())]
if [int(re.match(r"\[(\d+)\]", r).group(1)) for r in REFS_AN] != list(range(13, 20)):
    raise SystemExit("tai lieu tham khao bo sung cua An phai la [13]-[19]")
EQ_LIST = [a.fig_w4 / "eq_w4_iou.png", a.fig_w4 / "eq_w4_prf1.png"]
S23 = a.section23.read_text(encoding="utf-8").split("\n", 1)[1]                  # bo dong tieu de "### 2.3."
S23 = re.sub(r"^#### ", "### ", S23, flags=re.M).replace("`", "").replace("phien_*/train_*/", "phien_{1,2,3}/train_<mô hình>/")


MD3 = a.chapter3.read_text(encoding="utf-8")
# Sua cua Quang khi tich hop (ADR-0012 da Accepted o PR #105, ket qua o muc 5.3.7). Moi cau phai con nguyen van.
FIX3 = [
    ("V1 và V2 là các biến thể hậu xử lý trong ADR-0012, không phải kết quả đã được xác nhận.",
     "V0, V1 và V2 là các biến thể hậu xử lý trong ADR-0012; theo kết quả mục 5.3.7, V2 được chọn và đã được kiểm lại trên video thật ở tuần 8 (mục 5.3.8)."),
    ("Do ADR-0012 đang ở trạng thái Proposed, V1 và V2 chỉ được chạy sau khi ADR được chấp nhận.",
     "V1 và V2 chỉ được chạy sau khi ADR-0012 được chấp nhận (An duyệt ngày 16/11/2026, PR #105); kết quả ở mục 5.3.7."),
    ("Vì ADR-0012 còn Proposed, các điều kiện này được xem là giao thức đề xuất cho đến khi được duyệt.",
     "Các điều kiện này được duyệt trước khi chạy V1 và V2 (ADR-0012, PR #105) và không đổi sau khi xem kết quả."),
]
for old, new in FIX3:
    if MD3.count(old) != 1:
        raise SystemExit(f"ban nhap 3.3-3.4 da doi, kiem lai cho sua: {old[:60]}")
    MD3 = MD3.replace(old, new)
S33 = MD3.split("## 3.3.", 1)[1].split("## 3.4.", 1)[0].split("\n", 1)[1]
S34 = MD3.split("## 3.4.", 1)[1].split("\n", 1)[1]


def field_run(p, instr, placeholder=""):
    def r(child):
        run = OxmlElement("w:r"); run.append(child); p._p.append(run); return run
    b = OxmlElement("w:fldChar"); b.set(qn("w:fldCharType"), "begin"); r(b)
    t = OxmlElement("w:instrText"); t.set(qn("xml:space"), "preserve"); t.text = f" {instr} "; r(t)
    s = OxmlElement("w:fldChar"); s.set(qn("w:fldCharType"), "separate"); r(s)
    x = OxmlElement("w:t"); x.set(qn("xml:space"), "preserve"); x.text = placeholder; r(x)
    e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "end"); r(e)


def build(refs: dict):
    d = docx.Document(a.template)
    P = list(d.paragraphs)
    EQ_FILES = iter(EQ_LIST)
    n = {"Hình": 0, "Bảng": 0}
    keys = {}

    def R(k):
        return str(refs.get(k, "?"))

    class Cursor:
        def __init__(self, anchor):
            self.el = anchor._p

        def _put(self, el):
            self.el.addnext(el); self.el = el

        def para(self, text="", style="Normal", bold=False, italic=False, align=None):
            p = d.add_paragraph(style=style)
            if text:
                r = p.add_run(text); r.bold = bold; r.italic = italic
            if align is not None:
                p.alignment = align
            self._put(p._p); return p

        def rich(self, parts, style="Normal"):
            p = d.add_paragraph(style=style)
            for t, b in parts:
                r = p.add_run(t); r.bold = b
            self._put(p._p); return p

        def md(self, text, style="Normal"):
            """Doan van markdown don gian: **dam**, *nghieng*, \\(toan inline\\) voi chi so duoi X_y."""
            p = d.add_paragraph(style=style)
            for tok in re.split(r"(\*\*.+?\*\*|\*[^*]+?\*|\\\(.+?\\\))", text):
                if not tok:
                    continue
                if tok.startswith("**"):
                    p.add_run(tok[2:-2]).bold = True
                elif tok.startswith("\\("):
                    for m in re.finditer(r"([A-Za-z]+)(?:_\{?([A-Za-z0-9]+)\}?)?", tok[2:-2]):
                        r = p.add_run(m.group(1)); r.italic = True
                        if m.group(2):
                            s = p.add_run(m.group(2)); s.italic = True; s.font.subscript = True
                elif tok.startswith("*"):
                    p.add_run(tok[1:-1]).italic = True
                else:
                    p.add_run(tok)
            self._put(p._p); return p

        def bullets(self, items):
            for t in items:
                self.para(t, style="List Bullet")

        def heading3(self, text):
            return self.para(text, style="Heading 3")

        def caption(self, kind, text, key=None):
            n[kind] += 1
            if key:
                if key in keys:
                    raise SystemExit(f"khoa trung {key}")
                keys[key] = n[kind]
            p = d.add_paragraph(style="Caption"); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.add_run(f"{kind} ")
            field_run(p, f"SEQ {kind} \\* ARABIC", str(n[kind]))
            p.add_run(f". {text}")
            self._put(p._p); return p

        def picture(self, path, width_cm):
            p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.add_run().add_picture(str(path), width=Cm(width_cm)); self._put(p._p); return p

        def image(self, path, width_cm, caption, key=None):
            self.picture(path, width_cm).paragraph_format.keep_with_next = True
            self.caption("Hình", caption, key)

        def table(self, caption, header, rows, widths=None, size=9, note=None, key=None):
            cp = self.caption("Bảng", caption, key); cp.paragraph_format.keep_with_next = True
            t = d.add_table(rows=1, cols=len(header)); t.style = "Table Grid"
            for i, h in enumerate(header):
                c = t.rows[0].cells[i]; c.text = ""; r = c.paragraphs[0].add_run(h); r.bold = True; r.font.size = Pt(size)
                sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:fill"), "D9E2F3"); c._tc.get_or_add_tcPr().append(sh)
            trp = t.rows[0]._tr.get_or_add_trPr(); trp.append(OxmlElement("w:tblHeader"))
            for row in rows:
                nr = t.add_row(); nr._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))     # khong tach mot dong qua hai trang
                cells = nr.cells
                for i, v in enumerate(row):
                    cells[i].text = ""; rr = cells[i].paragraphs[0].add_run(str(v)); rr.font.size = Pt(size)
            if widths:
                for row in t.rows:
                    for i, w in enumerate(widths):
                        row.cells[i].width = Cm(w)
                # LibreOffice doc do rong cot tu tblGrid: ghi gridCol cho khop
                for gc, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), widths):
                    gc.set(qn("w:w"), str(int(Cm(w).twips)))
            self._put(t._tbl)
            if note:
                q = self.para(note, italic=True); q.runs[0].font.size = Pt(8.5)
            else:
                self.para("")
            return t

    def fill(idx, builder):
        ph = P[idx]; assert "Nhóm điền" in ph.text, (idx, ph.text)
        ph.text = ""; cur = Cursor(ph); builder(cur); ph._p.getparent().remove(ph._p)

    def replace_with_field(idx, instr, hint):
        p = P[idx]; assert p.text.startswith("["), (idx, p.text)
        for r in list(p.runs):
            r._r.getparent().remove(r._r)
        field_run(p, instr, hint)

    # ======================================================================== MỞ ĐẦU
    def mo_dau(c):
        c.para("Phiên bản v1.0 (đợt tuần 14, release cuối, 06/12/2026; lịch ADR-0017 và ADR-0019), gắn với tag w14 và release v1.0 trên GitHub. Số liệu dẫn từ các tệp kết quả trong kho mã nguồn (đường dẫn ghi kèm); các ngưỡng định lượng là đề xuất, chờ giảng viên hướng dẫn xác nhận. So với v0.13: thêm Phụ lục A–E; cập nhật mục 1.4 và bảng phân chia công việc.", italic=True)
        c.para("Bài toán. Camera đặt trên mặt đất quan sát vùng trời quanh sân bay cần phát hiện UAV chỉ chiếm vài chục đến vài trăm điểm ảnh, phân biệt chúng với chim, máy bay và trực thăng, theo dõi qua nhiều khung hình và báo cho người vận hành khi UAV đi vào vùng giám sát. Khó khăn chính là vật thể nhỏ (trung vị diện tích hộp bao ở ảnh hồng ngoại khoảng 180–380 px², ở ảnh khả kiến khoảng 700–4.800 px², theo class_stats.csv) và các lớp có hình dạng dễ nhầm.")
        c.para("Điểm khác với một bài tập lớn thông thường là đề tài phải có quy trình dữ liệu tái lập được (manifest, checksum, chia dữ liệu theo video), so sánh mô hình trong cùng điều kiện, đánh giá phát hiện – theo dõi – cảnh báo bằng số liệu và lưu minh chứng theo từng tuần trên GitHub.")
        c.image(a.fig_w2 / "fig_overview.png", 15.5, "Sơ đồ tổng quan bài toán và chu trình xử lý đề xuất.", "f_overview")
        c.para(f"Mục tiêu định lượng đề xuất theo Thuyết minh mục 12 được tóm tắt trong Bảng {R('t_targets')}.")
        c.table("Mục tiêu định lượng đề xuất (chưa được giảng viên hướng dẫn xác nhận).",
                ["Mục tiêu", "Chỉ số", "Ngưỡng đề xuất", "Tập đo"],
                [["Phát hiện UAV", "Precision, Recall, mAP@0.5 lớp Drone", "P, R ≥ 0,85; mAP@0.5 ≥ 0,80", "Test (mở một lần ở tuần 10, mục 5.3.11)"],
                 ["Theo dõi", "HOTA, IDF1, ID switch", "Chỉ báo khi có nhãn track hợp lệ (Svanström không có track ID)", "Chưa xác định"],
                 ["Cảnh báo", "Tỷ lệ cảnh báo giả; event recall", "Giảm ≥ 30% so với chỉ dùng detector; recall giảm ≤ 5 điểm %", "Video âm tính ≥ 2 giờ"],
                 ["Thời gian thực", "FPS, độ trễ p95", "≥ 15 FPS; p95 ≤ 500 ms trên GPU tham chiếu, đo ≥ 3 lần", "Cùng phần cứng"]],
                [3.2, 4.2, 5.6, 3.2], key="t_targets")
        c.para(f"Phân chia công việc được ghi theo Issue trên GitHub; Bảng {R('t_alloc')} liệt kê phần đã có Issue hoặc commit tới hết đợt tuần 14.")
        c.table("Phân chia công việc tới đợt tuần 14 (chỉ liệt kê đóng góp đã có Issue/commit).",
                ["Thành viên", "Vai trò", "Đóng góp chính (Issue)", "Review chéo"],
                [["Dương Minh Quang", "Lead B: dữ liệu, tích hợp, kiểm thử",
                  "W2: Kaggle EDA/audit (#2, #3), split v1 (#6), báo cáo (#9). W3: review nhãn v2 (#10), kiểm tra lệch nhãn (#11), xuất dữ liệu YOLO (#16), huấn luyện baseline A (#18), báo cáo (#21). W4: kiểm chứng chiều lệch nhãn run 06 (#36), job tập chuẩn CVAT và chấm điểm (#24), huấn luyện và so sánh 5 cấu hình (run 09 phiên 1–2, #39), cấu trúc Evidence (#48), báo cáo và v0.4 (#49). W5: pipeline video → detector → tracker và độ đo liên kết (run 12, 12b, #57), ba seed cho baseline A và YOLO11n (run 13, #59), Evidence/W05, báo cáo và v0.5 (#62). W6: tracking YOLO11n + ByteTrack-e1, lưu detection thô và GT (run 14, #74), mô-đun cảnh báo R0/R1, bộ đánh giá sự kiện và video demo (run 15, #76), khảo sát dữ liệu bổ sung và ADR-0011 (#88), cấu trúc GitHub/Evidence theo mẫu giảng viên, Evidence/W06, báo cáo và v0.6 (#79). W7: tracker offline tái tạo run 14 và thí nghiệm hậu xử lý detection theo ADR-0012 (#97), khảo sát nguồn video công khai có giấy phép và ADR-0013 (#99), mục 3.1, Evidence/W07, báo cáo và v0.7 (#101). W8: ADR-0014 và bằng chứng giấy phép FBD-SV-2024 (#113, chưa xong phần tập âm tính), Kaggle run 17 kiểm lại V2 trên video thật và chẩn đoán hộp trùng (#115), pipeline phát lại gồm kho sự kiện SQLite, API FastAPI + WebSocket, dashboard, ADR-0015 và fixture kiểm thử tự động (#116), Evidence/W08, báo cáo và v0.8 (#119). W9: pipeline chạy từng frame e1pipe và cổng tái tạo (#129), benchmark C0/C1/C2/CPU, chạy ổn định 60 phút, chọn cấu hình theo luật C (#130), tập âm tính FBD-SV-2024 và danh sách ứng viên Wikimedia Commons (#131), README và workflow GitHub Actions cho Kaggle (#134, ADR-0016), Evidence/W09, báo cáo và v0.9 (#134). W10: ADR-0017 (lịch rút gọn) và ADR-0018 (nguồn âm tính v2); gộp sàng lọc Commons v1/v2, chỉ mục và trang sàng lọc AirBirds, đo cảnh báo sai theo nguồn (run 21, 23, 23b, 23c, #157); thí nghiệm hard negative 3 seed và áp luật (run 22, #158); danh sách test, job mở test một lần, bộ đánh giá và bootstrap, tái lập ngoài Kaggle (run 24, #159); Evidence/W10, báo cáo và v0.10 (#162). W11: kế hoạch và luật W11 viết trước; feature freeze bằng tệp khóa SHA-256 (#185); benchmark cố định trên test và chạy ổn định 60 phút (run 26, #186); job độ bền và so sánh ghép cặp (run 25), job OOD UAVDB và Anti-UAV300, bản con Anti-UAV300 có manifest, sai lệch G1–G6 (run 27–27d, #187); Evidence/W11, báo cáo và v0.11 (#190). W12: luật W12 viết trước; job ablation một yếu tố trên val (run 28) và ablation suy luận UAVDB (run 29a), script tính lại và kiểm định ngoài Kaggle (#205, #206); kiểm tra tệp vắng mặt trong Evidence theo góp ý của An (#211); Evidence/W12, báo cáo và v0.12 (#209). W13: ADR-0019 và kế hoạch W13–W14 với luật chọn video viết trước; job video demo từ bằng chứng test run 24 (run 30), bundle dashboard phát lại, chạy lại fixture E2E tự động, video dashboard tự động (#217); Evidence/W13, báo cáo và v0.13 (#220). W14: Phụ lục A–E, quyển v1.0, Evidence/W14, README cuối, release v1.0 và tag w14 (#221)", "An"],
                 ["Lê Ngọc An", "Lead A: phân tích, thiết kế, thí nghiệm",
                  "W2: tiêu chí audit (#4), giao thức split và ADR (#5), khung Mở đầu – Chương I (#8). W3: kiểm tra license Ultralytics/YOLOv8n (#20), giao thức huấn luyện (#17), phân tích kết quả và model card (#19). W4: duyệt ADR-0002/0003 (#5), config detector B và biến thể augmentation (#38), vẽ tập chuẩn CVAT 168 ảnh và review độc lập 40 video (#24), chạy run 09 phiên 3 RT-DETR-l (#39), bản nháp mục 2.1–2.2 (#41). W5: duyệt ADR-0007, phân tích so sánh W4 và model card detector B (#40), cấu hình tracker e1, giao thức so sánh tracker và duyệt ADR-0008 (#58), bản nháp mục 2.3 (#60), xem lại 5 video review bất đồng (#24), phân tích lỗi liên kết (#61). W6: duyệt giao thức cảnh báo ADR-0009 và ca kiểm thử ROI trước khi đánh giá (#75), model card YOLO11n (#77), phân tích lỗi cảnh báo và phân loại 40 ảnh val không nhãn (#78); review và tìm lỗi trong các PR của Quang (#80, #83, #86, #87, #91). W7: duyệt ADR-0012 trước khi chạy V1/V2 và phân tích nhầm lẫn trên val với luật phân loại khóa trước (#98), bản nháp mục 3.3–3.4 (#100), rà soát giấy phép FBD-SV-2024 và tạm loại nguồn này (PR #106), duyệt ADR-0013 (PR #111), review hậu kiểm các PR của Quang (#102–#104, #109, #110). W8: duyệt ADR-0014, ADR-0015 và luật đặt trước của run 17, sửa luật diễn giải mục C trước khi chạy, bản nháp mục 4.1–4.2 (#117); viết kịch bản kiểm thử đầu-cuối 13 ca trước khi chạy và chạy trên dashboard (#118); review và yêu cầu sửa 4 lỗi trong PR pipeline (#121, #124). W9: duyệt luật W9 (B–E) và ADR-0016 trước khi chạy, yêu cầu sửa luật sàng lọc clip âm tính trước khi lập danh sách (#132), review hai lỗi đo của e1pipe (#136), bản nháp mục 4.3–4.4 (#133). W10: duyệt ADR-0017, ADR-0018 và yêu cầu sửa quy tắc chuỗi AirBirds trước khi tải ảnh (#165), sàng lọc độc lập Commons v1, v2 và AirBirds (#160), giao thức đánh giá test viết trước khi mở test (PR #168) và phân tích lỗi hậu nghiệm trên test (PR #180) (#161). W11: duyệt luật W11 trước mọi job, kiểm giấy phép UAVDB và Anti-UAV300 (#188); yêu cầu sửa hai lỗi đọc nhãn Anti-UAV và cách Actions báo lỗi (#193, #194, #195); phân tích độ bền và OOD, bản nháp mục 5.4.11 (PR #202, #189). W12: đề xuất ablation suy luận UAVDB, duyệt luật W12 (PR #210, #207); review #211, #213, #214; phân tích ablation, bản nháp mục 5.4.12 (#208). W13: review và yêu cầu sửa kế hoạch W13 (phạm vi video Drone được chấm, kiểm đủ media khi dựng bundle) trước khi chạy run 30 (PR #223); chạy tay độc lập các ca E2E trên bundle run 24 và bundle fixture, biến thể E2E-13b (#218); bản nháp Chương VI (#219, PR #228); quay video thao tác dashboard và đối chiếu hai video theo năm tiêu chí chốt trước (PR #229). W14: review cuối toàn quyển và release, đối chiếu số với Evidence, kiểm link (#222)", "Quang"]],
                [3.0, 3.6, 7.6, 2.0], key="t_alloc")
        c.para("Cấu trúc báo cáo gồm sáu chương, được tóm tắt ở mục 1.5.")

    # ======================================================================== 1.1 – 1.3
    def s11(c):
        c.para("UAV cỡ nhỏ xuất hiện trong ảnh với rất ít điểm ảnh, có hình dạng gần giống chim và chịu ảnh hưởng của nền trời, mây, ánh sáng ngược và nén video. Vì vậy một mô hình cho kết quả tốt trên ảnh thông thường chưa đủ để kết luận cho bài toán giám sát vùng trời sân bay; cần dữ liệu quan sát từ mặt đất và cách đánh giá theo video.")
        c.para("Các bộ dữ liệu công khai khác nhau về góc nhìn. Bộ dữ liệu của Svanström và cộng sự dùng camera đặt trên mặt đất, gồm UAV, chim, máy bay và trực thăng ở dạng video khả kiến và hồng ngoại [11]. VisDrone [4], [5] và UAVDT [7] dùng camera gắn trên UAV nhìn xuống nên chỉ phù hợp làm tham khảo về vật thể nhỏ và cách xây dựng benchmark. Về theo dõi, ByteTrack [2] và BoT-SORT [3] là hai phương pháp liên kết đa đối tượng làm cơ sở; RT-DETR [6] là hướng phát hiện thời gian thực để đối chiếu; Ultralytics [1], [12] cung cấp giao diện thống nhất giữa detector và tracker.")
        c.table("So sánh các nguồn dữ liệu (nguồn: tài liệu W1 và kiểm chứng Kaggle W2).",
                ["Dữ liệu", "Góc nhìn", "Mục tiêu UAV bay", "Vai trò trong đề tài"],
                [["Svanström [11]", "Camera mặt đất (kiểm chứng: 650 video, 203.328 frame)", "Có (Drone 271 video) + 3 lớp gây nhầm", "Dữ liệu chính (CC0-1.0 theo repository)"],
                 ["VisDrone [4], [5]", "Camera trên UAV nhìn xuống", "Không phải mục tiêu chính", "Chỉ tham khảo"],
                 ["UAVDT [7]", "Camera trên UAV", "Không phải mục tiêu chính", "Chỉ tham khảo"],
                 ["Anti-UAV [13]", "Camera mặt đất, theo dõi một mục tiêu", "Có (UAV, RGB/hồng ngoại)", "Đánh giá ngoài phân phối ở tuần 11 (Anti-UAV300, phần RGB của split test, mục 5.4.11); dữ liệu không ghi giấy phép (MIT chỉ cho mã), chỉ đánh giá nội bộ, không lưu ảnh"],
                 ["UAVDB [24]", "Camera mặt đất cố định, UAV rất nhỏ, hộp sinh từ quỹ đạo", "Có (UAV)", "Đánh giá ngoài phân phối ở tuần 11 (split test, mục 5.4.11); CC BY-NC-SA 4.0 theo dữ liệu nguồn, không huấn luyện, không lưu ảnh"],
                 ["FBD-SV-2024 [20]", "Camera giám sát, clip chim bay", "Không (chỉ chim)", "Chỉ neg_eval (ADR-0014; không phân phối lại)"],
                 ["AirBirds [22]", "Camera giám sát tại sân bay, chuỗi ảnh 5 fps có nhãn chim", "Không (chỉ chim)", "Chỉ neg_eval (CC BY-NC-SA 4.0; không lưu ảnh; ADR-0018)"],
                 ["Video công khai có giấy phép (Wikimedia Commons [23]; Pixabay chưa được phép)", "Camera mặt đất nhìn trời (từng clip được sàng lọc)", "Không (nền trời, chim, máy bay)", "Tập âm tính neg_train/neg_eval (mục 3.2.6, ADR-0013, ADR-0018)"]],
                [3.0, 5.0, 3.8, 4.4], key="t_sources")
        c.para("Giới hạn của dữ liệu chính: chỉ có điều kiện ban ngày, thu tại số ít vị trí ở Thụy Điển, không đại diện cho sân bay Việt Nam, mưa, sương hay ban đêm. Do đó kết quả của đồ án là kết quả trên benchmark công khai, không phải khẳng định về vận hành thực tế.")

    def s12(c):
        c.para("Mục tiêu tổng quát: xây dựng nguyên mẫu xử lý video từ camera mặt đất để phát hiện, phân loại và theo dõi UAV, kèm cảnh báo hỗ trợ người quan sát và bộ đánh giá tái lập được. Ba câu hỏi nghiên cứu (Thuyết minh mục 6.2): (Q1) tăng độ phân giải đầu vào hoặc xử lý theo ô ảnh có cải thiện recall đối tượng nhỏ đủ để bù chi phí tính toán không; (Q2) xác nhận theo thời gian và tracking giảm số cảnh báo giả đến mức nào, với mức tăng độ trễ nào; (Q3) mô hình suy giảm ra sao khi thay đổi nguồn camera, nền cảnh và mức nén video. Bản v0.6 diễn đạt Q1 và Q3 khác Thuyết minh; từ v0.7 dùng đúng nguyên văn trên.")
        A = CMP["baseline_A"]
        Y3 = SD["summary"]["yolo11n_640"]; BT = tc("tracker_bytetrack_e1")
        c.table("Mục tiêu → chỉ số → ngưỡng đề xuất → minh chứng (cập nhật tới đợt tuần 11).",
                ["Mục tiêu", "Chỉ số", "Ngưỡng đề xuất", "Tuần", "Minh chứng"],
                [["Dữ liệu sạch, tái lập", "Checksum 1.303 tệp; split theo video", "Không sai khác; không rò rỉ trực tiếp", "W2–W4", "checksum_verification.csv; video_split_v1.csv (đóng băng tại tag w04); dataset_card.json"],
                 ["Detector baseline", "mAP@0.5, P/R theo lớp, theo cỡ bbox", f"Như Bảng {R('t_targets')}", "W3–W4",
                  f"W3: mAP@0.5 = {vn(A['map50'])} trên val (run 04). W4: so sánh 6 cấu hình (mục 5.3.2). W5: ba seed, chọn YOLO11n, mAP@0.5:0.95 trung bình {vn(Y3['map']['mean'], 4)} (mục 5.3.3, ADR-0007). W10, test (32 video, mở một lần): mAP@0.5 {vn(TM10['point']['mAP50'])}, AP@0.5 Drone {vn(TM10['point']['AP50_Drone'])}, P/R Drone {vn(TM10['point']['Drone_P'])}/{vn(TM10['point']['Drone_R'])} (mục 5.3.11)"],
                 ["Độ bền, ngoài phân phối (Q3)", "Δ AP@0.5 Drone và recall Drone dưới biến đổi tổng hợp; AP@0.5 Drone trên nguồn khác", "Không đặt ngưỡng (chỉ báo cáo, W11_PLAN mục C–D)", "W11",
                  f"Test, 10 biến đổi: {len(SIG11)}/10 làm AP@0.5 Drone giảm có ý nghĩa (CI 95% ghép cặp), nặng nhất làm tối ×0,25 (AP {vn(RC11['dark_025']['point']['AP50_Drone'])}, recall {vn(RC11['dark_025']['point']['Drone_R'])}); OOD: AP@0.5 Drone {vn(OOD11['uavdb']['registered']['AP50_Drone'], 4)} (UAVDB), {vn(OOD11['antiuav300']['registered']['AP50_Drone'], 4)} (Anti-UAV300) (mục 5.4.11)"],
                 ["Tracker", "ID switch / 1000 frame GT, độ phủ ID chính (GT dẫn xuất 1 track/video)", "Chưa đặt ngưỡng; HOTA/IDF1 cần nhãn track của mọi đối tượng", "W5–W6",
                  f"ByteTrack-e1 trên 38 video val: {vn(BT['idsw_per_1000_gt_frames'], 2)} (detector baseline A, mục 5.3.4) và {vn(TS14['all']['idsw_per_1000_gt_frames'], 2)} (YOLO11n, mục 5.3.5) ID switch / 1000 frame GT; tuần 7, thêm NMS cùng lớp IoU 0,5 trước tracker: {vn(VS['V2']['tracking']['all']['idsw_per_1000_gt_frames'], 2)} (offline, mục 5.3.7); tuần 8, NMS IoU 0,5 trong detector trên video thật: {vn(V2V['runs']['run17']['tracking']['all']['idsw_per_1000_gt_frames'], 2)} (run 17, mục 5.3.8); W10, test: {vn(TM10['point']['idsw_per_1000_gt_frames'], 2)} (mục 5.3.11)"],
                 ["Cảnh báo", "Cảnh báo giả / event recall", "−30% / ≤ 5 điểm %", "W6–W10",
                  f"W6, val: R1 so với R0 cảnh báo sai trên video không Drone {R0['false_alerts_nondrone']} → {R1['false_alerts_nondrone']}, event recall {R1['detected']}/{R1['events']} → luật đạt (mục 5.3.6); chỉ {vn(R0['hours_nondrone'] * 60, 1)} phút video âm tính, chưa đạt yêu cầu ≥ 2 giờ; W9, FBD-SV-2024 ({vn(NEG['minutes'], 2)} phút clip chim): R0 {NEG['R0']['false_alerts']} và R1 {NEG['R1']['false_alerts']} cảnh báo sai ({vn(NEG['R1']['per_hour'], 1)}/giờ), giảm {vn(100 * (1 - NEG['R1']['false_alerts'] / NEG['R0']['false_alerts']), 0)}% nhưng còn rất cao (mục 5.4.8); W10, năm nguồn âm tính {vn(NE10['total_with_airbirds_run23']['minutes'], 1)} phút: R1 giảm {vn(100 * (1 - NE10['total_with_airbirds_run23']['R1']['false_alerts'] / NE10['total_with_airbirds_run23']['R0']['false_alerts']), 0)}% so với R0 nhưng còn {vn(NE10['total_with_airbirds_run23']['R1']['per_hour'], 1)}/giờ (mục 5.4.9); test: event recall R1 {TM10['alerts']['R1']['detected']}/{TM10['alerts']['events']}"],
                 ["Tốc độ", "FPS, độ trễ p95", "≥ 15 FPS; ≤ 500 ms", "W9–W11", f"W9, 38 video val, Kaggle T4, pipeline từng frame: C0 {vn(BS['timing']['C0']['fps_median'], 1)} FPS, p95 {vn(BS['timing']['C0']['p95_total_median'], 1)} ms (3 lần đo); chạy liên tục 60 phút đạt (mục 5.3.9). W11, 32 video test, cấu hình đã khóa: {vn(BS11['timing']['fps_median'], 1)} FPS, p95 {vn(BS11['timing']['p95_total_median'], 1)} ms; 60 phút ổn định, RSS phút 60 / phút 10 = {vn(BS11['stability']['rss_ratio'], 4)} (mục 5.3.12)"]],
                [3.2, 3.8, 3.6, 1.6, 4.2], size=8.5, key="t_goals")

    def s13(c):
        c.para("Đối tượng: UAV và ba lớp gây nhầm (chim, máy bay, trực thăng) trong video từ camera mặt đất. Phạm vi MVP: đọc video tệp, phát hiện và phân loại 4 lớp, theo dõi, vùng giám sát dạng đa giác trên ảnh và cảnh báo có xác nhận theo thời gian; đánh giá offline.")
        c.table("Phạm vi MVP và phần mở rộng.", ["MVP (bắt buộc)", "Mở rộng (nếu còn thời gian)"],
                [["Detector baseline + các cấu hình đối chứng; ByteTrack; ROI + cảnh báo; benchmark cố định",
                  "BoT-SORT đối chiếu, RT-DETR huấn luyện lại đúng cấu hình, tối ưu bằng TensorRT [10], luồng camera thử nghiệm, Docker, PostgreSQL"]],
                [8.2, 8.0], key="t_scope")
        c.para("Giới hạn: không đại diện điều kiện đêm, mưa, sương và sân bay Việt Nam; đa giác ROI là vùng trên ảnh, không phải vùng cấm bay pháp lý; hệ thống chỉ hỗ trợ quan sát, không suy đoán ý định của đối tượng; mọi số liệu trong báo cáo phải truy được tới tệp kết quả.")

    # ======================================================================== 1.4, 1.5
    def s14(c):
        c.para(f"Kết quả dự kiến của đồ án gồm bốn nhóm sản phẩm: dữ liệu, mô hình, phần mềm và tài liệu nghiên cứu. Mỗi sản phẩm có định danh phiên bản (commit, SHA-256 hoặc tag) để người khác có thể kiểm tra và chạy lại. Bảng {R('t_artifacts')} liệt kê các sản phẩm và trạng thái tại ngày 05/12/2026.")
        c.table("Danh sách sản phẩm (artifact) có phiên bản và trạng thái tại đợt tuần 14.",
                ["Sản phẩm", "Loại", "Định danh / vị trí", "Trạng thái"],
                [["Manifest và checksum dữ liệu gốc", "Dữ liệu", "data/manifests/; checksum_verification.csv (1.303 tệp)", "Hoàn thành (W1–W2)"],
                 ["Split theo video v1 (454/98/98)", "Dữ liệu", "data/splits/video_split_v1.csv, SHA-256 7e3994…", "Đóng băng tại tag w04 (ADR-0003, An và Quang duyệt)"],
                 ["Review nhãn v2 (358 video)", "Dữ liệu", "results/W03/review/review_assignment_w3.csv", "Hoàn thành (W3); An kiểm tra độc lập 40 video (W4)"],
                 ["Tập huấn luyện YOLO e1-yolo-v1", "Dữ liệu", "dataset_card.json, fingerprint d0ac7e23…", "Hoàn thành (W3); giữ ở W4 (ADR-0006)"],
                 ["Tập chuẩn CVAT (168 ảnh, khóa đáp án tách riêng)", "Dữ liệu", "results/W04/cvat_gold/", "Hoàn thành (W4)"],
                 ["Detector baseline A (YOLOv8n @640)", "Mô hình", "best.pt SHA-256 65dd67fb… (Drive) + model card (docs/w3/model_card_baseline_A.md)", "Hoàn thành (W3); detector của các run tracking W5"],
                 ["5 cấu hình detector đối chứng (gồm detector B YOLOv8s @960)", "Mô hình", "results/W04/kaggle_run_09/; weights Drive + SHA-256; results/W04/comparison_w4.csv", "Hoàn thành (W4), đánh giá trên val"],
                 ["Detector YOLO11n @640, 3 seed", "Mô hình", "results/W05/kaggle_run_13/ và run 09; weights Drive + SHA-256; results/W05/seed_comparison.csv", "Hoàn thành (W5); được chọn theo luật nhiều seed (ADR-0007), dùng từ W6; model card docs/w6/model_card_yolo11n.md"],
                 ["Mô-đun theo dõi (ByteTrack-e1, đối chiếu BoT-SORT)", "Phần mềm", "scripts/kaggle/w5_track_videos.py; configs/tracker_*_e1.yaml; results/W05/kaggle_run_12, 12b", "Hoàn thành bản đánh giá trên val (W5); tích hợp vào pipeline phát lại W8"],
                 ["Mô-đun ROI và cảnh báo theo quỹ đạo (R0, R1)", "Phần mềm", "scripts/alert/; configs/roi_w6.yaml, alert_e1.yaml; results/W06/alert_eval/", "Hoàn thành bản đánh giá trên val (W6, ADR-0009); video demo Drive demo/W06"],
                 ["Thí nghiệm hậu xử lý detection V0/V1/V2", "Nghiên cứu", "results/W07/postproc/; scripts/tracking/offline_track.py; ADR-0012", "Hoàn thành offline trên val (W7), chọn V2; xác nhận trên video thật (W8, run 17, mục 5.3.8): V2 dùng trong pipeline"],
                 ["Tập video âm tính e1-neg-v1", "Dữ liệu", "ADR-0013, ADR-0014 Accepted (Wikimedia Commons, Pixabay, FBD-SV-2024 chỉ đánh giá; manifest + SHA-256, video không vào Git)", f"W10: năm nguồn, {vn(NE10['total_with_airbirds_run23']['minutes'], 1)} phút neg_eval (≥ 120 phút): FBD-SV-2024, Commons v1+v2 ({len(CV['v1']) + len(CV['v2'])} clip sau sàng lọc hai người), AirBirds ({len(ABK)} chuỗi sàng lọc), Svanström không Drone (val, test); Pixabay chưa có cho phép (mục 3.2.6, 5.4.9)"],
                 ["Thí nghiệm hard negative e1-yolo-v1-hn (3 seed)", "Mô hình, nghiên cứu", "results/W10/kaggle_run_22/, results/W10/hn/hn_decision.json; weights Kaggle + SHA-256", "Hoàn thành W10; không đạt luật ADR-0011 mục 4 (recall Drone), giữ v1 (mục 5.3.10)"],
                 ["Đánh giá test (detection, tracking, cảnh báo)", "Nghiên cứu", "data/manifests/test_manifest_v1.csv, test_model_choice.json; results/W10/kaggle_run_24/; docs/w10/test_eval_protocol.md", "Hoàn thành W10, mở test một lần, tái lập ngoài Kaggle khớp (mục 5.3.11)"],
                 ["Pipeline đầu-cuối chế độ phát lại: kho sự kiện SQLite, API FastAPI + WebSocket, dashboard, nhật ký review và cấu hình", "Phần mềm", "scripts/pipeline/; ADR-0015; docs/w8/openapi_w8.json; bundle demo (không vào Git); tag w08", "Hoàn thành chế độ phát lại (W8, mục 5.2); chế độ trực tiếp và đo độ trễ ở W9"],
                 ["Pipeline chạy từng frame e1pipe và benchmark FPS/độ trễ", "Phần mềm, nghiên cứu", "scripts/pipeline/e1pipe.py; scripts/kaggle/w9_e1pipe_bench.py; results/W09/benchmark/; Kaggle run 18, 18b, 20", f"Hoàn thành W9 trên val: cổng tái tạo đạt, cấu hình vận hành {CHOICE} (luật C), ổn định 60 phút đạt; benchmark cố định trên test ở W11 (mục 5.3.12)"],
                 ["Feature freeze hệ thống đã đánh giá trên test", "Phần mềm", "data/manifests/freeze_w11.json; scripts/experiments/w11_freeze.py --check (chạy trong pytest và mọi job W11); tag w11", "Hoàn thành W11; sửa đổi sau freeze cần ADR và cập nhật tệp khóa (mục 5.3.12)"],
                 ["Benchmark cố định trên test, độ bền, đánh giá ngoài phân phối", "Nghiên cứu", "results/W11/benchmark/, results/W11/robustness/, results/W11/ood/; Kaggle run 25, 26, 27c, 27d; docs/w11/W11_PLAN.md", "Hoàn thành W11, chỉ báo cáo (mục 5.3.12, 5.4.11)"],
                 ["Ablation một yếu tố trên val, ablation suy luận UAVDB", "Nghiên cứu", "results/W12/ablation/, results/W12/uavdb/; Kaggle run 28, 29a; docs/w12/W12_PLAN.md", "Hoàn thành W12, chỉ báo cáo; hệ thống không đổi (mục 5.3.13, 5.4.12)"],
                 ["Video demo hệ thống cuối và bundle dashboard phát lại", "Phần mềm, tài liệu", "results/W13/kaggle_run_30/ (demo_index.json, SHA-256 video); scripts/kaggle/w13_demo.py, scripts/demo/; video ở Google Drive demo/W13", "Hoàn thành W13 (mục 5.2)"],
                 ["Báo cáo, model card, dataset card, hướng dẫn tái lập", "Tài liệu", "Tag w04 (release W4), w05, w08 (release W8), w11 (release W11), w14 (release v1.0); Evidence/W01–W14", "Hoàn thành (release v1.0, W14)"]],
                [5.0, 2.0, 6.2, 3.0], size=8.5, key="t_artifacts")
        c.para("Đóng góp của đồ án được xác định ở mức kỹ thuật, có thể kiểm chứng bằng số liệu:")
        c.bullets([
            "(C1) Quy trình chuẩn bị và đánh giá dữ liệu theo video cho bài toán phát hiện UAV từ mặt đất: chia dữ liệu theo video để tránh rò rỉ, sàng lọc cảnh gần trùng, kiểm chứng chiều lệch nhãn bằng hai phương pháp độc lập có nhóm đối chứng và luật quyết định đặt trước, và review nhãn có quy tắc ghi rõ.",
            "(C2) So sánh có kiểm soát nhiều cấu hình detector (YOLOv8n @640/@960, YOLO11n, YOLOv8s, RT-DETR-l) trên cùng split, cùng ngân sách huấn luyện, mỗi biến thể chỉ đổi một yếu tố, có phân tích theo lớp, theo cỡ vật thể và luật chọn mô hình đặt trước, dùng PyTorch [9] và Ultralytics [12].",
            "(C3) Đánh giá tác động của thông tin thời gian (tracking và xác nhận nhiều khung hình) lên tỷ lệ cảnh báo giả, trong giới hạn dữ liệu không có nhãn track ID.",
            "(C4) Nguyên mẫu phần mềm đầu-cuối và bộ minh chứng tái lập (mã nguồn, cấu hình, SHA-256, tag release, thư mục Evidence theo tuần)."])
        c.para(f"Đóng góp của từng thành viên được ghi theo Issue và commit trên GitHub, tổng hợp ở Bảng {R('t_alloc')} và cập nhật trong báo cáo công việc hằng tuần. Hai thành viên review chéo Pull Request của nhau; báo cáo ghi trung thực các tuần chưa có review.")

    def s15(c):
        c.para(f"Báo cáo gồm sáu chương. Bảng {R('t_chapters')} nêu câu hỏi mà mỗi chương trả lời; các đoạn dưới đây tóm tắt nội dung.")
        c.table("Câu hỏi mà mỗi chương trả lời.", ["Chương", "Câu hỏi trả lời"],
                [["I. Giới thiệu", "Bài toán là gì, vì sao cần giải quyết, mục tiêu và phạm vi đến đâu?"],
                 ["II. Cơ sở lý thuyết", "Những phương pháp phát hiện, theo dõi và đánh giá nào làm nền tảng cho giải pháp?"],
                 ["III. Yêu cầu, dữ liệu, phương pháp", "Hệ thống cần đáp ứng gì, dữ liệu được chuẩn bị và kiểm soát ra sao, thí nghiệm được thiết kế thế nào?"],
                 ["IV. Thiết kế hệ thống", "Các mô-đun được tổ chức và kết nối như thế nào?"],
                 ["V. Cài đặt và thực nghiệm", "Kết quả đo được là bao nhiêu, lỗi nằm ở đâu?"],
                 ["VI. Kết luận", "Đồ án đạt được gì, còn hạn chế gì, nên phát triển tiếp theo hướng nào?"]],
                [5.0, 11.2], key="t_chapters")
        for t in [
            "Chương I trình bày bối cảnh giám sát UAV quanh sân bay, các nguồn dữ liệu công khai và giới hạn của chúng, mục tiêu định lượng, phạm vi MVP, sản phẩm dự kiến và đóng góp.",
            "Chương II tóm tắt kiến thức nền về phát hiện vật thể một giai đoạn (YOLO) và dựa trên Transformer (RT-DETR), theo dõi đa đối tượng theo hướng tracking-by-detection (ByteTrack, BoT-SORT), các độ đo mAP, HOTA, IDF1, và so sánh các công trình liên quan.",
            "Chương III phân tích yêu cầu chức năng và phi chức năng, mô tả dữ liệu Svanström cùng quy trình kiểm định, chia dữ liệu theo video và xử lý lệch nhãn, phương pháp đề xuất và giao thức thí nghiệm.",
            "Chương IV trình bày kiến trúc hệ thống từ đọc video, phát hiện, theo dõi, cảnh báo theo ROI tới API, dashboard và nhật ký; thiết kế dữ liệu và các rủi ro bảo mật, riêng tư.",
            "Chương V mô tả môi trường cài đặt và kết quả thực nghiệm: detector baseline và các cấu hình đối chứng, tracker, cảnh báo, tốc độ xử lý, cùng phân tích lỗi theo lớp và cỡ vật thể.",
            "Chương VI tổng kết mức độ đạt mục tiêu, các hạn chế về dữ liệu và phương pháp, và đề xuất hướng phát triển."]:
            c.para(t)

    # ======================================================================== 2.1, 2.2 (bản nháp của An)
    def chapter2(c, text, intro=None, tkey="t_related", widths=(2.4, 1.9, 2.5, 2.4, 2.4, 2.4, 2.4), tsize=7.5):
        if intro:
            c.para(intro, italic=True)
        lines = text.splitlines()
        i, pend_table_cap = 0, None
        while i < len(lines):
            ln = lines[i].rstrip()
            s = ln.strip()
            if not s or s.startswith("<!--"):
                i += 1; continue
            if s.startswith("### "):
                h = re.sub(r"^(\d+\.\d+\.\d+)\.\s*", r"\1 ", s[4:])
                c.heading3(h); i += 1; continue
            if s == "$$":
                j = lines.index("$$", i + 1)
                eq = next(EQ_FILES)
                from PIL import Image
                with Image.open(eq) as im:
                    natural_cm = im.size[0] / 300 * 2.54          # anh render o 300 dpi, co chu 15 pt
                c.picture(eq, min(14.0, 0.8 * natural_cm)); i = j + 1; continue
            if s.startswith("```mermaid"):
                j = next(k for k in range(i + 1, len(lines)) if lines[k].strip() == "```")
                cap = next(lines[k] for k in range(j + 1, len(lines)) if lines[k].strip().startswith("**Hình"))
                cap = re.sub(r"^\*\*Hình [\d.]+\.?\*\*\s*", "", cap.strip())
                c.image(a.fig_w4 / "fig_w4_tracking_by_detection.png", 6.6, cap, "f_tbd")
                i = j + 1; continue
            if s.startswith("**Hình"):
                i += 1; continue                   # da dung lam chu thich o tren
            if re.match(r"^\*\*Bảng [\d.]+\.?", s):
                pend_table_cap = re.sub(r"^\*\*Bảng [\d.]+\.?\s*", "", s).rstrip("*").strip(); i += 1; continue
            if s.startswith("|"):
                rows = []
                while i < len(lines) and lines[i].strip().startswith("|"):
                    cells = [x.strip() for x in lines[i].strip().strip("|").split("|")]
                    if not all(re.fullmatch(r"-+", x) for x in cells):
                        rows.append([re.sub(r"\*\*(.+?)\*\*", r"\1", x) for x in cells])
                    i += 1
                c.table((pend_table_cap or "So sánh") + " (Lê Ngọc An tổng hợp).", rows[0], rows[1:],
                        list(widths), size=tsize, key=tkey)
                pend_table_cap = None; continue
            s = s.replace("Bảng 2.1", f"Bảng {R('t_related')}").replace("Hình 2.1", f"Hình {R('f_tbd')}")
            c.md(s); i += 1

    def s21(c):
        chapter2(c, part21)

    def s22(c):
        chapter2(c, part22)

    def s23(c):
        chapter2(c, S23, tkey="t_tech", widths=(2.2, 3.6, 3.6, 6.8), tsize=7.5)

    # ======================================================================== 3.2
    def s32(c):
        K = a.kaggle_w2
        c.heading3("3.2.1 Nguồn dữ liệu và dataset card")
        c.para("Dữ liệu chính là bộ Drone-detection-dataset của Svanström và cộng sự [11], tải thủ công ngày 04/10/2026, giấy phép CC0-1.0 theo repository. Toàn vẹn dữ liệu trên Kaggle được kiểm tra: 1.303/1.303 tệp khớp SHA-256 với bản W1 (checksum_verification.csv). Video được giải mã bằng OpenCV [8].")
        c.table("Dataset card tóm tắt.", ["Thông tin", "Giá trị (nguồn)"],
                [["Số video có nhãn", "650: hồng ngoại 365 (320×256), khả kiến 285 (640×512), 30 fps (video_inventory.csv)"],
                 ["Số frame giải mã", "203.328 (stage_status.json, Kaggle run 01)"],
                 ["Lớp (số video)", "Airplane 133, Bird 130, Drone 271, Helicopter 116"],
                 ["Nhãn", "MATLAB *_LABELS.mat đọc bằng mcos-decoder; mỗi frame tối đa 1 hộp (x, y, w, h); không có track ID"],
                 ["Metadata", "Video_dataset_description.xlsx: cảm biến, lớp, số thứ tự, khoảng cách (CLOSE 133 / MEDIUM 292 / DISTANT 225)"],
                 ["Phần cứng xử lý", "Kaggle CPU 4 lõi, Python 3.13, OpenCV 4.14 (env.json)"]],
                [3.8, 12.4], key="t_card")
        c.heading3("3.2.2 Thống kê lớp và kích thước vật thể")
        c.image(K / "fig_videos_by_modality_class.png", 12, "Số video theo modality và lớp (Kaggle run 01).", "f_videos")
        c.table("Thống kê kích thước hộp bao (diện tích px²; nhỏ: dưới 32×32 = 1.024 px²; class_stats.csv).",
                ["Modality", "Lớp", "Video", "Frame", "Tỷ lệ hộp nhỏ", "Diện tích trung vị"],
                [["IR", "Airplane", 74, "23.243", "96,4%", "197"], ["IR", "Bird", 79, "24.854", "100%", "178"],
                 ["IR", "Drone", 157, "49.043", "98,9%", "219"], ["IR", "Helicopter", 55, "16.955", "86,3%", "381"],
                 ["V", "Airplane", 59, "18.585", "45,2%", "1.269"], ["V", "Bird", 51, "16.118", "82,3%", "702"],
                 ["V", "Drone", 114, "35.496", "60,5%", "900"], ["V", "Helicopter", 61, "19.034", "22,7%", "4.804"]],
                [2.4, 3.0, 2.2, 2.6, 3.2, 3.2], key="t_bbox")
        c.image(K / "fig_bbox_area_by_class.png", 14, "Phân bố diện tích hộp bao theo lớp và modality (Kaggle run 01).", "f_bbox")
        c.heading3("3.2.3 Chất lượng nhãn")
        c.para("Audit tự động trên toàn bộ 650 video (docs/w2/annotation_audit_w2.md) cho kết quả:")
        c.bullets(["Không có hộp nằm ngoài ảnh, có chiều rộng/cao ≤ 0 hoặc giá trị NaN.",
                   "253 video có số mục nhãn khác số frame; 231 video dư đúng một mục. Nhóm này tập trung theo lớp: toàn bộ 114 video Drone khả kiến, 40 video Bird khả kiến và 77 video Bird hồng ngoại. Vì vậy không thể loại bỏ nhóm này mà không mất lớp Drone (ADR-0004).",
                   "58 video có bước nhảy tâm hộp lớn; một phần do camera xoay hoặc zoom, nên giả định camera cố định không đúng cho toàn bộ dữ liệu."])
        c.para(f"Để quyết định cách dùng video dư một mục, nhóm đo độ nhạy: nếu tỷ lệ cặp frame liên tiếp có IoU ≥ 0,5 đạt từ 90% trở lên thì việc lệch một frame hầu như không làm đổi kết quả khớp ở ngưỡng IoU 0,5 của mAP@0.5. Kết quả ở Hình {R('f_offset_sens')}: Drone dư một mục đạt 98,6% (95 video) và Bird dư một mục đạt 95,3% (34 video), nên nhóm này được giữ lại với cách căn frame i ↔ nhãn i (offset 0). Nhóm Bird thiếu nhãn chỉ đạt 87,5% và bị loại.")
        c.image(a.fig_w3 / "fig_w3_offset_sensitivity.png", 14, "Độ nhạy với lệch một khung hình theo nhóm video khả kiến (Kaggle run 03a, offset_sensitivity_summary.json).", "f_offset_sens")
        c.para("Nhóm cũng thăm dò chiều lệch bằng bảng xem có nhóm đối chứng, với luật chấm đặt trước (ADR-0004 mục 6). Ở nhóm đối chứng, người xem chỉ chọn đúng 53% (8/15 lựa chọn rõ ràng), thấp hơn ngưỡng 80%, nên phương pháp xem không đủ tin cậy và chiều lệch được ghi là chưa xác định. Kết quả này chỉ là thăm dò, không phải review mù độc lập, vì khóa đáp án nằm cùng gói kết quả với bảng xem.")
        c.para("Sau khi phân tích baseline A (mục 5.4), nhóm ghi nhận thêm: 111/114 video Drone khả kiến dư một mục có đúng một mục nhãn rỗng (annotation_audit.csv); ở cả 92 video Drone đã xuất, mục rỗng đó rơi vào frame 0 (yolo_manifest.csv.gz), trong khi review v2 thấy drone ngay ở frame 0. Chi tiết này nghiêng về giả thuyết mục đầu tiên là mục thừa (nhãn đúng của frame i là mục i + 1).")
        # --- W4: hai kiểm chứng độc lập
        g, gc, gr = OFF["groups"]["Drone|plus1"], OFF["groups"]["control_equal"], GS["groups"]
        ex = GS["exploratory_center"]
        c.para("Tuần 4 kiểm chứng chiều lệch bằng hai phương pháp độc lập, cùng luật quyết định đặt trước (ADR-0006, PR #43, 22/10/2026): phương pháp được coi là tin cậy khi nhóm đối chứng (video khớp số nhãn, mặc định đúng offset 0) có ≥ 80% video nghiêng đúng chiều và sign test theo video p < 0,01; chỉ khi đó mới xét nhóm dư một mục. Đơn vị kiểm định là video vì các frame trong cùng video không độc lập.")
        c.bullets([
            "Run 06 (dự đoán của baseline A trên val): so IoU giữa hộp dự đoán và nhãn i, nhãn i + 1 (scripts/kaggle/w4_offset_check.py).",
            "Tập chuẩn CVAT: Lê Ngọc An vẽ lại 168 ảnh từ 157 video khi chưa biết đáp án; khóa đáp án tách riêng và chỉ mở sau khi annotation được commit (PR #53, #54; scripts/dataset/score_cvat_gold.py)."])
        c.table("Kiểm chứng chiều lệch nhãn theo luật đặt trước (offset_check_summary.json; gold_score.json).",
                ["Phương pháp", "Đối chứng: video nghiêng về i / tổng, p", "Drone dư 1 mục: video nghiêng về i+1 / tổng, p", "Kết luận theo luật"],
                [["Run 06 (IoU dự đoán)", f"{gc['videos'] - gc['videos_i1_better']}/{gc['videos']}, p = {pv(gc['sign_test_p'])}",
                  f"{g['videos_i1_better']}/{g['videos']}, p = {pv(g['sign_test_p'])}", "UNDETERMINED (đối chứng không đạt)"],
                 ["Tập chuẩn CVAT (IoU hộp vẽ tay)", f"{gr['control_equal']['videos'] - gr['control_equal']['videos_i1_better']}/{gr['control_equal']['videos']}, p = {pv(gr['control_equal']['sign_test_p'])}",
                  f"{gr['Drone|plus1']['videos_i1_better']}/{gr['Drone|plus1']['videos']}, p = {pv(gr['Drone|plus1']['sign_test_p'])}", "UNDETERMINED (đối chứng không đạt)"]],
                [4.0, 4.2, 4.6, 3.4], size=8.5, key="t_offset")
        bl = ex["box_vs_label"]
        c.para(f"Theo luật, cả hai phương pháp đều chưa kết luận được nên dữ liệu huấn luyện tuần 4 giữ nguyên e1-yolo-v1 (offset 0). Tập chuẩn cho thêm một phát hiện về nhãn gốc (Hình {R('f_cvat')}): hộp vẽ tay có tâm gần như trùng nhãn (trung vị lệch {vn(bl['median_center_dist_px'], 1)} px; {vn(100 * bl['frac_center_dist_le_10px'], 1)}% ảnh lệch không quá 10 px) nhưng diện tích chỉ bằng khoảng {vn(bl['median_area_ratio_annot_over_label_i'], 2)} lần hộp nhãn. Như vậy hộp nhãn của bộ dữ liệu rộng hơn vật thể nhiều, và IoU chịu ảnh hưởng của độ rộng hộp nhiều hơn của vị trí.")
        c.image(a.fig_w4 / "fig_w4_cvat_box_vs_label.png", 13.5, "Hộp vẽ lại trên tập chuẩn so với nhãn gốc: lệch tâm và tỷ lệ diện tích (cvat_gold_an_20261028.zip, gold_KEY.zip).", "f_cvat")
        e = ex["groups"]
        c.para(f"Phân tích thăm dò (thêm sau khi xem kết quả, không thay luật): dùng khoảng cách tâm thay cho IoU, {e['Drone|plus1']['videos_closer_to_i1']}/{e['Drone|plus1']['videos']} video Drone dư một mục gần nhãn i + 1 hơn (p = {pv(e['Drone|plus1']['sign_test_p'])}), trong khi đối chứng có {e['control_equal']['videos'] - e['control_equal']['videos_closer_to_i1']}/{e['control_equal']['videos']} video gần nhãn i (p = {pv(e['control_equal']['sign_test_p'])}). Hai phương pháp độc lập cùng nghiêng về offset 1 cho Drone dư một mục, nhưng đối chứng của cả hai đều chưa đủ mạnh, nên việc đổi dữ liệu cần một ADR mới có luật đặt trước. Tuần 7 chưa làm ADR này vì ưu tiên thí nghiệm hậu xử lý (mục 5.3.7); dữ liệu huấn luyện vẫn là e1-yolo-v1.")
        c.para(f"Review nhãn lần 2 xem 358 video, mỗi video 8 frame (trải đều và frame có bước nhảy lớn nhất) kèm ảnh phóng to quanh hộp, có hỗ trợ công cụ. Quy tắc: SAI_NHAN khi hộp rỗng trong lúc vật thể nhìn rõ ở chỗ khác hoặc một đoạn dài thiếu nhãn dù vẫn thấy vật thể; KHONG_RO khi không đủ thông tin. Kết quả nêu ở Bảng {R('t_review')}. Ở tuần 4, Lê Ngọc An review độc lập {AG['videos']} video chọn ngẫu nhiên: đồng ý {AG['agree']}/{AG['videos']} ({vn(AG['percent_agree'], 1)}%), Cohen's κ = {vn(AG['cohen_kappa'], 2)} (review_v2_agreement.json); cả {AG['videos'] - AG['agree']} video lệch đều do hai người dùng tiêu chí khác nhau (\"thấy vật thể\" so với \"hộp chứa vật ở mọi frame\"). Ở tuần 5, hai người thống nhất tiêu chí \"chỉ cần một frame vật nằm ngoài hộp hoặc nhãn rỗng khi vật nhìn thấy\"; An xem lại và cả {len(ADJ)} video được chốt SAI_NHAN, đều thuộc tập train (review_v2_adjudication.csv). Danh sách này là đầu vào cho việc sửa hoặc loại video; tới hết tuần 7 việc này chưa thực hiện và chỉ làm cùng một phiên bản dữ liệu mới có ADR.")
        c.table("Kết quả review nhãn v2 (review_v2_summary.json).", ["Kết luận", "Số video", "Ghi chú"],
                [["OK", 283, "Bao gồm trường hợp lệch một frame ngay tại điểm chuyển cảnh"],
                 ["SAI_NHAN", 60, "Tập trung ở lớp Bird; 10 video \"không có nhãn\" thực tế có vật thể bay → không dùng làm ảnh âm tính"],
                 ["KHONG_RO", 15, "Vật thể quá mờ hoặc khung hình không đủ thông tin"]],
                [3.0, 2.4, 10.8], key="t_review")
        c.heading3("3.2.4 Chia train/val/test")
        c.para("Đơn vị chia là video (tệp video và nhãn luôn cùng một tập), phân tầng theo modality × lớp, tỷ lệ 70/15/15, seed chọn bằng tìm kiếm tất định (cơ sở 20261011, chọn 20261217) để cân bằng thêm theo số frame, số hộp và khoảng cách. Không chia theo frame. Tăng cường dữ liệu chỉ áp dụng trên train; ngưỡng chọn trên val; test khóa tới đánh giá cuối. Giao thức split được cả hai thành viên duyệt (ADR-0003; An 26/10, Quang 27/10/2026) và đóng băng tại tag w04 với SHA-256 7e39940e…; từ sau tag này split không thay đổi.")
        c.table("Split v1 (data/splits/video_split_v1.csv).", ["Tập", "Video", "Frame", "Frame có hộp"],
                [["train", 454, "142.187", "136.013"], ["val", 98, "30.545", "28.943"], ["test", 98, "30.596", "29.596"]], [3, 3, 4, 4], key="t_split")
        c.image(a.fig_w2 / "fig_split_v1_by_class.png", 11, "Số video theo lớp trong từng tập của split v1.", "f_split")
        c.para("Nguy cơ rò rỉ còn lại: 562 cặp video khác tập có khung hình gần giống theo dHash (437 cặp cùng lớp) do dữ liệu thu ở ít vị trí; 123/279 cặp video hồng ngoại – khả kiến cùng lớp và số thứ tự nằm khác tập nhưng chưa có bằng chứng là cùng sự kiện. Vì vậy báo cáo không khẳng định tập test là \"cảnh chưa thấy\".")
        c.heading3("3.2.5 Dữ liệu huấn luyện cho detector (tuần 3–4)")
        c.para(f"Theo ADR-0004, baseline A chỉ dùng ảnh khả kiến (640×512), bốn lớp Airplane = 0, Bird = 1, Drone = 2, Helicopter = 3, lấy 1 frame trên 10 frame, chỉ xuất train và val. Quá trình chọn video và kết quả xuất được thể hiện ở Hình {R('f_funnel')}, Hình {R('f_yolo')} và Bảng {R('t_yolo')}. Mọi cấu hình so sánh ở tuần 4 dùng đúng tập này (cùng fingerprint).")
        c.image(a.fig_w3 / "fig_w3_data_funnel.png", 15, "Từ video khả kiến tới tập huấn luyện e1-yolo-v1 (Kaggle run 03b, inclusion_decisions.csv).", "f_funnel")
        c.image(a.fig_w3 / "fig_w3_yolo_images.png", 15.5, "Số ảnh theo lớp và cỡ hộp bao trong tập e1-yolo-v1 (dataset_stats.csv).", "f_yolo")
        c.table("Tập e1-yolo-v1 (dataset_card.json, fingerprint d0ac7e23…).", ["Tập", "Video", "Ảnh", "Ảnh có hộp", "Ảnh không nhãn", "Hộp nhỏ / vừa / lớn"],
                [["train", 178, "5.667", "5.544", 123, "3.041 / 1.894 / 609"], ["val", 38, "1.202", "1.162", 40, "475 / 574 / 113"]],
                [2.0, 2.0, 2.4, 2.6, 2.6, 4.6], key="t_yolo",
                note="Giới hạn: tập val chỉ còn 3 video Bird (73 ảnh có hộp) nên AP lớp Bird trên val dao động lớn; 77/242 video khả kiến thuộc train và val chưa được xem bằng mắt. Cả 40 ảnh val không nhãn đều có vật thể thật (Lê Ngọc An xem bằng mắt ở tuần 6, mục 5.4.5), nên \"ảnh không nhãn\" không phải ảnh nền trời trống.")
        c.heading3("3.2.6 Dữ liệu bổ sung (tuần 9–12, ADR-0011, ADR-0013, ADR-0014 và ADR-0018)")
        nd = COV["non_drone_minutes"]
        c.para(f"Thuyết minh mục 13 đặt mục tiêu đo cảnh báo giả trên ít nhất 2 giờ video không có UAV. Toàn bộ phần khả kiến không có lớp Drone của Svanström chỉ dài {vn(COV['non_drone_minutes_all_splits'], 1)} phút cho cả ba tập (train {vn(nd['train'], 1)}, val {vn(nd['val'], 1)}, test {vn(nd['test'], 1)} phút; results/W06/dataset_coverage.json), và ảnh không nhãn của bộ dữ liệu đều có vật thể (mục 5.4.5). Vì vậy mục tiêu này không đạt được nếu chỉ dùng Svanström. Bộ dữ liệu cũng chỉ quay ban ngày với ba loại drone ở ba sân bay Thụy Điển [11].")
        c.para("Nhóm khảo sát các nguồn bổ sung (docs/w7/data_expansion_proposal.md) và chốt kế hoạch trong ADR-0011 (Quang soạn, An duyệt và sửa hai điều kiện). Svanström vẫn là nguồn duy nhất cho huấn luyện, chọn mô hình và đánh giá cuối; không trộn ảnh Drone từ nguồn khác vào tập train trước tuần 11. Các nguồn mới chỉ dùng để đánh giá, trừ một thí nghiệm có điều kiện:")
        c.bullets([
            "Tập âm tính e1-neg-v1 (ADR-0013, An duyệt ngày 17/11/2026, PR #111; thay kế hoạch video tự quay của ADR-0011 mục 2 và 8): video Wikimedia Commons có giấy phép tự do ghi riêng từng tệp, video Pixabay (bản tóm tắt Content License đã đọc ngày 16/11/2026; chỉ clip không có người, logo, nhãn hiệu, không phân phối lại) và 21 video val không có Drone; Pexels chỉ dự phòng. Mỗi clip có manifest (nguồn, tác giả, giấy phép, SHA-256), được hai người sàng lọc bằng mắt, chuẩn hóa như Svanström (cắt giữa 5:4, 640×512, 30 fps) trên Kaggle, và gán vào neg_train hoặc neg_eval theo nguồn và người đăng trước khi chạy detector. Mục tiêu ≥ 120 phút; thiếu thì báo thời lượng thực có. Cảnh báo giả/giờ báo riêng theo từng nguồn.",
            "Lý do bỏ video tự quay: nhóm không chắc chắn về quy định quay gần khu vực sân bay và lịch tuần 7 không thực hiện được. FBD-SV-2024 [20] (clip chim bay trong video giám sát) được đưa lại vào neg_eval ở tuần 8, chỉ để đánh giá (ADR-0014, An duyệt PR #114). Thông tin giấy phép vẫn mâu thuẫn: trang Figshare để trống mục giấy phép và mô tả ghi chỉ dùng cho học tập, nghiên cứu, không thương mại, trong khi metadata của bản ghi ghi CC BY 4.0 (lưu ở data/manifests/license_evidence/, truy cập 17/11/2026). Cả hai cách đọc đều cho phép cách dùng của đồ án; nhóm áp ràng buộc chặt hơn: không thương mại, ghi công, không phân phối lại video, frame hay nhãn, số đo báo riêng theo nguồn.",
            f"Trạng thái tuần 9: FBD-SV-2024 đã chuẩn hóa ({NEG['clips']} clip, {vn(NEG['minutes'], 2)} phút sau khi đưa về 30 fps) và đo cảnh báo sai (mục 5.4.8). Danh sách {len(CAND)} ứng viên Wikimedia Commons ({vn(sum(float(r['duration_s']) for r in CAND) / 60, 1)} phút trước sàng lọc) lập từ API gốc theo giao thức viết trước (docs/w9/neg_screening_protocol.md: loại clip có người, logo, chữ, cảnh chỉnh sửa; hai người sàng lọc trên hai tệp riêng; chia neg_train/neg_eval theo nhóm tác giả, khoảng 1/4 thời lượng vào neg_train). Sàng lọc hai người chuyển sang tuần 10; Pixabay chưa làm.",
            f"Trạng thái tuần 10 (ADR-0018, An duyệt PR #163): Pixabay không dùng được cho học máy khi chưa có cho phép (Terms of Service), nên bù bằng Wikimedia Commons v2 và AirBirds [22]. Commons v1 giữ {len(CV['v1'])}/{len(CVC['v1'])} clip, v2 giữ {len(CV['v2'])}/{len(CVC['v2'])} clip (chỉ giữ khi cả hai người cùng giữ); neg_train {sum(r['split'] == 'neg_train' for v in CV for r in CV[v])} clip, neg_eval {sum(r['split'] == 'neg_eval' for v in CV for r in CV[v])} clip, chia theo nhóm tác giả. AirBirds: chuỗi ảnh 5 fps từ camera giám sát tại sân bay, chỉ dùng neg_eval, đọc ảnh trực tiếp từ kho Hugging Face bằng HTTP Range và không lưu ảnh ở đâu (CC BY-NC-SA 4.0); quy tắc tách chuỗi viết sau khi xem tên tệp, trước khi tải ảnh (An yêu cầu sửa hai lần, PR #165); {len(ABK)} chuỗi ở phần 0–4 được hai người sàng lọc, giữ {sum(r['keep'] == 'True' for r in ABK)}. Tổng neg_eval của năm nguồn là {vn(NE10['total_with_airbirds_run23']['minutes'], 1)} phút, đạt mục tiêu 120 phút (mục 5.4.9).",
            f"Thí nghiệm hard negative e1-yolo-v1-hn: điều kiện kích hoạt đạt trên FBD-SV-2024 ở tuần 9 (mục 5.4.8). Luật đặt trước: chỉ chạy khi trên neg_eval có ít nhất một cảnh báo sai của R1 hoặc detection Drone ở ≥ 1% số frame; chọn khi mAP@0.5:0.95 không giảm quá 0,01, recall Drone không giảm quá 0,02, event recall R1 không giảm và số frame có detection Drone trên neg_eval giảm ≥ 30%. Kết quả tuần 10 (mục 5.3.10): thêm {th(DCH['frames_added'])} frame neg_train, số frame Drone sai trên neg_eval giảm {vn(100 * HN10['conditions']['4_neg_eval_drone_frames_reduction_ge_30pct']['reduction'], 1)}% nhưng recall Drone giảm {vn(HN10['conditions']['2_drone_recall_drop_le_0.02']['v1'] - HN10['conditions']['2_drone_recall_drop_le_0.02']['hn'], 3)} > 0,02, nên giữ v1.",
            "Đánh giá ngoài phân phối (tuần 11, mục 5.4.11): phần RGB test của Anti-UAV300 [13] và UAVDB [24] (thay DUT Anti-UAV [21] sau khi kiểm giấy phép bộ gốc), cùng biến đổi tổng hợp của tập test; báo trong bảng riêng, không dùng để chọn mô hình hay ngưỡng. Kiểm giấy phép ở #188: UAVDB theo dữ liệu nguồn là CC BY-NC-SA 4.0 (bản ghi Zenodo ghi CC BY 4.0), Anti-UAV300 không ghi giấy phép dữ liệu; cả hai giữ needs_review, hai thành viên ghi nhận đủ cho đánh giá nội bộ không thương mại (ADR-0011 mục 6). Không lưu ảnh hay video vào kho mã, Drive hoặc Output Kaggle; dataset Kaggle của bản con Anti-UAV300 để riêng tư.",
            "Không dùng VisDrone, UAVDT (camera trên UAV nhìn xuống), các bộ quay từ máy bay hoặc chỉ có hồng ngoại, video YouTube và các bộ gộp không rõ nguồn gốc (có thể chứa chính frame của Svanström). Trạng thái giấy phép từng nguồn ghi trong data/manifests/license_matrix.csv (cập nhật 02/12/2026: Wikimedia Commons và AirBirds usable, AirBirds chỉ cho neg_eval, theo ADR-0018 cả hai thành viên đã duyệt; FBD-SV-2024 usable chỉ cho đánh giá; Pixabay needs_review, chưa dùng khi chưa có cho phép)."])

    # ======================================================================== 4.3, 4.4 (bản nháp của An, tuần 9)
    TCAP9 = {"4.3": iter([("Các mô-đun của pipeline e1pipe (Lê Ngọc An).", [3.0, 7.4, 5.8], "t_modules"),
                          ("Giao diện giữa các mô-đun (Lê Ngọc An; cài đặt ở scripts/pipeline/e1pipe.py).", [3.8, 4.4, 8.0], "t_iface"),
                          ("Tình huống lỗi và biên của pipeline, hành vi đã kiểm (Lê Ngọc An).", [4.4, 11.8], "t_errors"),
                          ("Hai luật cảnh báo của mô-đun (ADR-0009, alert_e1_v1; giữ nguyên bảng của v0.8).", [2.8, 5.4, 8.0], "t_alert_rules")]),
             "4.4": iter([("Mô hình đe dọa của hệ thống thí nghiệm và demo cục bộ (Lê Ngọc An).", [3.0, 3.6, 5.4, 4.2], "t_threat"),
                          ("Checklist bảo mật và quyền riêng tư, trạng thái tại tuần 9 (Lê Ngọc An).", [4.8, 2.8, 8.6], "t_seccheck")])}

    def chapter4b(c, text, sec):
        lines, i, sub = text.splitlines(), 0, 0
        while i < len(lines):
            raw = lines[i].strip(); s_ = raw.replace("`", "")
            if not s_ or s_.startswith("<!--"):
                i += 1; continue
            if s_.startswith("### "):
                sub += 1; c.heading3(f"{sec}.{sub} {s_[4:].strip()}"); i += 1; continue
            if raw.startswith("```"):
                j = next(k for k in range(i + 1, len(lines)) if lines[k].strip() == "```")
                for ln in lines[i + 1:j]:
                    q = c.para(ln.rstrip())
                    for r in q.runs:
                        r.font.name = "Consolas"; r.font.size = Pt(8)
                    q.paragraph_format.space_after = Pt(0)
                i = j + 1; continue
            if s_.startswith("|"):
                rows = []
                while i < len(lines) and lines[i].strip().startswith("|"):
                    cells = [re.sub(r"\*\*(.+?)\*\*", r"\1", x.strip().replace("`", "")) for x in lines[i].strip().strip("|").split("|")]
                    if not all(re.fullmatch(r"-+", x) for x in cells):
                        rows.append(cells)
                    i += 1
                cap, wd, key = next(TCAP9[sec])
                c.table(cap, rows[0], rows[1:], wd, size=8, key=key)
                continue
            if s_.startswith("- "):
                c.md(s_[2:], style="List Bullet"); i += 1; continue
            c.md(s_); i += 1
        if next(TCAP9[sec], None) is not None:
            raise SystemExit(f"ban nhap {sec}: so bang khac du kien")

    def s43(c):
        c.para("Bản nháp của Lê Ngọc An (Issue #133, PR #140); Quang review, An sửa các nhận định sai trước khi merge. Khi tích hợp, Quang thay đoạn kết quả benchmark bằng số liệu cuối của tuần 9 và cập nhật hai câu về trạng thái PR (danh sách sửa FIX9 trong scripts/reporting/build_w9_project_version.py).", italic=True)
        chapter4b(c, S43, "4.3")

    def s44(c):
        chapter4b(c, S44, "4.4")

    # ======================================================================== 5.2, 5.3.9, 5.4.8 (tuần 9)
    def s52_w9(c):
        c.para("Tuần 9 thay đường chạy theo lô của tuần 5–8 (detector ghi tệp, tracker và luật cảnh báo chạy sau) bằng pipeline chạy từng frame e1pipe (scripts/pipeline/e1pipe.py, Issue #129, PR #137; thiết kế ở mục 4.3). Mỗi frame đi qua giải mã, detector, ByteTrack-e1, engine R1 trực tuyến và ghi FrameResult; độ trễ từng bước được đo trong cùng vòng lặp. Engine R1 trực tuyến và hàm đánh giá trên track log đã lưu dùng chung một mã, nên kết quả cảnh báo của hai cách chạy phải trùng nhau.")
        g = BS["gate_b"]
        c.para(f"Cổng tái tạo (W9_PLAN mục B, viết trước khi chạy): e1pipe cấu hình C0 phải cho lại đúng track và sự kiện của run 17 trên 38 video val. Run 18 đạt: {th(g['matched'])}/{th(g['track_rows_run17'])} dòng track khớp và {g['events_e1pipe']}/{g['events_run17']} sự kiện R1 trùng nhau. Recall Drone mức ảnh ({vn(BS['accuracy']['C0']['drone_recall'], 4)}) và ID switch / 1000 frame ({vn(BS['accuracy']['C0']['idsw_per_1000'], 3)}) của C0 bằng run 17. Vì vậy các số đo tốc độ ở mục 5.3.9 thuộc về đúng hệ thống đã đánh giá độ chính xác ở tuần 8.")

    CFG_NAME = {"C0": "C0: PyTorch fp32", "C1": "C1: PyTorch fp16", "C2": "C2: TensorRT fp16", "CPU": "CPU: PyTorch fp32"}

    def s539(c):
        c.heading3("5.3.9 Tốc độ, độ trễ và chạy ổn định của pipeline (tuần 9)")
        c.para("Luật đo và luật chọn cấu hình vận hành được viết và commit trước khi chạy (docs/w9/W9_PLAN.md mục C, An duyệt). NFR1 yêu cầu ≥ 15 FPS và p95 độ trễ toàn pipeline ≤ 500 ms. Mỗi cấu hình GPU chạy ba lần trên 38 video val (Tesla T4, batch 1, imgsz 640), báo trung vị và khoảng min–max của ba lần; CPU chạy một lần trên 5 video và chỉ để báo cáo. Độ trễ total đo từ lúc đọc frame tới sau khi ghi xong dòng FrameResult. Cấu hình được chọn phải đạt NFR1, không vượt giới hạn suy giảm độ chính xác so với C0 (recall Drone và track recall giảm ≤ 0,01, event recall R1 không giảm, cảnh báo sai R1 trên video không Drone không tăng, ID switch tăng ≤ 10%), rồi lấy FPS cao nhất; các cấu hình trong 5% FPS của nhau thì ưu tiên C0, rồi C1, rồi C2.")
        cand = BS["rule_c"]["candidates"]
        rows = []
        for k in ("C0", "C1", "C2", "CPU"):
            if k in TM:
                m = TM[k]
                guard = "–" if k == "CPU" else ("Đạt" if cand[k]["accuracy_ok"] else "Không đạt") if k != "C0" else "Mốc"
                rows.append([CFG_NAME[k], len(m["reps"]), f"{vn(m['fps_median'], 1)} ({vn(m['fps_min'], 1)}–{vn(m['fps_max'], 1)})",
                             f"{vn(m['p95_total_median'], 1)} ({vn(m['p95_total_min'], 1)}–{vn(m['p95_total_max'], 1)})",
                             vn(m["stage_p50_median_ms"]["detect"], 1), vn(m["gpu_peak_mb_max"], 0) if m["gpu_peak_mb_max"] else "–",
                             "Đạt" if m["fps_median"] >= 15 and m["p95_total_median"] <= 500 else "Không đạt", guard])
            else:
                rows.append([CFG_NAME[k], 0, "Không có kết quả", "–", "–", "–", "–", C2R.get("reason", "–")])
        c.table("Tốc độ và độ trễ theo cấu hình trên 38 video val (trung vị, min–max của các lần đo; results/W09/benchmark/benchmark_summary.json).",
                ["Cấu hình", "Lần đo", "FPS", "p95 total (ms)", "p50 detect (ms)", "GPU đỉnh (MB)", "NFR1", "Giới hạn độ chính xác"],
                rows, [3.4, 1.2, 2.7, 2.6, 1.7, 1.6, 1.4, 1.8], size=8, key="t_bench",
                note="CPU: 5 video, một lần, chỉ báo cáo. Kaggle run 18 (C0, C1, CPU) và run 18b (C2).")
        c.image(a.fig_w9 / "fig_w9_bench.png", 15.5, "FPS và độ trễ p95 total theo cấu hình (trung vị, thanh lỗi min–max), so với ngưỡng NFR1.", "f_bench")
        c.image(a.fig_w9 / "fig_w9_stage.png", 15.5, "p50 độ trễ từng bước của pipeline theo cấu hình (trung vị các lần đo).", "f_stage")
        acc = BS["accuracy"]
        arows = [[CFG_NAME[k], vn(v["drone_recall"], 4), vn(v["drone_precision"], 4), f"{v['r1_detected']}/{v['r1_events']}", v["r1_false_nondrone"],
                  vn(v["track_recall_pooled"], 4), vn(v["idsw_per_1000"], 3)] for k, v in acc.items()]
        c.table("Độ chính xác của từng cấu hình GPU trên val (lần đo 1, lưu đầu ra; cùng hàm đánh giá với tuần 8).",
                ["Cấu hình", "Recall Drone", "Precision Drone", "Sự kiện R1 phát hiện", "Cảnh báo sai R1 (video không Drone)", "Track recall gộp", "ID switch / 1000 frame"],
                arows, [3.4, 1.9, 2.1, 2.1, 2.6, 2.0, 2.3], size=8, key="t_bench_acc")
        st = BS["stability"]
        c.para(f"Kết quả: mọi cấu hình GPU đều vượt xa NFR1; với PyTorch, khoảng 90% thời gian mỗi frame nằm ở detector, các bước tracker, cảnh báo và ghi kết quả cộng lại dưới 1 ms. C1 (fp16) chậm hơn C0 khoảng {vn(100 * (1 - TM['C1']['fps_median'] / TM['C0']['fps_median']), 0)}% dù dùng nửa độ chính xác số; với YOLO11n ở batch 1, chi phí chuyển đổi kiểu dữ liệu có thể lớn hơn phần tiết kiệm tính toán, nhưng phép đo này không tách được nguyên nhân. {C2_TXT}. Theo luật C, cấu hình vận hành là {CHOICE}." + (f" Phân tích thăm dò: C1 (PyTorch fp16) giữ recall Drone {vn(ACC['C1']['drone_recall'], 4)}, gần như bằng C0, nên fp16 riêng nó không giải thích được mức giảm của C2. Mức giảm gắn với runtime TensorRT cùng cách đệm ảnh thành 640×640; W9_PLAN gộp hai yếu tố này nên phép đo không tách được nguyên nhân. Thí nghiệm tách (engine kích thước 640×512 hoặc engine fp32) để ở mục ablation W12, với luật đặt trước." if C2OK and not C2R['accuracy_ok'] else "") + f" CPU chỉ đạt {vn(TM['CPU']['fps_median'], 1)} FPS: hệ thống cần GPU để đạt NFR1.")
        c.para(f"Chạy ổn định (luật đặt trước: RSS phút 60 ≤ 1,10 × RSS phút 10, không lỗi): Kaggle run 20 phát lặp 38 video val trong 60 phút với C0, xử lý {th(ST20['frames'])} frame, {vn(ST20['fps_excl_warmup'], 1)} FPS, p95 total {vn(ST20['latency_ms']['total']['p95'], 1)} ms. RSS tăng từ {vn(st['rss_min10'], 1)} MB lên {vn(st['rss_last'], 1)} MB, tỷ lệ {vn(st['rss_ratio'], 3)}, đạt; bộ nhớ GPU cấp phát giữ nguyên trong suốt lần chạy.")
        c.para(f"RSS tăng gần tuyến tính, khoảng {vn(RGC['rss_slope_mb_per_min'], 2)} MB mỗi phút, nên cần tìm cơ chế dù luật đã đạt. Phân tích thăm dò sau khi xem kết quả (scripts/experiments/w9_rss_growth_check.py): bộ đo giữ toàn bộ {th(RGC['frames'])} dòng độ trễ trong RAM tới cuối lần chạy rồi mới ghi latency.csv.gz. Dựng lại đúng danh sách đó ngoài Kaggle tốn khoảng {vn(RGC['latency_list_mb_estimate'], 0)} MB, tức khoảng {vn(100 * RGC['share_explained'], 0)}% mức tăng RSS {vn(RGC['rss_growth_mb'], 0)} MB. Phần lớn mức tăng vì vậy đến từ bộ đo chứ không từ pipeline; phần còn lại chưa được giải thích. Ở các lần đo sau, bộ đo sẽ ghi độ trễ xuống đĩa theo từng video để phép đo ổn định không bị chính nó làm nhiễu.")
        c.image(a.fig_w9 / "fig_w9_stability.png", 15.5, "RSS và bộ nhớ GPU cấp phát mỗi phút khi chạy liên tục 60 phút với C0 (Kaggle run 20).", "f_stability")
        c.para("Giới hạn: đo trên một loại GPU (Tesla T4 của Kaggle), video đọc từ tệp chứ không từ camera, độ phân giải 640×512 của Svanström. FPS ở đây là năng lực xử lý tối đa khi đọc tệp liên tục; camera thật bị giới hạn bởi FPS nguồn và độ trễ mạng. RSS tăng khoảng 5% trong 50 phút vẫn trong ngưỡng nhưng chưa chứng minh ổn định cho các phiên dài hơn 60 phút. Số đo trên test thực hiện ở tuần 10–11.")

    def s548(c):
        c.heading3("5.4.8 Cảnh báo sai trên tập âm tính FBD-SV-2024 (tuần 9)")
        c.para(f"FBD-SV-2024 [20] gồm các clip chim bay trong video giám sát, không có drone; theo ADR-0014, toàn bộ clip được dùng làm neg_eval, chỉ để đánh giá, và repo chỉ giữ số tổng hợp và ID clip. Kaggle run 19b3 chuẩn hóa {NEG['clips']} clip (1280×720, 25 fps) về cùng định dạng với Svanström: cắt giữa tỷ lệ 5:4, 640×512, 30 fps. Tổng {th(NEG['frames'])} frame, {vn(NEG['minutes'], 2)} phút; clip dài từ {vn(min(float(r['seconds']) for r in PC19), 1)} đến {vn(max(float(r['seconds']) for r in PC19), 1)} giây. Pipeline e1pipe C0, ROI center_hex, cùng luật R0 và R1 với val. Cận trên 95% của tần suất tính theo phân phối Poisson.")
        rows = [[k + (" (chỉ detector)" if k == "R0" else " (theo track)"), NEG[k]["false_alerts"], vn(NEG[k]["per_hour"], 1), vn(NEG[k]["per_hour_upper95"], 1),
                 f"{NEG[k]['clips_with_false_alert']}/{NEG['clips']}"] for k in ("R0", "R1")]
        c.table(f"Cảnh báo sai trên FBD-SV-2024 ({NEG['clips']} clip, {vn(NEG['minutes'], 2)} phút; results/W09/kaggle_run_19/w9_neg_fbdsv/neg_summary.json).",
                ["Luật", "Cảnh báo sai", "Mỗi giờ", "Cận trên 95%/giờ", "Clip có cảnh báo sai"], rows, [4.4, 2.4, 2.4, 3.2, 3.6], size=8.5, key="t_neg")
        c.image(a.fig_w9 / "fig_w9_neg.png", 11.0, "Cảnh báo sai mỗi giờ của R0 và R1 trên FBD-SV-2024, thanh lỗi là cận trên Poisson 95%.", "f_neg")
        ntr = sum(int(r["tracks"]) for r in PC19); nd = sum(int(r["tracks_majority_drone"]) for r in PC19); nb = sum(int(r["tracks_majority_bird"]) for r in PC19)
        c.para(f"R1 giảm {vn(100 * (1 - NEG['R1']['false_alerts'] / NEG['R0']['false_alerts']), 0)}% số cảnh báo sai so với R0, nhưng {vn(NEG['R1']['per_hour'], 1)} cảnh báo sai mỗi giờ (cận trên {vn(NEG['R1']['per_hour_upper95'], 1)}) là quá cao cho vận hành. Nguyên nhân nằm ở detector: {vn(100 * NEG['frac_frames_drone_det'], 1)}% số frame có detection Drone với confidence ≥ 0,25. Phân tích thăm dò (làm sau khi xem kết quả, không phải luật đặt trước): trong {ntr} track của tracker, {nd} track có lớp chiếm đa số là Drone và {nb} track là Bird. Chim nhỏ, xa trong FBD-SV bị nhận gần như toàn bộ thành Drone. Giả thuyết (chưa kiểm): chim trong dữ liệu huấn luyện Svanström thường lớn hơn, nên detector chưa học được chim nhỏ; nếu đúng thì đây là lỗi phân bố dữ liệu huấn luyện, không phải lỗi của luật cảnh báo.")
        c.para("Theo luật đặt trước của ADR-0011 mục 3 (ít nhất một cảnh báo sai R1 trên neg_eval hoặc detection Drone ở ≥ 1% số frame), cả hai điều kiện kích hoạt đều đạt, nên thí nghiệm hard negative e1-yolo-v1-hn được thực hiện ở tuần 10. FBD-SV-2024 chỉ dùng để đánh giá; dữ liệu huấn luyện của thí nghiệm lấy từ neg_train của Wikimedia Commons sau khi hai người sàng lọc xong.")
        c.para("Giới hạn: tổng thời lượng âm tính mới có 19 phút, chưa đạt mục tiêu 2 giờ của NFR3; clip ngắn (trung vị 2 giây) nên mỗi clip bắt đầu bằng một track mới, có thể làm tần suất cảnh báo sai khác với video giám sát liên tục. Tần suất này chỉ đúng cho nguồn FBD-SV, không gộp với nguồn khác. Wikimedia Commons đo ở tuần 10 sau khi sàng lọc, báo riêng theo nguồn.")


    # ======================================================================== 5.3.10, 5.3.11, 5.4.9, 5.4.10 (tuần 10)
    def s5310(c):
        c.heading3("5.3.10 Thí nghiệm hard negative e1-yolo-v1-hn (tuần 10)")
        cd = HN10["conditions"]; v1 = HN10["v1"]; rs = HN10["representative_seed"]
        c.para(f"Mục 5.4.8 cho thấy detector gọi phần lớn chim nhỏ là Drone. ADR-0011 mục 4 (An duyệt từ tuần 6) cho phép đúng một thí nghiệm thêm dữ liệu vào tập train: thêm frame âm tính có nhãn rỗng. Cách áp được viết thành docs/w10/hn_experiment.md ngày 29/11, trước khi có neg_train và trước khi huấn luyện. Dữ liệu e1-yolo-v1-hn = e1-yolo-v1 cộng {th(DCH['frames_added'])} frame neg_train ({DCH['clips']} clip Wikimedia Commons, {vn(DCH['minutes'], 2)} phút, lấy 1 frame mỗi 10 frame); số ảnh train tăng từ {th(DCH['train_images_before'])} lên {th(DCH['train_images_after'])}, danh sách val giữ nguyên (so SHA-256). Cấu hình huấn luyện, phiên bản thư viện và GPU giống v1; ba seed 20261013, 20261029, 20261030 (Kaggle run 22). FBD-SV-2024, AirBirds và test không tham gia huấn luyện hay luật chọn.")
        c.para(f"Luật chọn: chọn -hn chỉ khi đạt cả bốn điều kiện. mAP@0.5:0.95 val trung bình ba seed không thấp hơn v1 quá 0,01; ba điều kiện còn lại so seed đại diện của -hn (seed có mAP trung vị, như ADR-0007) với v1 s20261030, đo bằng cùng pipeline e1pipe C0 trên 38 video val và trên neg_eval (FBD-SV-2024 và Commons neg_eval, {th(v1['neg_frames'])} frame).")
        bs = BS["accuracy"]["C0"]
        rows = [["v1 s20261030 (mốc)", f"TB 3 seed {vn(v1['map_mean'], 4)}", vn(v1["drone_recall"], 4), vn(bs["drone_precision"], 4), f"{v1['r1_detected']}/{v1['r1_events']}",
                 bs["r1_false_nondrone"], vn(bs["track_recall_pooled"], 4), vn(bs["idsw_per_1000"], 3), f"{th(v1['neg_drone_frames'])} ({vn(100 * v1['neg_drone_frames'] / v1['neg_frames'], 2)}%)"]]
        for sd, x in sorted(HN10["per_seed"].items()):
            rows.append([f"-hn s{sd}" + (" (đại diện)" if int(sd) == rs else ""), vn(x["map50_95"], 4), vn(x["drone_recall"], 4), vn(x["drone_precision"], 4),
                         f"{x['r1_detected']}/{x['r1_events']}", x["r1_false_nondrone"], vn(x["track_recall_pooled"], 4), vn(x["idsw_per_1000"], 3),
                         f"{th(x['neg_drone_frames'])} ({vn(100 * x['neg_drone_frames'] / x['neg_frames'], 2)}%)"])
        c.table("v1 và ba seed -hn trên val (38 video) và neg_eval (results/W10/hn/hn_decision.json; v1 C0 từ results/W09/benchmark/benchmark_summary.json).",
                ["Mô hình", "mAP@0.5:0.95", "Recall Drone", "Precision Drone", "Sự kiện R1", "Cảnh báo sai R1 (val không Drone)", "Track recall", "ID sw / 1000", "Frame Drone trên neg_eval"],
                rows, [2.9, 1.8, 1.5, 1.6, 1.3, 1.9, 1.5, 1.4, 2.4], size=7.5, key="t_hn")
        names = {"1_map_mean_drop_le_0.01": "mAP@0.5:0.95 TB 3 seed giảm ≤ 0,01", "2_drone_recall_drop_le_0.02": "Recall Drone giảm ≤ 0,02",
                 "3_r1_event_recall_not_lower": "Event recall R1 không giảm", "4_neg_eval_drone_frames_reduction_ge_30pct": "Frame Drone trên neg_eval giảm ≥ 30%"}
        crow = []
        for k, x in cd.items():
            v_, h_ = x["v1"], x["hn"]
            fmt = (lambda z: vn(z, 4)) if isinstance(v_, float) else (lambda z: th(z) if isinstance(z, int) else str(z))
            crow.append([names[k], fmt(v_), fmt(h_), "Đạt" if x["pass"] else "Không đạt"])
        c.table(f"Áp luật ADR-0011 mục 4, seed đại diện -hn s{rs}.", ["Điều kiện", "v1", "-hn", "Kết quả"], crow, [6.6, 3.0, 3.0, 2.6], size=8.5, key="t_hn_rule")
        c.image(a.fig_w10 / "fig_w10_hn.png", 13.5, "Recall Drone trên val và tỷ lệ frame có detection Drone trên neg_eval (thang log), v1 so với ba seed -hn; vạch đứt là giới hạn recall của luật.", "f_hn")
        dr = cd["2_drone_recall_drop_le_0.02"]
        c.para(f"Kết quả: -hn giảm {vn(100 * cd['4_neg_eval_drone_frames_reduction_ge_30pct']['reduction'], 1)}% số frame có detection Drone trên neg_eval và giữ mAP, nhưng recall Drone giảm {vn(dr['v1'] - dr['hn'], 3)}, vượt giới hạn 0,02. Theo luật, mô hình vận hành vẫn là v1; đây là kết quả âm và được báo đủ. Kết luận không phụ thuộc vào việc chọn seed: cả ba seed -hn đều có recall Drone dưới {vn(v1['drone_recall'] - 0.02, 4)}. Bộ áp luật chạy lại ngoài Kaggle (scripts/experiments/w10_hn_select.py) cho đúng tệp hn_decision.json (Evidence/W10). Bước kiểm thứ tư của hn_experiment.md mục 5 (so với số do Kaggle in ra) không làm được vì job không in các số này; bước tính lại ngoài Kaggle thay cho nó.")
        c.para("Phân tích thăm dò (sau khi xem kết quả, không đổi quyết định): ba seed -hn đánh đổi giống nhau, ít Drone sai trên nền trời nhưng mất một phần Drone thật, nhiều khả năng ở các hộp Drone nhỏ, confidence thấp gần ngưỡng 0,25. Giả thuyết: frame neg_train có nhãn rỗng dạy mô hình hạ điểm của mọi vật thể nhỏ trên nền trời, kể cả Drone; Commons còn có thể chứa chim nhỏ không được gán nhãn. Hai hướng kiểm ở tuần 12, luật viết trước và chỉ chọn trên val: chọn ngưỡng Drone riêng cho -hn sao cho recall Drone ≥ recall v1 − 0,02 rồi mới đo neg_eval; hoặc thêm frame âm tính có nhãn chim thay vì nhãn rỗng.")

    def s5311(c):
        c.heading3("5.3.11 Đánh giá trên tập test (tuần 10)")
        t = TM10; P = t["point"]; Bt = t["bootstrap"]["metrics"]; op = t["detection"]["op"]; ap_ = t["detection"]["ap"]
        excl = [r for r in TMAN if r["include"] != "True"]
        c.para(f"Test được khóa từ tuần 2 (ADR-0003) và chỉ mở một lần, theo giao thức Lê Ngọc An viết và Quang duyệt trước khi chạy (docs/w10/test_eval_protocol.md, PR #168). Trước khi mở test, mô hình được ghi vào data/manifests/test_model_choice.json từ quyết định trên val (mục 5.3.10): {CH10['model']} {CH10['experiment']}, weights SHA-256 {CH10['weights_sha256'][:12]}…; job từ chối chạy nếu weights khác tệp này hoặc nếu test đã có kết quả. Danh sách test áp đúng hàm chọn video của run 03b cho 43 video khả kiến split test: giữ {t['videos']} video (Airplane {t['videos_by_class']['Airplane']}, Bird {t['videos_by_class']['Bird']}, Drone {t['videos_by_class']['Drone']}, Helicopter {t['videos_by_class']['Helicopter']}), loại {len(excl)} video ({sum(r['review_value'] == 'SAI_NHAN' for r in excl)} nhãn sai khi review, {len(excl) - sum(r['review_value'] == 'SAI_NHAN' for r in excl)} không xác định được cách lệch nhãn). Tổng {th(t['frames'])} frame.")
        c.para(f"Kaggle run 24 chạy hai lượt trên cùng video. Lượt (a): pipeline vận hành e1pipe C0 (conf 0,1, NMS cùng lớp IoU 0,5, ByteTrack-e1, R0/R1, ROI center_hex) cho P/R/F1 tại conf 0,25, ma trận nhầm, tracking và cảnh báo. Lượt (b): dự đoán conf 0,001 trên frame chia hết cho 10 ({th(t['images_stride10'])} ảnh, {th(t['gt_boxes_images'])} hộp GT) để tính AP, nội suy 101 điểm như Ultralytics 8.4.183. Khoảng tin cậy 95% là bootstrap 10.000 lần theo video, phân tầng theo lớp của video, seed 20261129. Toàn bộ số đo được tính lại ngoài Kaggle từ đầu ra đã lưu, sai khác {len(RC10['differences'])} chỉ số ở dung sai 10⁻⁶.")
        rows = []
        for k in ("Drone", "Bird", "Airplane", "Helicopter"):
            ci = Bt[f"AP50_{k}"]["ci95"]; o = op[k]["all"]
            rows.append([k, f"{vn(ap_['per_class'][k]['AP50'])} [{vn(ci[0])}; {vn(ci[1])}]", vn(ap_["per_class"][k]["AP50_95"]), vn(o["P"]), vn(o["R"]), vn(o["F1"]), f"{o['tp']}/{o['fp']}/{o['gt']}"])
        ci = Bt["mAP50"]["ci95"]; ci2 = Bt["mAP50_95"]["ci95"]
        rows.append(["Tất cả (mAP)", f"{vn(P['mAP50'])} [{vn(ci[0])}; {vn(ci[1])}]", f"{vn(P['mAP50_95'])} [{vn(ci2[0])}; {vn(ci2[1])}]", "–", "–", "–", "–"])
        c.table(f"Detection trên test ({t['videos']} video; results/W10/kaggle_run_24/w10_test/metrics/test_metrics.json). AP từ lượt (b); P/R/F1 tại conf 0,25 từ lượt (a).",
                ["Lớp", "AP@0.5 [CI 95%]", "AP@0.5:0.95", "P", "R", "F1", "TP/FP/GT"], rows, [2.6, 3.4, 2.4, 1.5, 1.5, 1.5, 2.4], size=8.5, key="t_test_det")
        A5 = t["adr0005"]
        def ok(b):
            return "Đạt" if b else "Không đạt"
        c.table("Đối chiếu ngưỡng đề xuất (ADR-0005, Bảng " + R("t_targets") + ") trên test.", ["Tiêu chí", "Giá trị [CI 95%]", "Kết quả"],
                [["AP@0.5 lớp Drone ≥ 0,80", f"{vn(P['AP50_Drone'])} [{vn(Bt['AP50_Drone']['ci95'][0])}; {vn(Bt['AP50_Drone']['ci95'][1])}]", ok(A5["drone_ap50_ge_0.80"])],
                 ["Precision Drone ≥ 0,85 (conf 0,25)", f"{vn(P['Drone_P'])} [{vn(Bt['Drone_P']['ci95'][0])}; {vn(Bt['Drone_P']['ci95'][1])}]", ok(A5["drone_precision_ge_0.85"])],
                 ["Recall Drone ≥ 0,85 (conf 0,25)", f"{vn(P['Drone_R'])} [{vn(Bt['Drone_R']['ci95'][0])}; {vn(Bt['Drone_R']['ci95'][1])}]", ok(A5["drone_recall_ge_0.85"])],
                 ["Event recall R1 giảm ≤ 5 điểm % so với R0", f"R0 {t['alerts']['R0']['detected']}/{t['alerts']['events']}, R1 {t['alerts']['R1']['detected']}/{t['alerts']['events']}", ok(A5["R1_event_recall_drop_le_0.05"])],
                 ["Cảnh báo sai R1 giảm ≥ 30% so với R0 (video test không Drone)", f"R0 {t['alerts']['R0']['false_alerts_nondrone']}, R1 {t['alerts']['R1']['false_alerts_nondrone']} trên {vn(t['alerts']['hours_nondrone'] * 60, 2)} phút", ok(A5["fa_reduction_R1_vs_R0_ge_0.30"]) + " (mẫu quá nhỏ; xem mục 5.4.9)"]],
                [6.4, 5.8, 4.0], size=8.5, key="t_test_adr")
        c.image(a.fig_w10 / "fig_w10_test.png", 15.5, "AP@0.5 theo lớp và P/R/F1 lớp Drone tại conf 0,25 trên test, thanh lỗi là CI 95% bootstrap theo video.", "f_test")
        tv = EA["tracking_val_w9_c0"]; tt = t["tracking"]
        c.table("Tracking (ByteTrack-e1, GT dẫn xuất một track mỗi video, ADR-0008) trên val và test, cùng weights và cấu hình C0.",
                ["Tập", "Frame GT", "Frame khớp", "Track recall gộp", "ID switch", "ID sw / 1000 frame GT", "Fragment"],
                [["Val (W9, run 18 C0)", th(tv["gt_frames"]), th(tv["matched_frames"]), vn(tv["track_recall_pooled"]), tv["id_switches"], vn(tv["idsw_per_1000_gt_frames"], 2), tv["fragments"]],
                 ["Test (W10, run 24)", th(tt["all"]["gt_frames"]), th(tt["all"]["matched_frames"]), f"{vn(tt['all']['track_recall_pooled'])} [{vn(Bt['track_recall_pooled']['ci95'][0])}; {vn(Bt['track_recall_pooled']['ci95'][1])}]",
                  tt["all"]["id_switches"], f"{vn(tt['all']['idsw_per_1000_gt_frames'], 2)} [{vn(Bt['idsw_per_1000_gt_frames']['ci95'][0], 2)}; {vn(Bt['idsw_per_1000_gt_frames']['ci95'][1], 2)}]", tt["all"]["fragments"]],
                 ["Test, lớp Drone", th(tt["Drone"]["gt_frames"]), th(tt["Drone"]["matched_frames"]), vn(tt["Drone"]["track_recall_pooled"]), tt["Drone"]["id_switches"], vn(tt["Drone"]["idsw_per_1000_gt_frames"], 2), tt["Drone"]["fragments"]]],
                [3.4, 1.6, 1.6, 3.0, 1.4, 3.0, 1.6], size=8, key="t_test_trk")
        dc = EA["detection_comparison"]["Drone"]["P"]
        c.para(f"Đọc kết quả. Recall lớp Drone ({vn(P['Drone_R'])}) và AP@0.5 lớp Drone ({vn(P['AP50_Drone'])}) đạt ngưỡng đề xuất; precision Drone {vn(P['Drone_P'])} không đạt 0,85 và thấp hơn số đã báo trên val ở tuần 9 ({vn(dc['w9_reported_excluding_40_label_error_images'], 4)}). Khoảng tin cậy của precision [{vn(Bt['Drone_P']['ci95'][0])}; {vn(Bt['Drone_P']['ci95'][1])}] chứa 0,85, nên với 11 video Drone chưa thể khẳng định precision thật dưới ngưỡng; báo cáo vẫn ghi là không đạt vì giá trị điểm dưới ngưỡng. Phân tích của Lê Ngọc An (mục 5.4.10) cho thấy khoảng một nửa số FP Drone liên quan tới máy bay. Lớp Bird có AP thấp nhất và khoảng tin cậy rộng nhất vì test chỉ có {t['videos_by_class']['Bird']} video Bird.")
        c.para(f"Tracking trên test có track recall cao hơn val nhưng ID switch mỗi 1.000 frame cao hơn ({vn(tt['all']['idsw_per_1000_gt_frames'], 2)} so với {vn(tv['idsw_per_1000_gt_frames'], 2)}); toàn bộ ID switch nằm ở video Airplane, Bird và Helicopter, lớp Drone không có ID switch. Hai tập khác video nên đây là mô tả, không phải so sánh có kiểm soát. Về cảnh báo, R0 và R1 cùng phát hiện {t['alerts']['R1']['detected']}/{t['alerts']['events']} sự kiện Drone; trên {vn(t['alerts']['hours_nondrone'] * 60, 2)} phút video không Drone, mỗi luật có {t['alerts']['R1']['false_alerts_nondrone']} cảnh báo sai, đều do máy bay bị gọi là Drone. Mẫu này quá nhỏ để đánh giá tiêu chí giảm cảnh báo sai; tiêu chí được đánh giá trên 137 phút âm tính ở mục 5.4.9.")
        c.para("Giới hạn: test chỉ gồm video khả kiến của Svanström (cùng ba sân bay, ban ngày); 32 video với 4 video Bird làm khoảng tin cậy rộng; video bị loại vì nhãn lệch không được đánh giá. Test đã dùng một lần và không được dùng để chọn lại mô hình, ngưỡng hay ROI; các thí nghiệm tuần 11–12 chỉ chọn trên val, và nếu đo lại trên test thì báo là lần đo thứ hai.")

    def s549(c):
        c.heading3("5.4.9 Cảnh báo sai theo nguồn âm tính (tuần 10)")
        x23, x23c = AB["23"], AB["23c"]
        c.para(f"Tuần 10 hoàn thành tập âm tính theo ADR-0011 mục 2, ADR-0013 và ADR-0018. Wikimedia Commons [23]: hai người sàng lọc độc lập trên hai tệp riêng, chỉ giữ clip cả hai cùng giữ ({len(CV['v1'])}/{len(CVC['v1'])} clip đợt v1, {len(CV['v2'])}/{len(CVC['v2'])} clip đợt v2), chia neg_train/neg_eval theo nhóm tác giả; Kaggle run 21 đo mô hình v1 trên {sum(r['split'] == 'neg_eval' for v in CV for r in CV[v])} clip neg_eval. Clip được tải sẵn vào dataset Kaggle riêng và kiểm SHA-1 với Commons vì máy chủ Commons chặn tải trực tiếp từ Kaggle (sai lệch 6.2 của giao thức). AirBirds [22]: chuỗi ảnh 5 fps từ camera giám sát tại một sân bay, có nhãn hộp chim; quy tắc tách chuỗi và ngưỡng chuỗi ≥ 10 ảnh viết trước khi tải ảnh (docs/w10/neg_sources_v2_protocol.md); hai người sàng lọc {len(ABK)} chuỗi ở phần 0–4; run 23 đo trên {th(x23['chains'])} chuỗi chính, {vn(x23['minutes'], 2)} phút. Ảnh AirBirds được đọc trực tiếp từ kho gốc bằng HTTP Range, chỉ giữ trong bộ nhớ (CC BY-NC-SA 4.0).")
        rows = []
        nm = {"fbd_sv_2024": "FBD-SV-2024 (run 19b3)", "svanstrom_val_nondrone": "Svanström val, không Drone (run 17)", "svanstrom_test_nondrone": "Svanström test, không Drone (run 24)",
              "wikimedia_commons_v1_v2": "Commons v1+v2 neg_eval (run 21)", "airbirds_run23": "AirBirds, 5 fps (run 23, giao thức)", "airbirds_run23c_osd_masked": "AirBirds xoá OSD (run 23c, sai lệch 6.3)"}
        _sys.path.insert(0, str(ROOT / "scripts/alert")); import evaluate_alerts as _ea  # noqa: E402
        for r in NE10["sources"]:
            h = r["minutes"] / 60
            rows.append([nm[r["source"]], vn(r["minutes"], 2), r["r0"], r["r1"], vn(r["r1"] / h, 1), vn(_ea.poisson_upper(r["r1"]) / h, 1),
                         "–" if r["frac_frames_drone"] is None else vn(100 * r["frac_frames_drone"], 1) + "%"])
        for key, lab in (("total_without_airbirds", "Tổng không AirBirds"), ("total_with_airbirds_run23", "Tổng có AirBirds (run 23)")):
            x = NE10[key]
            rows.append([lab, vn(x["minutes"], 2), x["R0"]["false_alerts"], x["R1"]["false_alerts"], vn(x["R1"]["per_hour"], 1), vn(x["R1"]["per_hour_upper95"], 1), "–"])
        c.table("Cảnh báo sai theo nguồn, mô hình v1 s20261030, cấu hình C0, ROI center_hex (results/W10/neg_eval/neg_eval_summary.json).",
                ["Nguồn", "Phút", "R0", "R1", "R1 / giờ", "Cận trên 95%", "Frame có Drone"], rows, [5.6, 1.5, 1.3, 1.3, 1.6, 2.0, 2.2], size=8, key="t_neg10",
                note="Dòng tổng dùng run 23 (đúng giao thức); run 23c báo kèm. Cận trên Poisson 95% giả định cảnh báo độc lập, chỉ là chỉ báo. Frame có Drone: tỷ lệ frame có detection Drone conf ≥ 0,25.")
        c.image(a.fig_w10 / "fig_w10_neg.png", 15.5, "Cảnh báo sai mỗi giờ của R0 và R1 theo nguồn âm tính, thanh lỗi là cận trên Poisson 95%.", "f_neg10")
        ex = x23c["exploratory"]
        c.para(f"Chữ OSD của camera AirBirds. Ở run 23, {vn(100 * x23['frac_frames_drone_det'], 1)}% số frame AirBirds có detection Drone, khác xa các nguồn khác. Job chẩn đoán run 23b (chỉ ghi toạ độ hộp, không ảnh) cho thấy phần lớn hộp Drone nằm ở dòng chữ thời gian camera in ở góc trên bên trái ảnh. Vùng này nằm ngoài ROI nên không tự sinh cảnh báo. Run 23c xoá vùng chữ (0, 0, 620, 80) trên ảnh gốc trước khi cắt, ghi là sai lệch 6.3 của giao thức: tỷ lệ frame có Drone giảm còn {vn(100 * x23c['frac_frames_drone_det'], 2)}%; R1 đổi từ {x23['R1']['false_alerts']} thành {x23c['R1']['false_alerts']}, R0 từ {x23['R0']['false_alerts']} thành {x23c['R0']['false_alerts']}. Thay đổi này đến từ đầu ra detector ở vùng khác đổi nhẹ khi ảnh đổi, nên số cảnh báo AirBirds có độ nhạy khoảng ±10%. Số chính vẫn là run 23. Thăm dò trên run 23c: {th(ex['drone_boxes_with_bird_center'])}/{th(ex['drone_boxes_conf025'])} hộp Drone ({vn(100 * ex['frac_drone_boxes_with_bird_center'], 1)}%) chứa tâm một hộp chim có nhãn, nên chim là nguồn Drone sai chính. Chỉ số đăng ký trước (hộp chim bị gọi Drone khi IoU ≥ 0,3) cho {x23c['bird_boxes_called_drone_iou03']}/{th(x23c['bird_boxes_in_crop'])} vì chim sau khi thu nhỏ thường dưới 10 px, nên chỉ số này không đo được hiện tượng.")
        tw = NE10["total_with_airbirds_run23"]
        c.para(f"Kết luận: tổng neg_eval {vn(tw['minutes'], 2)} phút, đạt mục tiêu ≥ 120 phút của Thuyết minh mục 13. Trên tập này R1 giảm {vn(100 * (1 - tw['R1']['false_alerts'] / tw['R0']['false_alerts']), 0)}% số cảnh báo sai so với R0, đạt tiêu chí ≥ 30%; nhưng {vn(tw['R1']['per_hour'], 1)} cảnh báo sai mỗi giờ (cận trên {vn(tw['R1']['per_hour_upper95'], 1)}) vẫn quá cao để vận hành. Tần suất khác nhau rõ giữa các nguồn: clip chim FBD-SV cao nhất, Commons và AirBirds thấp hơn. Các nguồn khác nhau về fps (AirBirds 5 fps, nên ByteTrack-e1 giữ track lâu hơn sáu lần theo thời gian), độ dài clip và mật độ chim, nên không so trực tiếp giữa nguồn; dòng tổng phụ thuộc nhiều vào AirBirds (khoảng hai phần ba thời lượng).")
        c.para("Giới hạn: không nguồn nào là video giám sát liên tục ở chính sân bay của dữ liệu huấn luyện; AirBirds là các đoạn có chim do nhóm tác giả chọn, tức tình huống bất lợi chứ không phải ngày vận hành bình thường. Svanström val và test chỉ có khoảng 3,7 phút không Drone mỗi tập.")

    def s5410(c):
        c.heading3("5.4.10 Phân tích lỗi trên test (Lê Ngọc An, tuần 10)")
        ce = EA["confusion_errors_test"]; t = TM10; cw = t["detection"]["confusion_w7"]
        c.para("Lê Ngọc An phân tích lỗi sau khi test đã mở (Issue #161, PR #180, docs/w10/test_error_analysis.md; scripts/experiments/w10_test_error_analysis.py tái lập mọi số). Đây là phân tích thăm dò: không đổi mô hình, ngưỡng, ROI, tracker hay luật cảnh báo theo kết quả này; các đề xuất là giả thuyết cho tuần 11–12, chỉ được chọn trên val.")
        nd = t["detection"]["op"]["Drone"]["all"]
        c.table(f"Nguồn gốc {nd['fp']} FP lớp Drone trên test tại conf 0,25 (ghép hình học IoU ≥ 0,5 như ma trận nhầm tuần 7).", ["Nhóm", "Số FP", "Giải thích"],
                [["Airplane → Drone", cw["Airplane->Drone"], "Hộp ghép với GT Airplane nhưng bị gọi là Drone"],
                 ["Hộp Drone trùng lên Airplane đã ghép", UDR["duplicate_over_matched_airplane"], "IoU 0,76–0,89 với một GT Airplane đã được dự đoán Airplane ghép trước; NMS V2 chỉ lọc hộp cùng lớp"],
                 ["Lệch vị trí gần ngưỡng", UDR["drone_localization_iou_0.39_to_0.48"], "GT Drone gần nhất có IoU 0,39–0,48, dưới ngưỡng ghép 0,5"],
                 ["Lệch vị trí xa", UDR["drone_localization_iou_below_0.3"], "GT Drone gần nhất có IoU < 0,3"],
                 ["Frame không có hộp GT", UDR["no_gt_box_in_frame"], "Có thể là nền, vật thể chưa gán nhãn hoặc lỗi; cần xem ảnh để kết luận"]],
                [4.6, 1.6, 10.0], size=8.5, key="t_ea_fp")
        dc = EA["detection_comparison"]
        c.table("P/R/F1 tại conf 0,25 trên val (run 18 C0, chưa bỏ 40 ảnh lỗi nhãn) và test, cùng weights và pipeline.", ["Lớp", "P val → test", "R val → test", "F1 val → test"],
                [[k, f"{vn(dc[k]['P']['val'])} → {vn(dc[k]['P']['test'])}", f"{vn(dc[k]['R']['val'])} → {vn(dc[k]['R']['test'])}", f"{vn(dc[k]['F1']['val'])} → {vn(dc[k]['F1']['test'])}"]
                 for k in ("Drone", "Bird", "Airplane", "Helicopter")], [3.2, 4.3, 4.3, 4.4], size=8.5, key="t_ea_cmp")
        c.para(f"Nhận định chính: {cw['Airplane->Drone'] + UDR['duplicate_over_matched_airplane']}/{nd['fp']} FP Drone liên quan tới máy bay, và cả {t['alerts']['R0']['false_alerts_nondrone'] + t['alerts']['R1']['false_alerts_nondrone']} cảnh báo sai trên video test không Drone đều bắt đầu ở một hộp Drone khớp GT Airplane (IoU 0,75–0,89). {UDR['drone_localization_iou_0.39_to_0.48']} FP khác là lỗi định vị gần ngưỡng, tức vẫn tìm đúng Drone; chỉ {UDR['no_gt_box_in_frame']} FP ở frame không có hộp GT. Ở lớp Bird, phần lớn FP là hộp nhỏ, confidence 0,25–0,50, tập trung ở vài video. Precision Drone giảm 3,5 điểm phần trăm so với val tính cùng cách, trong khi các lớp khác tăng; với 11 video Drone, chênh lệch này chưa đủ để kết luận về khả năng tổng quát.")
        c.bullets([
            "Tuần 12 (a): thử NMS không xét lớp (V1 của tuần 7) cho cặp Drone–Airplane trên val, luật viết trước; theo dõi nhầm Airplane → Drone, P/R/F1 từng lớp và R0/R1.",
            "Tuần 12 (b): ngưỡng Drone riêng cho -hn chọn trên val (mục 5.3.10), chỉ là thí nghiệm, không đổi quyết định giữ v1.",
            "Kiểm FP lớp Bird trên val bằng giao thức phân loại khóa trước (vật đã nhãn, chưa nhãn, nền, nhầm lớp); không dùng frame test để bổ sung dữ liệu train.",
            "Giảm phân mảnh track: so một cấu hình tracker định nghĩa trước với ByteTrack-e1 trên val; tiêu chí giảm ID switch ≥ 20% mà track recall không giảm quá 0,02."])



    # ======================================================================== 5.2 (tuần 13): video demo, tập dượt E2E
    RULE13 = {1: "Drone có cảnh báo R1 dài nhất", 2: "không phải Drone; R0 cảnh báo sai dài nhất, R1 không cảnh báo",
              3: "Drone có track recall thấp nhất (ca khó)", 4: "không phải Drone; R1 cảnh báo sai dài nhất (ca lỗi)"}

    def s52_w13(c):
        n_r1 = ST30["alerts"]["r1_events"]
        c.para(f"Tuần 13 dựng video demo với hệ thống cuối đã khóa ở tuần 11 (Issue #217, ADR-0019). Luật chọn video được viết trước và Lê Ngọc An duyệt trước khi chạy (docs/w13/W13_W14_PLAN.md mục A, PR #223); An yêu cầu sửa hai điểm trước khi duyệt: ghi đúng phạm vi 11 video Drone được chấm ở run 24, và buộc kiểm đủ media khi dựng bundle. Kaggle run 30 không suy luận lại và không mở test lần nữa: job đọc detection và track test của run 24, tính lại cảnh báo R0/R1 và chỉ chạy tiếp khi {n_r1} sự kiện R1 tính lại trùng events.sqlite của run 24. Sau đó job vẽ vùng ROI, nhãn gốc, track kèm ID và dải cảnh báo, rồi mã hóa H.264; số frame của mỗi video được đếm lại bằng ffprobe và phải bằng số frame của video gốc.")
        rows = []
        for d_ in DEMO13:
            v = d_["video_id"]
            n1 = sum(1 for x in AL13 if x["video_id"] == v and x["rule"] == "R1")
            rows.append([str(d_["rule_no"]), v, RULE13[d_["rule_no"]], th(d_["frames"]), str(n1)])
        c.table("Bốn video demo chọn theo luật đặt trước (Kaggle run 30; results/W13/kaggle_run_30/w13_demo/demo_index.json, demo_alerts.csv). Video ở Google Drive, thư mục demo/W13, không đưa vào Git.",
                ["Luật", "Video", "Tiêu chí chọn", "Frame", "Sự kiện R1"], rows, [1.2, 3.2, 8.0, 1.6, 2.0], size=8.5, key="t_demo13")
        c.image(ROOT / "results/W13/fig_w13_demo_frames.jpg", 15.5, "Khung hình từ video demo (Svanström, CC0). Trái: V_DRONE_093 frame 150, cảnh báo R1 đúng với track 1 lớp Drone. Phải: V_AIRPLANE_035 frame 195, cảnh báo R1 sai: detector gán lớp Drone cho chính chiếc máy bay (track 9).", "f_demo13")
        c.para("Ca lỗi ở luật 4 được đưa vào demo có chủ đích: trong V_AIRPLANE_035, track 8 mang lớp Drone ở 46/47 frame và track 9 ở 33/35 frame, nên luật R1 (đa số lớp Drone sau xác nhận) vẫn cảnh báo. Lỗi này là nhầm lớp của detector, không phải lỗi của luật cảnh báo; luật R1 không có cơ chế nào để sửa nhầm lớp kéo dài như vậy.")
        man = E2EM13["cases"]; fx = set(E2EF13["summary"]["pass"])
        c.para(f"Bundle dashboard được dựng bằng scripts/demo/w13_replay_bundle.py từ bằng chứng run 24 và media H.264 của run 30. Script chỉ nhận bằng chứng test đã mở và đã chấm, không sửa hai tệp đã khóa (build_bundle.py, evaluate_alerts.py), kiểm SHA-256 từng media trước khi dựng và kiểm số sự kiện của bundle bằng run 24 sau khi dựng. Tập dượt đầu-cuối gồm hai lần chạy độc lập theo kịch bản tuần 8 (docs/w8/e2e_test_cases.md): bộ fixture tự động chạy lại trên mã tuần 13 cho {len(fx)}/{len(fx) + len(E2EF13['summary']['fail'])} ca PASS (results/W13/e2e/e2e_fixture_results.json); Lê Ngọc An chạy tay trên dashboard, ghi bằng chứng từng ca vào Issue #218 (results/W13/e2e/e2e_w13_manual.json).")
        rows = []
        for k_ in sorted(man, key=lambda x: (int(x[4:6]), x)):
            m = man[k_]
            rows.append([k_, "PASS" if k_ in fx else "—", {"PASS": "PASS", "CHUA_KIEM_DUOC_W8": "Chưa kiểm được"}[m["result"]], m["bundle"].replace(" (ban sao cua An)", " (bản sao)")])
        c.table("Kết quả tập dượt đầu-cuối tuần 13. “—”: bộ tự động không có ca này. E2E-13b là biến thể của E2E-13 trên run 24 (ca gốc cần bundle run 17).",
                ["Ca", "Fixture tự động", "An chạy tay", "Bundle"], rows, [2.0, 3.0, 3.6, 5.6], size=8.5, key="t_e2e13")
        c.para("Video thao tác dashboard có hai bản: Lê Ngọc An quay bản thao tác tay, Quang dựng bản tự động bằng Playwright theo kịch bản cố định (scripts/demo/record_dashboard_w13.js), có chú thích từng bước. An đối chiếu hai bản theo năm tiêu chí chốt trước khi chấm (đủ bốn thao tác, khớp số liệu, dễ đọc, dài 2–3 phút, không vượt bằng chứng; docs/w13/demo_video_comparison.md, PR #229). Hai bản cùng đạt bốn tiêu chí và cùng đạt hai tiêu chí bắt buộc: bản tự động ngắn hơn 2 phút, bản thao tác tay không có chú thích số liệu. Theo luật hòa đã ghi trước khi chấm, bản thao tác tay là video demo chính, bản tự động là bằng chứng dựng lại được. Cả hai ở Google Drive, thư mục demo/W13. Dashboard phát lại kết quả đã tính trước nên hai video cho thấy chức năng (cảnh báo, xác nhận, báo sai, lọc theo nguồn), không đo hiệu năng thời gian thực.")

    # ======================================================================== Phụ lục A–E (tuần 14)
    def plA(c):
        c.para("Mã nguồn: https://github.com/itsmarcusduong/uav-airspace-monitoring, tag w14 (release v1.0). Dữ liệu thô, weights và video không có trong kho; vị trí và SHA-256 ghi trong data/manifests/ và các tệp inputs.json của từng lần chạy.")
        c.table("Các lệnh chạy lại chính (chi tiết trong README.md của kho mã nguồn).", ["Bước", "Lệnh / cách làm"],
                [["Cài môi trường kiểm thử", "python -m pip install -r requirements-dev.txt (Python 3.11+); test dashboard cần Playwright và Chromium"],
                 ["Kiểm thử", "python -m pytest -q (dữ liệu tổng hợp và kết quả đã lưu, không cần GPU)"],
                 ["Kiểm hệ thống đã khóa", "python scripts/experiments/w11_freeze.py --check (so SHA-256 weights, cấu hình và mã vận hành với data/manifests/freeze_w11.json)"],
                 ["Minh chứng theo tuần", "python scripts/reporting/build_evidence.py --weeks W13 (tính lại số liệu từ tệp kết quả, ghi Evidence/W13)"],
                 ["Kiểm cấu trúc GitHub", "python scripts/github/check_structure.py --weeks 14"],
                 ["Job trên dữ liệu thật", "Kaggle, theo notebook trong scripts/kaggle/notebooks/; dataset tools dựng bằng scripts/kaggle/make_tools_bundle.py; có thể đẩy job bằng GitHub Actions (workflow kaggle_run, bấm tay, ADR-0016); kết quả vào kho qua PR"],
                 ["Dashboard phát lại", "dựng bundle (scripts/pipeline/build_bundle.py cho bằng chứng val; scripts/demo/w13_replay_bundle.py cho bằng chứng test đã chấm), rồi python scripts/pipeline/api.py --bundle <bundle> và mở http://127.0.0.1:8000/"]],
                [3.6, 12.6], size=8, key="t_plA")

    def plB(c):
        c.table("API của pipeline phát lại (scripts/pipeline/api.py, FastAPI; chỉ nghe ở 127.0.0.1, ADR-0015).", ["Phương thức", "Đường dẫn", "Chức năng"],
                [["GET", "/health", "trạng thái dịch vụ và bundle"], ["GET", "/runs", "danh sách run (commit, phiên bản mô hình, cấu hình)"],
                 ["GET", "/sources?run_id=", "nguồn video của run, kèm media và SHA-256"], ["GET", "/config_audit", "nhật ký thay đổi cấu hình giữa các run"],
                 ["GET", "/events?run_id=&source_id=", "sự kiện cảnh báo kèm trạng thái review mới nhất"], ["GET", "/events/{event_id}", "một sự kiện và toàn bộ review"],
                 ["POST", "/events/{event_id}/review", "thêm review (confirmed hoặc false_alarm), chỉ thêm, không sửa"],
                 ["GET", "/media/{run_id}/{source_id}", "video nguồn H.264 của bundle"], ["WebSocket", "/ws/stream", "phát FrameResult theo thời gian nguồn; báo hết video, quá hạn"]],
                [2.2, 5.0, 9.0], size=8, key="t_plB_api")
        c.table("Lược đồ kho sự kiện SQLite (scripts/pipeline/e1store.py). Bảng events, event_reviews, config_audit có trigger chặn UPDATE và DELETE (chỉ thêm).", ["Bảng / view", "Nội dung"],
                [["runs", "run_id, commit, SHA-256 weights (model_version), cấu hình và SHA-256 cấu hình, thiết bị, nguồn bằng chứng"],
                 ["sources", "(run_id, source_id), lớp video, đường dẫn và SHA-256 media, fps, kích thước, số frame"],
                 ["events", "event_id, luật (R1), ROI, loại cảnh báo, frame và thời gian bắt đầu/kết thúc, track tham gia"],
                 ["event_reviews", "review_id tăng dần, event_id, người review, hành động confirmed/false_alarm, thời điểm, ghi chú"],
                 ["config_audit", "ai đổi, lúc nào, thành phần (roi, alert, tracker, detector, weights), SHA-256 cũ/mới, lý do"],
                 ["event_status (view)", "trạng thái suy ra từ review mới nhất (mặc định new) và số review"]],
                [3.4, 12.8], size=8, key="t_plB_db")
        det = FRZ["detector"]
        rows = [["Mô hình", f"{FRZ['model']['model']}, {FRZ['model']['experiment']}, seed {FRZ['model']['seed']}; weights SHA-256 {FRZ['model']['weights_sha256'][:16]}…; Ultralytics {FRZ['ultralytics']}"],
                ["Detector (cấu hình {})".format(det["config"]), f"{det['runtime']}, imgsz {det['imgsz']}, batch {det['batch']}, confidence vào tracker {vn(det['conf'], 2)}, NMS {det['nms']} IoU {vn(det['nms_iou'], 1)}, ngưỡng vận hành {vn(det['conf_op'], 2)}"]]
        for f_, h in FRZ["files"].items():
            if f_.startswith("configs/"):
                rows.append([f_, f"SHA-256 {h[:16]}…"])
        c.table(f"Cấu hình đã khóa (data/manifests/freeze_w11.json; tệp khóa {len(FRZ['files'])} tệp cấu hình và mã vận hành).", ["Thành phần", "Giá trị"], rows, [4.6, 11.6], size=8, key="t_plB_cfg")

    USE = {"DS-SVANSTROM": "train, val, test (dữ liệu chính)", "DS-FBD-SV-2024": "chỉ đánh giá âm tính, không phân phối lại, Drive riêng tư (ADR-0014)",
           "DS-WIKIMEDIA-COMMONS": "video âm tính chỉ đánh giá; giấy phép ghi từng tệp", "DS-AIRBIRDS": "chỉ neg_eval, không lưu ảnh (ADR-0018)",
           "DS-UAVDB": "chỉ đánh giá OOD nội bộ (W11–W12), không huấn luyện, không lưu ảnh", "DS-ANTI-UAV": "Anti-UAV300 chỉ đánh giá OOD nội bộ (W11), không lưu ảnh",
           "TOOL-ULTRALYTICS": "thư viện huấn luyện và suy luận", "DS-PIXABAY-VIDEO": "không dùng (chờ cho phép)", "DS-VISDRONE": "chỉ tham khảo", "DS-UAVDT": "chỉ tham khảo"}

    LIC_SHORT = {"DS-FBD-SV-2024": "không thống nhất giữa các trang nguồn (ghi chi tiết trong license matrix)", "DS-WIKIMEDIA-COMMONS": "giấy phép tự do ghi riêng từng tệp (CC0, PD, CC BY, CC BY-SA)",
                 "DS-UAVDB": "CC BY-NC-SA 4.0 (dữ liệu nguồn)", "DS-ANTI-UAV": "MIT cho mã nguồn; dữ liệu không ghi giấy phép"}

    def plC(c):
        c.para(f"Model card: detector {FRZ['model']['model']} ({FRZ['model']['experiment']}) chọn trên val theo luật nhiều seed (mục 5.3.3, ADR-0007), đánh giá test một lần ở tuần 10 (mục 5.3.11). Dataset card của tập huấn luyện: dataset_card.json (fingerprint d0ac7e23…), split theo video 454/98/98 (ADR-0003). Bảng {R('t_plC')} liệt kê các nguồn dữ liệu và công cụ có trong license matrix cùng cách đồ án dùng chúng.")
        rows = []
        for k_, use in USE.items():
            r_ = LIC[k_]
            lic_ = LIC_SHORT.get(k_, r_["license"].split("(")[0].strip())
            rows.append([r_["dataset_name"].split("(")[0].strip()[:48], lic_, r_["status"], use])
        c.table("Giấy phép và cách dùng từng nguồn (data/manifests/license_matrix.csv; trạng thái theo ngày kiểm ghi trong tệp).", ["Nguồn", "Giấy phép", "Trạng thái", "Cách dùng trong đồ án"],
                rows, [3.8, 4.4, 2.0, 6.0], size=7.5, key="t_plC")

    def plD(c):
        c.para(f"Mỗi tuần có milestone TuanN; mỗi sinh viên có Issue riêng, một Issue một kết quả; PR được thành viên còn lại review (ADR-0010). Bảng phân chia công việc chi tiết ở Bảng {R('t_alloc')}. Bảng {R('t_plD')} tóm tắt minh chứng theo tuần.")
        rows = []
        for w_ in range(1, 15):
            ms, title, _ = BEV.INFO.get(f"W{w_:02d}", (f"Tuan{w_}", "", ""))
            ev = f"{EVW[w_][0]}/{EVW[w_][1]} PASS" if w_ in EVW else "Evidence/W14 (tuần này)"
            tag = f"w{w_:02d}" if f"w{w_:02d}" in TAGS else ("w14 (release v1.0)" if w_ == 14 else "—")
            rows.append([f"W{w_}", ms, title or "Release cuối", ev, tag])
        c.table("Minh chứng theo tuần: kiểm tra trong Evidence/WXX/test-results.json và tag (tag bắt buộc ở W4, W8, W11, W14 theo Đề cương mục 10).",
                ["Tuần", "Milestone", "Mốc theo thang chấm", "Kiểm tra Evidence", "Tag"], rows, [1.2, 2.0, 7.4, 3.2, 2.4], size=8, key="t_plD")

    def plE(c):
        man = E2EM13["cases"]
        rows = [[k_, E2E_SPEC.get(k_, "biến thể của E2E-13 trên run 24")[:90], {"PASS": "PASS", "CHUA_KIEM_DUOC_W8": "Chưa kiểm được"}[man[k_]["result"]]]
                for k_ in sorted(man, key=lambda x: (int(x[4:6]), x))]
        c.table("Kịch bản kiểm thử đầu-cuối (docs/w8/e2e_test_cases.md, Lê Ngọc An viết trước khi chạy) và kết quả lần chạy tay tuần 13 (results/W13/e2e/e2e_w13_manual.json).",
                ["Ca", "Tình huống", "Kết quả W13"], rows, [1.8, 11.2, 3.2], size=8, key="t_plE")
        c.para("Giao thức đánh giá và benchmark được viết và commit trước khi chạy:")
        c.bullets(["Đánh giá test (docs/w10/test_eval_protocol.md): mở test một lần, chỉ số và bootstrap theo video viết trước; danh sách test data/manifests/test_manifest_v1.csv.",
                   "Benchmark tốc độ (docs/w9/W9_PLAN.md mục C; docs/w11/W11_PLAN.md): NFR1 ≥ 15 FPS và p95 ≤ 500 ms; mỗi cấu hình GPU chạy ba lần, báo trung vị; chạy ổn định 60 phút; cổng tái tạo track và sự kiện trước khi đo.",
                   "Độ bền và OOD (docs/w11/W11_PLAN.md), ablation (docs/w12/W12_PLAN.md), video demo (docs/w13/W13_W14_PLAN.md): luật chọn và ngưỡng hòa đặt trước, chỉ chọn trên val."])

    # ======================================================================== Chương VI (tuần 13)
    def ch6(key):
        def f(c):
            if not CH6:
                c.para("Bản tạm: Chương VI chờ bản nháp của Lê Ngọc An (Issue #219).", italic=True); return
            if key == "6.1":
                c.para("Chương VI dùng bản nháp của Lê Ngọc An (Issue #219, PR #228, docs/w13/chuong6_nhap_An.md); Quang đối chiếu từng số với tệp kết quả được dẫn kèm.", italic=True)
            for x in CH6[key]:
                c.md(x)
        return f

    # ======================================================================== 5.3.13, 5.4.12 (tuần 12)
    NAME12 = {"P0": "P0: NMS cùng lớp IoU 0,7", "P1": "P1: NMS không xét lớp IoU 0,5", "T1": "T1: BoT-SORT-e1", "A0": "A0: luật R0 (cùng track B0)"}

    def d12(c, k, n=3):
        x = AB12["variants"][c]["delta"][k]
        if x["delta"] is None:
            return "–"
        s = f"{'+' if x['delta'] > 0 else ''}{vn(x['delta'], n)} [{vn(x['ci95'][0], n)}; {vn(x['ci95'][1], n)}]"
        return s + (" (hòa)" if x["tie"] else " *" if x["significant"] else "")

    def s5313(c):
        c.heading3("5.3.13 Ablation một yếu tố và ablation suy luận trên UAVDB (tuần 12)")
        b = AB12["B0"]["point"]; g = AB12["gate_B0_vs_run17"]
        c.para(f"Luật tuần 12 được viết trước và Lê Ngọc An duyệt trước mọi job (docs/w12/W12_PLAN.md, PR #210). Tuần 12 không đổi hệ thống đã khóa ở tuần 11 và không dùng tập test Svanström. Ablation đo đóng góp của từng thành phần bằng cách đổi đúng một yếu tố so với hệ thống cuối B0 (C0, ByteTrack-e1, center_hex, R1), trên cùng {AB12['videos']} video val, cùng mã đánh giá với run 24. Δ là biến thể trừ B0; CI 95% bootstrap ghép cặp theo video ({th(AB12['bootstrap']['n'])} lần, seed {AB12['bootstrap']['seed']}, phân tầng theo lớp video); “có ý nghĩa” khi CI không chứa 0; với mAP@0.5:0.95 chênh dưới 0,01 coi là hòa (một seed). Trước khi so, B0 qua cổng tái tạo so với run 17: {th(g['matched'])}/{th(g['track_rows_run17'])} dòng track và {g['events_e1pipe']}/{g['events_run17']} sự kiện R1 trùng khớp.")
        rows = [["B0 (hệ thống cuối)", vn(b["AP50_Drone"]), vn(b["Drone_P"]), vn(b["mAP50_95"]), vn(b["idsw_per_1000_gt_frames"], 2), vn(b["R1_fa_per_hour_nondrone"], 1)]]
        for cc in ("P0", "P1", "T1"):
            rows.append([NAME12[cc], d12(cc, "AP50_Drone"), d12(cc, "Drone_P"), d12(cc, "mAP50_95"), d12(cc, "idsw_per_1000_gt_frames", 2), d12(cc, "R1_fa_per_hour_nondrone", 1)])
        a0 = AB12["variants"]["A0"]["delta"]["fa_per_hour_nondrone"]
        rows.append([NAME12["A0"], "–", "–", "–", "–", f"+{vn(a0['delta'], 1)} [{vn(a0['ci95'][0], 1)}; {vn(a0['ci95'][1], 1)}] *"])
        c.table(f"Ablation một yếu tố trên val (Kaggle run 28; results/W12/ablation/ablation_summary.json). Dòng B0 là giá trị; các dòng sau là Δ [CI 95%]; * là khác có ý nghĩa; (hòa) là CI không chứa 0 nhưng |Δ| < 0,01 ở mAP@0.5:0.95.",
                ["Cấu hình", "AP@0.5 Drone", "Precision Drone @0,25", "mAP@0.5:0.95", "ID switch / 1000 frame GT", "Cảnh báo sai / giờ (video không Drone)"], rows,
                [3.6, 2.6, 2.6, 2.4, 2.6, 2.8], size=7.5, key="t_abl12",
                note=f"Ở A0, cảnh báo sai tính theo R0 so với R1 trên cùng track của B0; event recall của R0 và R1 đều bằng {vn(AB12['variants']['A0']['point']['event_recall']['R1'], 1)}. Mọi biến thể có recall Drone bằng B0 ({vn(b['Drone_R'])}).")
        c.image(a.fig_w12 / "fig_w12_ablation.png", 15.0, "Δ so với B0 kèm CI 95% ghép cặp theo video trên val (cam: kém hơn có ý nghĩa; xám: không khác có ý nghĩa).", "f_abl12")
        p0 = AB12["variants"]["P0"]["delta"]
        c.para(f"Đọc kết quả. Đổi NMS về IoU 0,7 (P0) làm ID switch tăng {vn(p0['idsw_per_1000_gt_frames']['delta'], 1)} trên 1000 frame GT, precision Drone giảm {vn(-p0['Drone_P']['delta'])} và AP@0.5 Drone giảm {vn(-p0['AP50_Drone']['delta'])}, đều có ý nghĩa; mAP@0.5:0.95 tăng {vn(p0['mAP50_95']['delta'])} nhưng dưới ngưỡng 0,01 nên là hòa. Điều này lặp lại trên hệ thống cuối kết luận của tuần 7–8 rằng hộp trùng là nguồn chính của ID switch. NMS không xét lớp (P1) và BoT-SORT-e1 (T1) không khác B0 có ý nghĩa ở chỉ số nào. Luật R0 giữ nguyên event recall nhưng sinh thêm cảnh báo sai trên video không có Drone, nên R1 đóng góp phần giảm cảnh báo sai. Không biến thể nào tốt hơn B0 có ý nghĩa, nên các lựa chọn của hệ thống cuối được giữ.")
        c.para("Các yếu tố đã đo ở tuần trước không chạy lại vì khác cách đánh giá hoặc khác mô hình: ba seed của mô hình v1 và -hn (tuần 10, mục 5.3.10), runtime C0/C1/C2/CPU (tuần 9, mục 5.3.9) và kích thước ảnh huấn luyện (tuần 4, với baseline A). Các số đó giữ ở mục tương ứng, không đặt chung cột với B0.")
        cd = SEL12["candidates"]; nf = SEL12["rule"]["nfr1"]
        c.para(f"Ablation suy luận trên UAVDB (W12_PLAN mục B, theo đề xuất của Lê Ngọc An) hỏi lỗi trên UAVDB ở tuần 11 có giảm được khi đưa nhiều điểm ảnh hơn vào detector không, giữ nguyên weights và mọi ngưỡng, không huấn luyện trên UAVDB. Ba cấu hình chạy trên split val của UAVDB ({th(IN29['images'])} ảnh, {len(SEL12['val_groups'])} nhóm camera): U0 imgsz 640 (như tuần 11), U1 imgsz 1280, U2 chia ảnh thành ô 640×640 chồng 64 px rồi gộp bằng NMS cùng lớp. Luật chọn: trong các cấu hình đạt NFR1 (≥ {vn(nf['throughput_img_s_min'], 0)} ảnh/s và p95 ≤ {vn(nf['p95_ms_max'], 0)} ms trên T4), chọn AP@0.5 Drone cao nhất; chênh với U0 dưới 0,01 thì giữ U0; chỉ cấu hình được chọn khác U0 mới chạy test UAVDB một lần.")
        c.table("Ablation suy luận trên UAVDB val (Kaggle run 29a; results/W12/uavdb/uavdb_selection.json). Recall không xét lớp là chỉ số chẩn đoán, không dùng để chọn.",
                ["Cấu hình", "AP@0.5 Drone", "Recall Drone @0,25", "Recall không xét lớp", "Ảnh/s", "p95 (ms)", "NFR1"],
                [[{"U0": "U0 imgsz 640", "U1": "U1 imgsz 1280", "U2": "U2 chia ô 640"}[u], vn(cd[u]["AP50_Drone"], 4), vn(cd[u]["Drone_R_at_0.25"], 3),
                  vn(cd[u]["any_class_R_at_0.25_diagnostic"], 3), vn(cd[u]["throughput_img_s"], 1), vn(cd[u]["p95_ms"], 1), "đạt" if cd[u]["nfr1_pass"] else "không đạt"] for u in ("U0", "U1", "U2")],
                [3.2, 2.2, 2.4, 2.4, 1.8, 1.8, 1.8], size=8, key="t_uavdb12")
        c.image(a.fig_w12 / "fig_w12_uavdb.png", 15.5, "UAVDB val theo cấu hình U0/U1/U2 (trái) và thông lượng trên T4 so với NFR1 (phải).", "f_uavdb12")
        c.para(f"Áp luật: U2 bị loại vì chỉ đạt {vn(cd['U2']['throughput_img_s'], 2)} ảnh/s; U1 đạt NFR1 nhưng chỉ hơn U0 {vn(cd['U1']['AP50_Drone'] - cd['U0']['AP50_Drone'], 4)} AP@0.5 Drone, dưới ngưỡng 0,01, nên là hòa và giữ U0. Vì vậy không chạy test UAVDB với cấu hình mới; số trên test UAVDB vẫn là số của tuần 11. Val ({', '.join(SEL12['val_groups'])}) và test ({', '.join(SEL12['test_groups'])}) không chung nhóm camera.")

    def s5412(c):
        c.heading3("5.4.12 Phân tích ablation các thành phần của hệ thống (tuần 12)")
        if S5412:
            c.para("Mục này dùng bản nháp của Lê Ngọc An (Issue #208, PR #215, docs/w12/analysis_5.4.12_draft.md); Quang đối chiếu từng số với tệp kết quả. Bảng và hình ở mục 5.3.13 sinh từ tệp kết quả.", italic=True)
            for x in S5412:
                c.md(x)
            return
        cd = SEL12["candidates"]
        c.para("Bản tạm của Dương Minh Quang, dựng khi bản nháp của Lê Ngọc An (Issue #208) chưa lên kho mã nguồn; sẽ thay bằng bản nháp của An ở phiên bản sau.", italic=True)
        c.para("Kết quả ablation trên val ủng hộ các lựa chọn đã làm trước khi mở test. Hậu xử lý NMS cùng lớp IoU 0,5 là thành phần có đóng góp rõ nhất: bỏ nó làm ID switch tăng mạnh và precision Drone giảm, trong khi recall không đổi. Luật cảnh báo R1 đóng góp phần giảm cảnh báo sai mà không làm mất sự kiện. Hai thay đổi còn lại (NMS không xét lớp, BoT-SORT) không khác có ý nghĩa trên 38 video val; với cỡ mẫu này, “không khác có ý nghĩa” không có nghĩa là bằng nhau, mà là chưa đủ bằng chứng để đổi.")
        c.para(f"Trên UAVDB, phân tích sau khi xem số (thăm dò, không phải kết luận nhân quả) cho thấy lỗi tổng quát hóa có hai phần. Khi chia ô, recall không xét lớp tăng từ {vn(cd['U0']['any_class_R_at_0.25_diagnostic'], 3)} lên {vn(cd['U2']['any_class_R_at_0.25_diagnostic'], 3)}, nghĩa là phần lớn UAV được tìm thấy khi detector có đủ điểm ảnh; nhưng recall Drone chỉ đạt {vn(cd['U2']['Drone_R_at_0.25'], 3)}, nên phần nhầm lớp vẫn còn, giống Anti-UAV300 ở tuần 11. Phần thứ nhất có thể xử lý bằng suy luận theo ô có gộp batch để đạt NFR1; phần thứ hai cần dữ liệu huấn luyện có UAV ở góc nhìn và kích thước khác, đã kiểm giấy phép.")
        c.para("Giới hạn: một seed cho mỗi biến thể; tổng thời lượng video không Drone trên val ngắn nên CI của cảnh báo sai rộng; ngưỡng hòa tuyệt đối 0,01 thô khi AP gần 0 (U1 cao hơn U0 khoảng 90 lần theo tỷ lệ nhưng vẫn là hòa theo luật đã đặt); U2 chạy từng ô với batch 1 nên thông lượng chưa phản ánh cách hiện thực tốt nhất. Các điểm này được ghi lại, không dùng để đổi luật sau khi có kết quả.")

    # ======================================================================== 5.3.12, 5.4.11 (tuần 11)
    def s5312(c):
        c.heading3("5.3.12 Feature freeze và benchmark cố định trên tập test (tuần 11)")
        fz, b, g, sb = FZ11, BS11["timing"], BS11["gate"], BS11["stability"]
        c.para(f"Luật tuần 11 được viết và An duyệt trước mọi job (docs/w11/W11_PLAN.md mục A–D, PR #191). Feature freeze khóa đúng hệ thống đã đánh giá trên test ở tuần 10: weights {fz['model']['model']} {fz['model']['experiment']} (SHA-256 {fz['model']['weights_sha256'][:12]}…), cấu hình {fz['detector']['config']} (PyTorch fp32, conf {vn(fz['detector']['conf'], 1)}, NMS cùng lớp IoU {vn(fz['detector']['nms_iou'], 1)}, imgsz {fz['detector']['imgsz']}, batch {fz['detector']['batch']}), Ultralytics {fz['ultralytics']}, cùng SHA-256 của {len(fz['files'])} tệp cấu hình, mã chạy lúc vận hành và danh sách dữ liệu (data/manifests/freeze_w11.json). Bộ kiểm scripts/experiments/w11_freeze.py --check chạy trong pytest và ở đầu mọi job Kaggle tuần 11; nếu một tệp đã khóa thay đổi, kiểm tra báo lỗi và job dừng. Sau freeze, mọi sửa đổi chạm phần đã khóa cần ADR, cập nhật tệp khóa trong cùng PR và phải cho kết quả giống hệt trên đường mặc định.")
        c.para(f"Benchmark (Kaggle run 26) đo C0 trên {IN26['videos']} video test, Tesla T4, batch 1, ba lần đo; lần 1 lưu đầu ra để qua cổng tái tạo so với run 24. Cổng chỉ chứng minh hệ thống được đo tốc độ chính là hệ thống đã đánh giá, không tính lại độ chính xác. Chạy ổn định 60 phút phát lặp 32 video và ghi độ trễ xuống đĩa sau mỗi video, thay vì giữ trong RAM như ở tuần 9. Luật được áp ngoài Kaggle bằng scripts/experiments/w11_bench_select.py.")
        sp = b["stage_p50_median_ms"]; w9 = BS11["w9_val_reference"]
        c.table("Benchmark cố định của C0 trên test (results/W11/benchmark/benchmark_summary.json); cột tuần 9 là val (mục 5.3.9), chỉ để đối chiếu.",
                ["Chỉ số", "Tuần 11, test (trung vị 3 lần; min–max)", "Tuần 9, val", "Luật"],
                [["Cổng tái tạo so với run 24", f"{th(g['matched'])}/{th(g['track_rows_run24'])} dòng track; {g['events_e1pipe']}/{g['events_run24']} sự kiện R1", "–", "≥ 99% dòng, sự kiện trùng: đạt"],
                 ["FPS toàn pipeline", f"{vn(b['fps_median'], 2)} ({vn(b['fps_min'], 2)}–{vn(b['fps_max'], 2)})", vn(w9["fps_median"], 1), "≥ 15: đạt"],
                 ["Độ trễ p95 total (ms)", f"{vn(b['p95_total_median'], 2)} ({vn(b['p95_total_min'], 2)}–{vn(b['p95_total_max'], 2)})", vn(w9["p95_total_median"], 1), "≤ 500: đạt"],
                 ["Độ trễ p50 từng bước (ms)", f"decode {vn(sp['decode'], 2)}; detect {vn(sp['detect'], 2)}; track {vn(sp['track'], 2)}; alert {vn(sp['alert'], 2)}; persist {vn(sp['persist'], 2)}; total {vn(sp['total'], 2)}", "–", "Báo cáo"],
                 ["Bộ nhớ GPU đỉnh (MB)", vn(b["gpu_peak_mb_max"], 1), "–", "Báo cáo"],
                 ["Chạy ổn định", f"{vn(sb['minutes'], 2)} phút, RSS {vn(sb['rss_min10'], 1)} → {vn(sb['rss_last'], 1)} MB, tỷ số {vn(sb['rss_ratio'], 4)}, không lỗi", f"tỷ số {vn(BS['stability']['rss_ratio'], 4)} (mục 5.3.9)", "RSS phút 60 ≤ 1,10 × phút 10: đạt"],
                 ["Độ dốc RSS (thăm dò)", f"{vn(sb['rss_slope_mb_per_min'], 3)} MB/phút", f"{vn(w9['rss_slope_mb_per_min'], 2)} MB/phút", "Báo cáo"]],
                [3.6, 6.6, 2.4, 3.6], size=8.5, key="t_bench11")
        c.image(a.fig_w11 / "fig_w11_bench.png", 15.5, "Độ trễ p50 từng bước của C0 trên test (trái) và RSS trong 60 phút chạy liên tục, tuần 9 trên val so với tuần 11 trên test (phải).", "f_bench11")
        c.para(f"Đọc kết quả. Hệ thống đã khóa đạt NFR1 trên test với khoảng dư lớn: {vn(b['fps_median'], 1)} FPS so với yêu cầu 15 FPS, p95 {vn(b['p95_total_median'], 1)} ms so với 500 ms. Detector chiếm {vn(100 * sp['detect'] / sp['total'], 0)}% độ trễ p50, nên tối ưu tốc độ (nếu cần) nên nhắm vào detector. Khi ghi độ trễ xuống đĩa, RSS gần như không tăng ({vn(sb['rss_slope_mb_per_min'], 3)} MB/phút so với {vn(w9['rss_slope_mb_per_min'], 2)} MB/phút ở tuần 9), phù hợp với giả thuyết của tuần 9 rằng mức tăng bộ nhớ đến từ việc giữ độ trễ trong RAM.")
        c.para("Giới hạn: một loại GPU (Tesla T4 của Kaggle), video đọc từ tệp chứ không từ camera, độ phân giải 640×512 của Svanström. FPS là năng lực xử lý tối đa khi đọc tệp liên tục, chưa gồm mạng, giải mã luồng camera hay hiển thị trên dashboard. Benchmark dùng lại tập test chỉ để đo tốc độ, không dùng để chọn cấu hình.")

    CODE11 = {"res_050": "Độ phân giải ×0,5", "res_025": "Độ phân giải ×0,25", "dark_050": "Làm tối ×0,5", "dark_025": "Làm tối ×0,25",
              "blur_s1": "Blur σ=1", "blur_s2": "Blur σ=2", "noise_s5": "Nhiễu σ=5", "noise_s15": "Nhiễu σ=15", "jpeg_q50": "JPEG q50", "jpeg_q20": "JPEG q20"}

    def s5411(c):
        c.heading3("5.4.11 Độ bền trước suy giảm chất lượng ảnh và đánh giá ngoài phân phối (tuần 11)")
        c.para("Mục này trả lời câu hỏi nghiên cứu Q3. Phần độ bền dùng bản nháp của Lê Ngọc An (Issue #189, docs/w11/analysis_5.4.11_draft.md, PR #202); Quang chỉ thêm bảng và hình sinh từ tệp kết quả và phần đánh giá ngoài phân phối. Mọi phép thử chỉ để báo cáo, không dùng để chọn lại mô hình, ngưỡng, ROI hay tracker (ADR-0011 mục 5).", italic=True)
        c.md(S5411[0]); c.md(S5411[1])
        rows = []
        for k in ["clean"] + list(CODE11):
            x = RC11[k]; p_ = x["point"]
            if k == "clean":
                d_ = "–"
            else:
                lo, hi = x["paired"]["AP50_Drone"]["delta_ci95"]
                d_ = f"{vn(p_['AP50_Drone'] - CL11['AP50_Drone'])} [{vn(lo)}; {vn(hi)}]"
            rows.append([CODE11.get(k, "Clean"), vn(p_["mAP50"]), vn(p_["AP50_Drone"]), d_, vn(p_["Drone_R"]), vn(p_["track_recall_pooled"]), f"{round(p_['R1_event_recall'] * TM10['alerts']['events'])}/{TM10['alerts']['events']}"])
        c.table(f"Độ bền trên {RB11['videos']} video test (Kaggle run 25; results/W11/robustness/robustness_summary.json). Δ = biến đổi − clean, CI 95% bootstrap ghép cặp theo video, {th(RB11['bootstrap']['n'])} lần, seed {RB11['bootstrap']['seed']}.",
                ["Biến đổi", "mAP@0.5", "AP@0.5 Drone", "Δ AP Drone [CI 95%]", "Recall Drone @0,25", "Track recall", "Event R1"], rows,
                [3.2, 1.6, 2.0, 3.6, 2.0, 1.8, 1.6], size=8, key="t_robust11",
                note="Mọi Δ AP@0.5 Drone có CI nằm hoàn toàn dưới 0, tức suy giảm có ý nghĩa theo luật đặt trước (W11_PLAN mục C). Clean khớp run 24 ở mọi chỉ số (sai khác ≤ 10⁻⁶).")
        c.image(a.fig_w11 / "fig_w11_robust.png", 15.5, "Δ AP@0.5 Drone so với clean kèm CI 95% ghép cặp theo video (trái) và recall Drone tại conf 0,25 (phải) dưới 10 biến đổi tổng hợp của test.", "f_robust11")
        c.md(S5411[2])
        c.table("AP@0.5 theo lớp dưới các biến đổi (điểm ước lượng; CI từng chỉ số trong results/W11/robustness/robustness.csv).",
                ["Biến đổi", "Drone", "Bird", "Airplane", "Helicopter"],
                [[CODE11.get(k, "Clean"), vn(RC11[k]["point"]["AP50_Drone"]), vn(RC11[k]["point"]["AP50_Bird"]), vn(RC11[k]["point"]["AP50_Airplane"]), vn(RC11[k]["point"]["AP50_Helicopter"])] for k in ["clean"] + list(CODE11)],
                [4.2, 3.0, 3.0, 3.0, 3.0], size=8, key="t_robust11_cls")
        u, an = OOD11["uavdb"], OOD11["antiuav300"]; xu, xa = OX11["uavdb"], OX11["antiuav300"]
        c.para(f"Đánh giá ngoài phân phối (W11_PLAN mục D). Hai nguồn camera mặt đất có UAV được đánh giá riêng, không gộp với test Svanström: split test của UAVDB [24] ({th(u['images'])} ảnh, mỗi ảnh một UAV, hộp vuông sinh từ quỹ đạo) và phần RGB của split test Anti-UAV300 [13] ({an['groups']} chuỗi, lấy frame stride 10, {th(an['images'])} frame được chấm, {th(an['gt_boxes'])} hộp GT). Ảnh gốc đưa thẳng vào predict với cùng weights và imgsz 640 như tệp khóa. Chỉ số đăng ký trước: AP@0.5 lớp Drone; recall Drone và recall không xét lớp tại conf 0,25 (IoU ≥ 0,5), để tách “không thấy” khỏi “thấy nhưng gọi sai lớp”; với Anti-UAV300 thêm tỷ lệ frame không có mục tiêu (exist = 0) có Drone ≥ 0,25. Run 27 và 27b không tạo được số nào (Google Drive chặn tải tự động; zip UAVDB xếp ảnh và nhãn cùng thư mục, khác cách đọc viết trước). Các sai lệch G4–G6 được ghi trước khi có số của nguồn tương ứng: Anti-UAV300 tải tay rồi tách bản con có manifest SHA-256 (G4); sửa phần đọc UAVDB (G5); loại đúng {S27C['excluded_invalid_frames_listed']} frame exist = 1 có hộp rỗng đã liệt kê, trong đó {S27C['excluded_invalid_frames_sampled']} frame rơi vào frame được chấm, không sửa nhãn (G6; An đồng ý khi review sau merge). Mọi số được tính lại ngoài Kaggle và khớp tệp kết quả.")
        c.table("Đánh giá ngoài phân phối, mô hình và cấu hình đã khóa (results/W11/kaggle_run_27d/w11_ood/uavdb/ood_metrics.json, results/W11/kaggle_run_27c/w11_ood/antiuav300/ood_metrics.json; thăm dò: results/W11/ood/).",
                ["Chỉ số", "UAVDB test (run 27d)", "Anti-UAV300 RGB test (run 27c)"],
                [["Ảnh / hộp GT / nhóm", f"{th(u['images'])} / {th(u['gt_boxes'])} / {u['groups']} bộ-camera", f"{th(an['images'])} / {th(an['gt_boxes'])} / {an['groups']} chuỗi"],
                 ["AP@0.5 Drone", vn(u["registered"]["AP50_Drone"], 4), vn(an["registered"]["AP50_Drone"], 4)],
                 ["Recall Drone @0,25", vn(u["registered"]["Drone_R_at_0.25"], 4), vn(an["registered"]["Drone_R_at_0.25"], 4)],
                 ["Recall không xét lớp @0,25", vn(u["registered"]["any_class_R_at_0.25"], 4), vn(an["registered"]["any_class_R_at_0.25"], 4)],
                 ["Frame exist = 0 có Drone ≥ 0,25", "–", f"{an['registered']['exist0_frames_with_drone_ge_0.25']}/{an['registered']['exist0_frames']} ({vn(100 * an['registered']['exist0_frac_with_drone'], 1)}%)"],
                 ["Thăm dò: cạnh GT trung vị (px, ảnh gốc)", vn(xu["gt_side_px"]["median"], 0), vn(xa["gt_side_px"]["median"], 0)],
                 ["Thăm dò: IoU tốt nhất, trung vị / tỷ lệ ≥ 0,5", f"{vn(xu['best_iou_any_conf']['median'])} / {vn(100 * xu['best_iou_any_conf']['frac_ge_0.5'], 1)}%", f"{vn(xa['best_iou_any_conf']['median'])} / {vn(100 * xa['best_iou_any_conf']['frac_ge_0.5'], 1)}%"],
                 ["Thăm dò: lớp của dự đoán khớp GT khi bỏ qua lớp", ", ".join(f"{k} {v}" for k, v in sorted(u["exploratory"]["matched_class_at_0.25"].items(), key=lambda z: -z[1])), ", ".join(f"{k} {th(v)}" for k, v in sorted(an["exploratory"]["matched_class_at_0.25"].items(), key=lambda z: -z[1]))],
                 ["Thăm dò: Drone P@0,25 (số dự đoán Drone)", f"{vn(u['exploratory']['Drone_P_at_0.25'], 4)} ({th(u['exploratory']['drone_preds_at_0.25'])})", f"{vn(an['exploratory']['Drone_P_at_0.25'], 4)} ({th(an['exploratory']['drone_preds_at_0.25'])})"]],
                [5.6, 5.3, 5.3], size=8, key="t_ood11",
                note="Dòng “Thăm dò” được tính sau khi xem chỉ số đăng ký trước (scripts/experiments/w11_ood_explore.py), không dùng để đổi luật hay chọn gì. Hai nguồn có quy ước hộp khác nhau nên không so trực tiếp trị số giữa chúng.")
        c.image(a.fig_w11 / "fig_w11_ood.png", 15.5, "Chỉ số ngoài phân phối đăng ký trước trên UAVDB và Anti-UAV300 (trái) và lớp của dự đoán conf cao nhất phủ tâm hộp GT (phải, thăm dò).", "f_ood11")
        c.md(S5411[3])
        c.para("Giới hạn: biến đổi tổng hợp không mô phỏng chuyển động camera, sương, mưa hay nén luồng thực tế; mỗi loại chỉ hai mức. Hai nguồn ngoài phân phối có giấy phép dữ liệu needs_review nên chỉ dùng đánh giá nội bộ, không huấn luyện; hộp UAVDB sinh tự động từ quỹ đạo nên chỉ báo AP@0.5; nhãn Anti-UAV300 có dấu hiệu nhiễu quanh một số frame (W11_PLAN G6). Kết quả này cho thấy giới hạn của một mô hình chỉ huấn luyện trên Svanström; mọi cải thiện ở tuần 12 phải có luật đặt trước và chỉ chọn trên val.")

    # ======================================================================== 5.1, 5.3, 5.4
    def s51(c):
        c.para(f"Mọi bước xử lý dữ liệu thật và huấn luyện chạy trên Kaggle; mỗi lần chạy ghi phiên bản thư viện, phần cứng, commit mã nguồn và SHA-256 của dữ liệu đầu vào. Bảng {R('t_env')} tóm tắt môi trường các lần chạy từ tuần 3 tới tuần 13 (tuần 14 không chạy Kaggle).")
        c.table("Môi trường chạy (env.json, stage_status.json của Kaggle run 04, 09, 12, 12b, 13, 14, 15, 16, 17, 18, 18b, 19b3, 20, 21, 22, 23, 23b, 23c, 24, 25, 26, 27c, 27d, 28, 29a, 30).", ["Thành phần", "Giá trị"],
                [["Phần cứng", "1 × NVIDIA Tesla T4 15 GB (phiên Kaggle có 2 GPU, Ultralytics dùng GPU 0); cùng loại GPU cho mọi mô hình so sánh"],
                 ["Phần mềm", "Python 3.13; PyTorch 2.11.0+cu128 [9]; Ultralytics 8.4.183 [12]; OpenCV 4.14 [8]"],
                 ["Mã nguồn", "Run 04 (baseline A): commit 9597fce. Run 09 (5 cấu hình): commit 1a71f5b; notebook scripts/kaggle/notebooks/w4_run09_train_compare.ipynb; phiên 1–2 tài khoản Kaggle của Quang, phiên 3 (RT-DETR-l) tài khoản của An. Run 12 (tracker mặc định) và run 13 (hai seed mới): commit 26c9462. Run 12b (tracker e1): commit 46d0f3a. Run 14 (YOLO11n + ByteTrack-e1, GPU): commit 7193cc6. Run 15 (video demo cảnh báo, CPU): commit 9e0564a. Run 16 (xuất 40 ảnh val không nhãn, CPU): commit d26aa90. Run 17 (V2 trong detector, chẩn đoán hộp trùng, mã hóa lại video H.264; GPU, PyTorch 2.11.0+cu130): commit 42fd731. Tuần 9 (GPU T4, PyTorch 2.11.0+cu130): run 18 benchmark C0, C1, CPU, commit 7833289; run 18b chạy lại C2, commit 834dc3f (mã đo trùng 7833289 và 3ea87d9); run 19b3 FBD-SV-2024, commit f18a4d3; run 20 chạy ổn định 60 phút, commit 98bc379; dataset tools dựng từ đúng commit, notebook kiểm SHA-256 từng tệp. Tuần 10 (GPU T4): run 21 Commons neg_eval và run 22 hard negative 3 seed, commit 9bceaa7; run 23 AirBirds, commit 67f3505; run 23c AirBirds xoá OSD, commit f1ec3ff; run 24 mở test, commit " + IN24["commit"][:7] + ". Tuần 11 (GPU T4, cấu hình kiểm theo freeze_w11.json trước khi chạy): run 25 độ bền, commit " + IN25["commit"][:7] + "; run 26 benchmark test, commit " + IN26["commit"][:7] + "; run 27d UAVDB, commit " + IN27["uavdb"]["commit"][:7] + "; run 27c Anti-UAV300, commit " + IN27["antiuav300"]["commit"][:7] + " (run 27, 27b FAILED, không dùng số). Tuần 12: run 28 ablation val, commit " + IN28["commit"][:7] + "; run 29a UAVDB val, commit " + IN29["commit"][:7] + " (bản Actions bị huỷ khi còn xếp hàng, Quang chạy tay cùng commit, Output lấy bằng job fetch); job gọi qua GitHub Actions (ADR-0016), khi Kaggle để hàng đợi thì Quang chạy tay notebook và Actions chỉ tải Output. Pipeline phát lại (build_bundle, API, dashboard) chạy trên máy cá nhân với FastAPI, Uvicorn và SQLite của Python, chỉ đọc kết quả đã sinh trên Kaggle. Đánh giá cảnh báo chạy trên máy cá nhân từ bằng chứng run 14 (chỉ tệp CSV nhỏ). Tuần 7: ByteTrack-e1 chạy lại offline trên detection đã lưu của run 14 (scripts/tracking/offline_track.py, Ultralytics 8.4.183 trên CPU, không giải mã video), commit 5018812"],
                 ["Dữ liệu", "e1-yolo-v1, fingerprint d0ac7e23…, đóng gói một tệp zip, kiểm SHA-256 từng ảnh trước khi huấn luyện"],
                 ["Tái lập", "seed 20261013 (run 04, 09), 20261029 và 20261030 (run 13), deterministic = true; 50 epoch, patience 15; weights best.pt/last.pt lưu Google Drive kèm SHA-256 (weights_manifest.json). Tracking: model.track với persist = False, tracker khởi tạo lại cho từng video; hai phiên Kaggle khác nhau (run 12 và 12b) cho track log trùng từng byte ở 75/76 cặp video (mục 5.4.3), cho thấy detector và tracker chạy tất định"]],
                [3.4, 12.8], key="t_env")

    def s52(c):
        bt, bs = tc("tracker_bytetrack_e1"), tc("tracker_botsort_e1")
        c.para("Tuần 5 hoàn thành phần đầu của pipeline: đọc video → detector → tracker → track log và độ đo liên kết (scripts/kaggle/w5_track_videos.py, w5_track_metrics.py; Issue #57, ADR-0008). Pipeline chạy offline trên Kaggle, trên toàn bộ frame của các video khả kiến tập val trong e1-yolo-v1; tập test vẫn khóa. Tuần 6 bổ sung mô-đun cảnh báo theo ROI (thiết kế ở mục 4.3); API và dashboard được bổ sung ở tuần 8 (cuối mục này).")
        c.table("Đầu vào và đầu ra của job tracking (inputs.json, stage_status.json của Kaggle run 12 và 12b).", ["Bước", "Nội dung"],
                [["Đầu vào", f"{IN12['videos']} video val (Airplane {IN12['by_class']['Airplane']}, Bird {IN12['by_class']['Bird']}, Drone {IN12['by_class']['Drone']}, Helicopter {IN12['by_class']['Helicopter']}), {IN12['gt_frames']:,} frame có nhãn".replace(",", ".") + "; weights baseline A (SHA-256 65dd67fb…, kiểm trước khi chạy); số frame giải mã đối chiếu với audit W2"],
                 ["Detector", "YOLOv8n @640 (baseline A), confidence 0,1 đưa vào tracker để ByteTrack dùng được hộp điểm thấp, NMS IoU 0,7"],
                 ["Tracker", "ByteTrack và BoT-SORT qua model.track của Ultralytics [1]; cấu hình mặc định (run 12) và e1 (run 12b, chỉ đổi track_buffer 30 → 45, do An đặt trước); job ghi khác biệt so với cấu hình mặc định của phiên bản đang chạy"],
                 ["Đầu ra", "Track log CSV mỗi video × tracker (frame, id, lớp, confidence, hộp); độ đo theo video và tổng hợp theo lớp; FPS theo video; 3 video demo có vẽ ID; stage_status.json"],
                 ["Video demo", "Chọn theo luật đặt trước trong job: video Drone và Bird có nhiều frame GT nhất, cộng video Drone có nhiều ID switch nhất: " + ", ".join(x["video_id"] for x in DEMO) + " (Google Drive, link và SHA-256 trong demo_index.json)"]],
                [3.0, 13.2], size=8.5, key="t_trackjob")
        c.para(f"Tuần 6 chạy lại job với detector YOLO11n s20261030 (best.pt SHA-256 a3de1e01…) và ByteTrack-e1 trên cùng {IN14['videos']} video val (Kaggle run 14, Issue #74). Job lưu thêm ba loại dữ liệu cho bước cảnh báo: detection thô của detector (confidence ≥ 0,1) cho luật R0, hộp nhãn theo frame kèm fps và kích thước video, và kết quả ghép track với nhãn theo frame. Các tệp này nằm trong results/W06/kaggle_run_14/w6_run14/, mỗi video một tệp. Bộ đánh giá cảnh báo (scripts/alert/evaluate_alerts.py) đọc các tệp đó, kiểm SHA-256 của weights, ghi SHA-256 của hai tệp cấu hình vào kết quả, từ chối chạy nếu dữ liệu không phải tập val, và ghi nhật ký cảnh báo, sự kiện GT và tổng hợp theo ROI × luật × điểm đại diện. Kaggle run 15 dựng 3 video demo có vẽ ROI, track và dải cảnh báo R0/R1 ({', '.join(x['video_id'] for x in DEMO15)}; Google Drive demo/W06, SHA-256 trong demo_index.json); cảnh báo vẽ trên video trùng từng dòng với alert_log.csv.")
        c.para(f"Trên Kaggle T4, FPS trung vị theo video (gồm giải mã, detector và tracker) của ByteTrack-e1 là {vn(TD['fps_median']['tracker_bytetrack_e1'], 1)} và BoT-SORT-e1 là {vn(TD['fps_median']['tracker_botsort_e1'], 1)} (track_decision.json). Đây chỉ là số tham khảo: cùng cấu hình ByteTrack nhưng hai lần chạy cho {vn(TD['fps_median']['tracker_bytetrack_default'], 1)} và {vn(TD['fps_median']['tracker_bytetrack_e1'], 1)} FPS. Benchmark tốc độ có điều kiện cố định và nhiều lần đo làm ở tuần 9.")

    def s53(c):
        c.heading3("5.3.1 Baseline A (tuần 3)")
        c.para(f"Baseline A là YOLOv8n khởi tạo từ trọng số COCO, ảnh vào 640, tối đa 50 epoch, dừng sớm khi fitness trên val không cải thiện sau 15 epoch (giao thức: docs/w3/training_protocol.md). Toàn bộ số liệu dưới đây đo trên tập validation; tập test vẫn khóa. Vì val vừa dùng để dừng sớm và chọn checkpoint, các số này lạc quan và không được so trực tiếp với chỉ tiêu trên test ở Bảng {R('t_targets')}.")
        c.para(f"Quá trình huấn luyện dừng ở epoch 36, checkpoint tốt nhất ở epoch 21, tổng thời gian khoảng 27 phút (Hình {R('f_lc')}). Loss trên train giảm đều trong khi loss hộp trên val không giảm thêm sau khoảng epoch 12–20 và mAP trên val đạt đỉnh ở epoch 21, cho thấy mô hình bắt đầu khớp quá mức với tập train; cơ chế dừng sớm giữ checkpoint tại đỉnh.")
        c.image(a.fig_w3 / "fig_w3_learning_curves.png", 15.5, "Learning curve của baseline A: box loss trên train và val, mAP trên val theo epoch (train/results.csv, Kaggle run 04).", "f_lc")
        c.para(f"Kết quả theo lớp ở Bảng {R('t_baseline')} và Hình {R('f_perclass')}. AP@0.5 và AP@0.5:0.95 tính trên toàn bộ đường precision–recall với ngưỡng confidence 0,001. Cột P và R là giá trị Ultralytics báo tại một ngưỡng confidence chung cho mọi lớp, chọn để F1 trung bình các lớp lớn nhất; đây không phải ngưỡng vận hành.")
        c.table("Kết quả baseline A trên val (baseline_A_val_metrics.json).", ["Lớp", "P", "R", "AP@0.5", "AP@0.5:0.95"],
                [["Airplane", "0,764", "0,672", "0,677", "0,306"], ["Bird", "0,729", "0,849", "0,865", "0,382"],
                 ["Drone", "0,838", "0,871", "0,809", "0,266"], ["Helicopter", "0,921", "0,867", "0,879", "0,414"],
                 ["Tất cả", "0,813", "0,815", "0,807", "0,342"]], [3.4, 2.6, 2.6, 3.4, 3.4], key="t_baseline")
        c.image(a.fig_w3 / "fig_w3_per_class_ap.png", 13.5, "AP@0.5 và AP@0.5:0.95 theo lớp trên val (baseline_A_val_per_class.csv).", "f_perclass")
        c.para(f"Ngưỡng vận hành được chọn theo giao thức: duyệt confidence 0,05–0,90 bước 0,05, chọn ngưỡng có F1 lớp Drone lớn nhất trên val, đồng hạng thì lấy ngưỡng cao hơn. Ngưỡng chọn được là 0,25 (Bảng {R('t_op')}). Ngưỡng có F1 trung bình 4 lớp lớn nhất là 0,35 (F1 = 0,814), chỉ dùng để tham khảo.")
        c.table("Ngưỡng vận hành chọn trên val (operating_points.csv, Kaggle run 05).", ["Confidence", "Drone P", "Drone R", "Drone F1", "4 lớp P", "4 lớp R", "F1 trung bình"],
                [["0,20", "0,794", "0,884", "0,836", "0,786", "0,843", "0,799"],
                 ["0,25 (chọn)", "0,832", "0,882", "0,856", "0,814", "0,837", "0,808"],
                 ["0,30", "0,834", "0,878", "0,855", "0,826", "0,826", "0,811"],
                 ["0,35", "0,837", "0,870", "0,853", "0,835", "0,818", "0,814"]],
                [2.6, 2.0, 2.0, 2.0, 2.0, 2.0, 2.6], size=8.5, key="t_op")
        # --- W4
        c.heading3("5.3.2 So sánh các cấu hình detector (tuần 4)")
        c.para("Nhóm không mặc định chọn một mô hình rồi chỉ huấn luyện mô hình đó. Năm cấu hình mới được huấn luyện trên cùng tập e1-yolo-v1, cùng seed, cùng ngân sách 50 epoch / patience 15 và cùng phiên bản thư viện; mỗi cấu hình chỉ đổi một yếu tố so với mốc gần nhất để biết khác biệt đến từ đâu (docs/w4/training_protocol_w4.md mục 4). Mỗi mô hình được phân tích bằng cùng script và cùng cách chọn ngưỡng (F1 lớp Drone lớn nhất trên val). Luật chọn mô hình được ghi vào giao thức trước khi có kết quả (commit 2ae4c50, PR #51, 27/10/2026).")
        rows = []
        for m in ORDER:
            r = CMP[m]
            rows.append([m, CHANGE[m], r["imgsz"], vn(r["map50"]), vn(r["map50_95"]), vn(r["ap50_95_Drone"]),
                         f"{vn(r['Drone_F1_op'])} ({vn(r['conf_op'], 2)})", vn(r["inference_ms"], 2), f"{r['epochs_run']} ({r['best_epoch']})",
                         "OK" if r["train_health"] == "OK" else "Không hợp lệ"])
        sds = [float(CMP[m]["val_map50_95_epoch_sd"]) for m in ORDER if CMP[m]["train_health"] == "OK"]
        c.table("Sáu cấu hình detector trên val (results/W04/comparison_w4.csv, tạo bằng scripts/reporting/build_comparison.py).",
                ["Cấu hình", "Đổi so với mốc", "imgsz", "mAP@0.5", "mAP@0.5:0.95", "AP@0.5:0.95 Drone", "F1 Drone (ngưỡng)", "ms/ảnh", "Epoch (best)", "Train"],
                rows, [2.7, 2.6, 1.0, 1.3, 1.5, 1.5, 1.7, 1.1, 1.3, 1.4], size=7.5, key="t_cmp",
                note=f"Số đo trên val (lạc quan). ms/ảnh: thời gian suy luận trong bước val trên T4, chưa phải FPS pipeline. rtdetr_l_640 không hợp lệ: loss thành NaN từ epoch 3 (train/results.csv). Độ lệch chuẩn mAP@0.5:0.95 trên val giữa các epoch (bỏ 5 epoch đầu) là {vn(min(sds), 3)}–{vn(max(sds), 3)} tùy mô hình.")
        c.image(a.fig_w4 / "fig_w4_accuracy_vs_latency.png", 15, "mAP@0.5:0.95 trên val và thời gian suy luận; vạch đứt là giới hạn 25 ms/ảnh của luật chọn (comparison_w4.csv).", "f_acc_lat")
        c.image(a.fig_w4 / "fig_w4_ap_by_class.png", 15.5, "AP@0.5 theo lớp của sáu cấu hình trên val (comparison_w4.csv).", "f_ap_class")
        A, Y = CMP["baseline_A"], CMP["yolo11n_640"]
        c.para(f"Áp dụng luật chọn đặt trước (Bảng {R('t_cmp')}, Hình {R('f_acc_lat')}):")
        c.bullets([
            f"Ràng buộc tốc độ ≤ 25 ms/ảnh loại rtdetr_l_640 ({vn(CMP['rtdetr_l_640']['inference_ms'], 1)} ms); mô hình này cũng không hợp lệ do lỗi huấn luyện.",
            f"mAP@0.5:0.95 cao nhất là yolo11n_640 ({vn(Y['map50_95'], 4)}), tiếp theo là baseline_A ({vn(A['map50_95'], 4)}). Chênh lệch {vn(float(Y['map50_95']) - float(A['map50_95']), 4)} nhỏ hơn 0,01 nên được coi là hòa.",
            f"Khi hòa, luật chọn mô hình nhanh hơn: baseline_A ({vn(A['inference_ms'], 3)} ms) so với yolo11n_640 ({vn(Y['inference_ms'], 3)} ms). Kết quả: giữ baseline A (YOLOv8n @640) làm detector cho tuần 5 (ADR-0007)."])
        c.para(f"Chênh lệch tốc độ giữa hai mô hình chỉ khoảng {vn(float(Y['inference_ms']) - float(A['inference_ms']), 3)} ms, nằm trong sai số của một lần đo; nếu coi tốc độ cũng hòa thì tiêu chí phụ (F1 lớp Drone) sẽ chọn YOLO11n ({vn(Y['Drone_F1_op'])} so với {vn(A['Drone_F1_op'])}). Nhóm không đổi luật sau khi xem số; kết luận được ghi là hai mô hình ngang nhau trong phạm vi một seed và chạy lại ít nhất ba seed (đã thực hiện ở tuần 5, mục 5.3.3). Thay detector chỉ là thay tệp weights, không đổi giao diện detector → tracker, nên lựa chọn này không chặn tuần 5.")

    def s53_w5(c):
        c.heading3("5.3.3 Chọn lại detector sau ba seed (tuần 5)")
        S = SD["summary"]; A3, Y3 = S["baseline_A"], S["yolo11n_640"]
        c.para(f"Tuần 4 kết luận baseline A và YOLO11n ngang nhau trong phạm vi một seed. Tuần 5 huấn luyện thêm hai seed (20261029, 20261030) cho cả hai mô hình với cùng dữ liệu, cấu hình, ngân sách epoch và phần cứng (Kaggle run 13), rồi chọn lại theo luật ghi trước khi có số liệu hai seed mới (docs/w4/training_protocol_w4.md mục 6): chênh mAP@0.5:0.95 trung bình từ 0,01 trở lên thì chọn mô hình cao hơn; nếu hòa thì mô hình nhanh hơn ít nhất 10% được chọn; nếu vẫn hòa thì so F1 lớp Drone tại ngưỡng vận hành (chênh từ 0,01); nếu vẫn hòa thì giữ baseline A. Luật này được viết sau khi đã biết kết quả seed thứ nhất; điều này được ghi rõ trong giao thức.")
        rows = []
        for r in SEED:
            rows.append(["baseline A" if r["family"] == "baseline_A" else "YOLO11n", r["seed"], vn(r["map50"]), vn(r["map50_95"], 4), vn(r["ap50_95_Drone"]),
                         f"{vn(r['Drone_F1_op'])} ({vn(r['conf_op'], 2)})", vn(r["inference_ms"], 2), f"{r['epochs_run']} ({r['best_epoch']})"])
        c.table("Kết quả theo seed trên val (results/W05/seed_comparison.csv, tạo bằng scripts/reporting/build_seed_comparison.py).",
                ["Mô hình", "Seed", "mAP@0.5", "mAP@0.5:0.95", "AP@0.5:0.95 Drone", "F1 Drone (ngưỡng)", "ms/ảnh", "Epoch (best)"],
                rows, [2.2, 1.9, 1.6, 2.0, 2.1, 2.4, 1.6, 2.0], size=8, key="t_seeds",
                note=f"Trung bình ± độ lệch chuẩn mAP@0.5:0.95: baseline A {vn(A3['map']['mean'], 4)} ± {vn(A3['map']['sd'], 4)}, YOLO11n {vn(Y3['map']['mean'], 4)} ± {vn(Y3['map']['sd'], 4)}. Mọi run có train_health = OK, cùng fingerprint d0ac7e23…, Ultralytics 8.4.183, Tesla T4.")
        c.image(a.fig_w5 / "fig_w5_seeds.png", 15.5, "mAP@0.5:0.95 và F1 lớp Drone theo seed trên val; gạch ngang là trung bình (seed_comparison.csv).", "f_seeds")
        dm = Y3["map"]["mean"] - A3["map"]["mean"]; df = Y3["f1"]["mean"] - A3["f1"]["mean"]
        dsp = abs(Y3["ms"]["mean"] - A3["ms"]["mean"]) / max(Y3["ms"]["mean"], A3["ms"]["mean"])
        c.para(f"Áp dụng luật (Bảng {R('t_seeds')}, Hình {R('f_seeds')}, seed_decision.json): chênh mAP@0.5:0.95 trung bình +{vn(dm, 4)} (hòa); chênh tốc độ {vn(100 * dsp, 1)}% (hòa); chênh F1 lớp Drone +{vn(df, 4)}, vượt 0,01. Kết quả: chọn YOLO11n @640 làm detector từ tuần 6 (ADR-0007 bản cập nhật). Bằng chứng ở tiêu chí phụ yếu: chênh F1 nhỏ hơn độ lệch chuẩn giữa các seed ({vn(A3['f1']['sd'], 3)} và {vn(Y3['f1']['sd'], 3)}), và YOLO11n chỉ cao hơn ở 2/3 seed. Chênh mAP ổn định hơn (YOLO11n cao hơn ở cả ba seed, mỗi lần dưới 0,01). Kết luận thực tế là hai mô hình gần như tương đương trên val; đổi detector chỉ là đổi tệp weights. Weights dùng ở tuần 6 là seed có mAP trung vị (yolo11n_640_s20261030), không lấy seed cao nhất để tránh chọn cực đại trên một đại lượng nhiễu; An đã duyệt luật này (ADR-0007, Accepted).")
        c.heading3("5.3.4 So sánh tracker (tuần 5)")
        bt, bs = tc("tracker_bytetrack_e1"), tc("tracker_botsort_e1")
        d = TD["decision"]
        c.para("Bộ dữ liệu Svanström không có track ID và mỗi frame chỉ có tối đa một hộp nhãn. Vì vậy nhóm đánh giá độ ổn định ID của vật thể được gán nhãn bằng GT dẫn xuất \"1 track/video\" (ADR-0008): mọi frame có hộp nhãn trong một video được coi là cùng một đối tượng; ở mỗi frame chọn track có IoU lớn nhất với hộp nhãn, khớp khi IoU ≥ 0,5 (0,3 làm phân tích độ nhạy). Độ đo gồm số ID switch trên 1000 frame GT, độ phủ ID chính (số frame khớp với ID xuất hiện nhiều nhất chia số frame GT), track recall và số lần đứt track. Đây không phải MOTA, IDF1 hay HOTA vì các đối tượng khác trong khung hình không có nhãn. Luật so sánh đặt trước: chênh tương đối ID switch dưới 20% hoặc tuyệt đối dưới 1/1000 frame là hòa, khi hòa giữ ByteTrack (ADR-0005); An chốt cấu hình e1 và chỉ so cặp e1 trước khi chạy run 12b (docs/w5/tracking_protocol_w5.md).")
        rows = []
        for t, lab in (("tracker_bytetrack_default", "ByteTrack mặc định"), ("tracker_botsort_default", "BoT-SORT mặc định"),
                       ("tracker_bytetrack_e1", "ByteTrack-e1"), ("tracker_botsort_e1", "BoT-SORT-e1")):
            r5, r3 = tc(t), tc(t, "0.3")
            rows.append([lab, vn(r5["idsw_per_1000_gt_frames"], 2), r5["id_switches"], vn(r5["track_recall_pooled"]), vn(r5["median_dominant_id_coverage"]),
                         f"{r5['videos_single_id']}/{r5['videos']}", r5["fragments"], r3["fragments"], r5["false_tracks"], vn(TD["fps_median"][t], 1)])
        c.table("Độ đo liên kết trên 38 video val, detector baseline A (results/W05/track_comparison.csv, tạo bằng scripts/reporting/build_track_comparison.py).",
                ["Tracker", "ID switch / 1000 frame GT", "ID switch", "Track recall", "Trung vị độ phủ ID chính", "Video chỉ 1 ID", "Đứt track (IoU 0,5)", "Đứt track (IoU 0,3)", "Track giả", "FPS trung vị"],
                rows, [2.6, 1.7, 1.3, 1.4, 1.7, 1.4, 1.5, 1.5, 1.3, 1.4], size=7.5, key="t_track",
                note="GT dẫn xuất 1 track/video, IoU ≥ 0,5 trừ cột ghi IoU 0,3. \"Track giả\" là ID không bao giờ khớp mục tiêu và dài ≥ 5 frame; có thể là vật thể thật không được gán nhãn, nên không dùng làm tỷ lệ cảnh báo giả. FPS gồm giải mã, detector và tracker trên Kaggle T4.")
        c.image(a.fig_w5 / "fig_w5_tracking_by_class.png", 15.5, "ID switch trên 1000 frame GT theo lớp, ByteTrack-e1 và BoT-SORT-e1, IoU 0,5 (track_comparison.csv).", "f_track_cls")
        pv = d["per_video"]
        c.para(f"Áp dụng luật cho cặp e1 (Bảng {R('t_track')}, track_decision.json): ByteTrack-e1 {vn(bt['idsw_per_1000_gt_frames'], 3)} so với BoT-SORT-e1 {vn(bs['idsw_per_1000_gt_frames'], 3)} ID switch / 1000 frame GT, chênh tương đối {vn(100 * d['rel_diff'], 1)}%, dưới 20%, nên hòa. Kết quả: giữ ByteTrack-e1 cho tuần 6. So theo video, BoT-SORT tốt hơn ở {pv['tracker_botsort_e1_better']} video, ByteTrack ở {pv['tracker_bytetrack_e1_better']} video, {pv['equal']} video bằng nhau; trung vị độ phủ ID chính của ByteTrack cao hơn ({vn(bt['median_dominant_id_coverage'])} so với {vn(bs['median_dominant_id_coverage'])}). Theo lớp (Hình {R('f_track_cls')}), Airplane có nhiều ID switch nhất; Bird chỉ có 3 video nên số liệu dao động lớn.")
        # --- W6
        c.heading3("5.3.5 Tracking khi đổi detector (tuần 6)")
        A6, Y6 = sw("baseline_A"), sw("yolo11n_s20261030")
        c.para("Run 14 giữ nguyên ByteTrack-e1 và chỉ đổi detector từ baseline A sang YOLO11n s20261030, trên cùng 38 video val và cùng cách đo (GT dẫn xuất, IoU 0,5). Bảng và hình dưới đây là mô tả, không phải luật chọn: detector đã được chọn ở mục 5.3.3 và không đổi lại sau khi xem kết quả tracking.")
        rows = []
        for k in ("all", "Airplane", "Bird", "Drone", "Helicopter"):
            a_, b_ = sw("baseline_A", k), sw("yolo11n_s20261030", k)
            rows.append(["Tất cả" if k == "all" else k, a_["videos"], f"{vn(a_['idsw_per_1000_gt_frames'], 2)} → {vn(b_['idsw_per_1000_gt_frames'], 2)}",
                         f"{vn(a_['track_recall_pooled'])} → {vn(b_['track_recall_pooled'])}", f"{vn(a_['median_dominant_id_coverage'])} → {vn(b_['median_dominant_id_coverage'])}",
                         f"{a_['videos_single_id']} → {b_['videos_single_id']}", f"{a_['false_tracks']} → {b_['false_tracks']}"])
        c.table("Đổi detector, cùng ByteTrack-e1: baseline A → YOLO11n trên 38 video val (results/W06/detector_swap_tracking/summary.csv, tạo bằng scripts/reporting/compare_detector_tracking.py).",
                ["Lớp", "Video", "ID switch / 1000 frame GT", "Track recall", "Trung vị độ phủ ID chính", "Video chỉ 1 ID", "Track giả"],
                rows, [2.2, 1.3, 3.2, 2.6, 3.0, 2.2, 1.7], size=8, key="t_swap")
        c.image(a.fig_w6 / "fig_w6_detector_swap.png", 15.5, "ID switch trên 1000 frame GT theo lớp khi đổi detector, cùng ByteTrack-e1 (detector_swap_tracking/summary.csv).", "f_swap")
        ov = SWJ["overlap"]; hv = SWJ["b_idsw_in_videos_with_ge30_overlap_frames"]; yp = DUP["tracks"]["yolo11n"]; ap_ = DUP["tracks"]["baseline_A"]
        c.para(f"Đổi sang YOLO11n làm ID switch tăng gấp đôi ({vn(A6['idsw_per_1000_gt_frames'], 2)} → {vn(Y6['idsw_per_1000_gt_frames'], 2)}), riêng lớp Drone từ {vn(sw('baseline_A', 'Drone')['idsw_per_1000_gt_frames'], 2)} lên {vn(sw('yolo11n_s20261030', 'Drone')['idsw_per_1000_gt_frames'], 2)} (Bảng {R('t_swap')}, Hình {R('f_swap')}); YOLO11n kém hơn ở {SWJ['per_video']['b_worse']} video, tốt hơn ở {SWJ['per_video']['b_better']} video. Số frame có hai track chồng nhau (IoU ≥ 0,3) tăng từ {ov['baseline_A']['frames']} lên {ov['yolo11n_s20261030']['frames']}; {hv['videos']} video có ít nhất 30 frame như vậy chiếm {hv['idsw']}/{hv['idsw_total']} ID switch. Tính theo cặp ID track, {yp['same_class_id_pairs']}/{yp['same_class_id_pairs'] + yp['cross_class_id_pairs']} cặp chồng nhau của YOLO11n là cùng lớp (baseline A: {ap_['same_class_id_pairs']}/{ap_['same_class_id_pairs'] + ap_['cross_class_id_pairs']}; results/W06/duplicate_boxes.json). [Suy luận] YOLO11n sinh nhiều hộp cùng lớp chồng nhau hơn mà NMS IoU 0,7 không loại, và tracker tạo hai track trên một vật. Kết luận: mAP trên ảnh (mục 5.3.3) không phản ánh độ ổn định ID; mọi thay đổi detector phải được đánh giá lại ở tầng tracking và cảnh báo.")
        c.heading3("5.3.6 Đánh giá cảnh báo theo vùng (tuần 6)")
        c.para(f"Luật so sánh đặt trước (ADR-0009, theo Thuyết minh mục 12): R1 đạt nếu giảm ít nhất 30% số cảnh báo sai trên video không có Drone so với R0, trong khi event recall giảm không quá 5 điểm %. Sự kiện GT là đoạn tâm hộp nhãn Drone nằm trong ROI liên tục ≥ 0,3 giây; cảnh báo khớp sự kiện nếu giao với khoảng thời gian của sự kiện nới rộng 1 giây mỗi phía; mọi cảnh báo trên video Airplane, Bird, Helicopter là cảnh báo sai. Đánh giá chạy một lần, sau khi ADR-0009 được duyệt (PR #81 merge ngày 02/11/2026), trên {AL['videos']} video val (Drone {AL['by_class']['Drone']}, Airplane {AL['by_class']['Airplane']}, Bird {AL['by_class']['Bird']}, Helicopter {AL['by_class']['Helicopter']}).")
        rows = []
        for lab, g in (("R0 (chỉ detector)", R0), ("R1 (theo track)", R1)):
            rows.append([lab, f"{g['detected']}/{g['events']}", g["alerts"], g["false_alerts_nondrone"], vn(g["false_alerts_per_hour_nondrone_upper95"], 1),
                         g["false_alerts_drone_videos"], g["duplicates"], vn(g["event_precision_1to1"]), vn(g["latency_median_s"])])
        c.table("Cảnh báo trên val, ROI center_hex, điểm tâm (results/W06/alert_eval/alert_summary.json, tạo bằng scripts/alert/evaluate_alerts.py).",
                ["Luật", "Sự kiện phát hiện", "Cảnh báo", "Sai (video không Drone)", "Cận trên 95% sai/giờ", "Sai (video Drone)", "Lặp", "Precision một-một", "Độ trễ trung vị (s)"],
                rows, [2.6, 1.7, 1.4, 2.0, 1.9, 1.7, 1.1, 1.9, 1.9], size=8, key="t_alerts",
                note=f"Video không Drone: 21 video, {vn(R0['hours_nondrone'] * 60, 1)} phút. Cận trên 95% là cận Poisson một phía của số cảnh báo sai chia số giờ, giả định các cảnh báo độc lập; chỉ để thấy độ bất định. Precision một-một ghép mỗi cảnh báo với tối đa một sự kiện (ghép cặp lớn nhất), nên cảnh báo lặp bị tính là không đúng.")
        c.image(a.fig_w6 / "fig_w6_alerts.png", 15.5, "Cảnh báo sai, cảnh báo lặp và sự kiện bỏ sót của R0 và R1, ROI center_hex, điểm tâm (alert_summary.json).", "f_alerts")
        c.para(f"Áp dụng luật (Bảng {R('t_alerts')}, Hình {R('f_alerts')}): cảnh báo sai trên video không Drone giảm từ {R0['false_alerts_nondrone']} xuống {R1['false_alerts_nondrone']} (giảm 100%), event recall giữ {R1['detected']}/{R1['events']}, nên R1 đạt. Cái giá của R1 là độ trễ: trung vị {vn(R1['latency_median_s'])} giây so với {vn(R0['latency_median_s'])} giây của R0, đúng bằng thời gian xác nhận và lưu lại tối thiểu đã đặt; R1 cũng có {R1['duplicates']} cảnh báo lặp, khi track mới sau đổi ID không được nối vào cảnh báo cũ (mục 5.4.4). Giới hạn quan trọng: mẫu âm tính chỉ {vn(R0['hours_nondrone'] * 60, 1)} phút, xa mức ≥ 2 giờ; với 0 cảnh báo sai, cận trên 95% của R1 vẫn khoảng {vn(R1['false_alerts_per_hour_nondrone_upper95'], 0)} cảnh báo/giờ. Kết quả chỉ cho thấy R1 lọc được các lỗi gặp trong mẫu này, không chứng minh tỷ lệ cảnh báo giả thấp khi vận hành. Đo trên video âm tính công khai dời sang tuần 9 (mục 3.2.6, ADR-0013, ADR-0014).")

    def s54(c):
        c.heading3("5.4.1 Baseline A (tuần 3)")
        c.para("Phân tích lỗi thực hiện tại ngưỡng 0,25 trên val, khớp dự đoán với nhãn khi cùng lớp và IoU ≥ 0,5 (scripts/kaggle/w3_analyze_baseline.py, Kaggle run 05). Bốn nhận xét chính:")
        c.rich([("Bỏ sót chiếm phần lớn lỗi, nhầm lớp ít. ", True), ("Khi bỏ điều kiện cùng lớp, số hộp bị bỏ sót là Airplane 83/289, Drone 58/511, Helicopter 30/285, Bird 2/73; số hộp bị gán sai lớp chỉ từ 1 đến 6 ở mỗi cặp lớp (class_confusion.csv).", False)])
        c.rich([("Recall không giảm đều theo cỡ vật thể. ", True), (f"Hộp nhỏ hơn 32×32 px có recall 0,863, không thấp hơn hộp vừa (0,803) (Hình {R('f_recall_size')}). Recall thấp của Airplane cỡ vừa (0,563) tập trung ở ba video: V_AIRPLANE_027 (0/33), V_AIRPLANE_007 (8/30), V_AIRPLANE_005 (16/33) (recall_by_video.csv), nên đây là lỗi theo cảnh hơn là theo kích thước. Helicopter cỡ nhỏ có recall thấp nhất (0,667, 60 hộp).", False)])
        c.image(a.fig_w3 / "fig_w3_recall_by_size.png", 15, "Recall theo lớp và cỡ hộp tại confidence 0,25 trên val; bỏ các ô có dưới 5 hộp (recall_by_size.csv, Kaggle run 05).", "f_recall_size")
        c.rich([("Định vị hộp còn kém với vật thể nhỏ. ", True), ("Khoảng cách giữa AP@0.5 (0,809) và AP@0.5:0.95 (0,266) lớn nhất ở lớp Drone, nghĩa là mô hình tìm được vật thể nhưng hộp chưa khớp chặt. Hai nguyên nhân có thể là nhãn lệch một frame ở video dư một mục và độ rộng hộp nhãn không đồng đều (mục 3.2.3).", False)])
        c.rich([("Tập val không có ảnh nền trống thật. ", True), ("38/40 ảnh val không có nhãn có dự đoán ở ngưỡng 0,25 (negatives_fp.json), nhưng đây không phải dự đoán sai trên nền trời: 20 ảnh là frame 0 của video dư một mục (17 Drone, 3 Bird) và 20 ảnh là đoạn sau khi nhãn dừng (f110–f300) của V_BIRD_041. Tuần 6 xác nhận bằng mắt rằng cả 40 ảnh đều có vật thể thật (mục 5.4.5). Vì vậy chưa đo được tỷ lệ cảnh báo giả trên nền trời; việc này cần video không có vật thể (tuần 9, mục 3.2.6).", False)])
        c.heading3("5.4.2 Kết quả so sánh tuần 4")
        A, B, A9, AU, RT = (CMP[m] for m in ("baseline_A", "detector_B", "baseline_A_960", "baseline_A_aug", "rtdetr_l_640"))
        c.rich([("Tăng imgsz lên 960 không giúp. ", True), (f"baseline_A_960 đạt mAP@0.5:0.95 {vn(A9['map50_95'])}, thấp hơn baseline A ({vn(A['map50_95'])}), trong khi chậm gấp {vn(float(A9['inference_ms']) / float(A['inference_ms']), 1)} lần. Mọi ảnh trong e1-yolo-v1 có kích thước gốc 640×512 (yolo_manifest.csv.gz), nên imgsz 960 chỉ phóng to ảnh chứ không thêm chi tiết. Muốn có thêm chi tiết cho vật thể nhỏ cần nguồn ảnh có độ phân giải cao hơn, không phải tăng imgsz.", False)])
        c.rich([("Model lớn hơn cũng không giúp trên lớp Drone. ", True), (f"detector_B (YOLOv8s @960) đạt {vn(B['map50_95'])}, ngang baseline_A_960 khi chỉ đổi cỡ model; AP@0.5 lớp Helicopter cao nhất ({vn(B['ap50_Helicopter'])}) nhưng lớp Drone thấp nhất ({vn(B['ap50_Drone'])}), và thời gian suy luận {vn(B['inference_ms'], 1)} ms/ảnh.", False)])
        c.rich([("Giảm scale augmentation làm kết quả kém hơn. ", True), (f"baseline_A_aug (scale 0,3) đạt {vn(AU['map50_95'])}, thấp hơn baseline A {vn(float(A['map50_95']) - float(AU['map50_95']), 3)} (vượt ngưỡng hòa); AP@0.5 lớp Bird giảm từ {vn(A['ap50_Bird'])} xuống {vn(AU['ap50_Bird'])} và Airplane từ {vn(A['ap50_Airplane'])} xuống {vn(AU['ap50_Airplane'])}. Thay đổi này không được giữ.", False)])
        c.rich([("RT-DETR-l không hợp lệ. ", True), (f"Loss thành NaN ở epoch 3 (cuối giai đoạn warmup, amp bật); từ đó mAP trên val bằng 0 và checkpoint \"tốt nhất\" là epoch {RT['best_epoch']}, gần như vẫn là trọng số COCO. Số trong Bảng {R('t_cmp')} không phản ánh năng lực của RT-DETR. Mô hình không được huấn luyện lại để chọn vì đã vượt giới hạn tốc độ; nếu cần cho phần so sánh, chạy lại với amp tắt, AdamW và lr0 = 10⁻⁴, ghi vào giao thức.", False)])
        c.rich([("Val nhiễu, chênh lệch nhỏ không đáng tin. ", True), ("mAP@0.5:0.95 trên val dao động giữa các epoch với độ lệch chuẩn 0,02–0,04, và \"epoch tốt nhất\" là giá trị lớn nhất của một đường cong nhiễu. Vì vậy chênh lệch dưới khoảng 0,02 giữa các mô hình chưa nên coi là khác biệt thật; cần nhiều seed hoặc bootstrap theo video.", False)])
        c.rich([("Ưu tiên cải thiện dữ liệu trước khi thử mô hình lớn hơn. ", True), ("Luật 4 của giao thức được kích hoạt: AP@0.5:0.95 lớp Drone của mọi cấu hình chỉ 0,23–0,28 và recall hộp nhỏ không cải thiện rõ so với baseline A. Tuần 7 ưu tiên: quyết định chiều lệch nhãn bằng ADR mới, sửa video nhãn lỗi sau khi thống nhất tiêu chí review, đo độ biến thiên độ rộng hộp nhãn, và bổ sung ảnh nền trống / hard negative.", False)])
        # --- W5
        c.heading3("5.4.3 Lỗi liên kết của tracker (tuần 5)")
        b5, b3 = tc("tracker_bytetrack_e1"), tc("tracker_bytetrack_e1", "0.3")
        pb = next(p for p in TG["pairs"] if p["b"]["dir"].endswith("tracker_bytetrack_e1"))
        ps = next(p for p in TG["pairs"] if p["b"]["dir"].endswith("tracker_botsort_e1"))
        ov = pb["b"]["overlapping_by_video"]
        pvb = {r["video_id"]: r for r in PV12B if r["tracker"] == "tracker_bytetrack_e1" and r["iou_thr"] == "0.5"}
        heavy = [v for v, x in ov.items() if x["frames"] >= 30]
        sw_all = sum(int(r["id_switches"]) for r in pvb.values()); sw_heavy = sum(int(pvb[v]["id_switches"]) for v in heavy)
        top = sorted(pvb.values(), key=lambda r: -int(r["id_switches"]))[:4]
        nm = [r["video_id"] for r in pvb.values() if r["n_ids_on_target"] == "0"]
        g = pb["b"]["same_id_gaps"]; gs = ps["b"]["same_id_gaps"]
        c.para("Phân tích dưới đây dùng track log của ByteTrack-e1 (run 12b) và thống kê tạo bằng scripts/reporting/track_gap_stats.py (results/W05/track_gaps.json). Các nguyên nhân dưới đây được suy ra từ số liệu; sau đó Lê Ngọc An đối chiếu track log với video ở Issue #61 (docs/w5/tracking_error_review.md) và xác nhận nguyên nhân track trùng ở hai video nhiều ID switch nhất: V_DRONE_080 (ID 1/2 và 1/19 cùng bám một drone) và V_AIRPLANE_047 (ID 2/3 lồng nhau trên cùng một máy bay).")
        c.rich([("Nhiều lần đứt track là do cách đo, không phải tracker mất vật. ", True), (f"Hạ ngưỡng khớp từ IoU 0,5 xuống 0,3 làm số lần đứt track giảm từ {b5['fragments']} xuống {b3['fragments']} và track recall tăng từ {vn(b5['track_recall_pooled'])} lên {vn(b3['track_recall_pooled'])} (Bảng {R('t_track')}). Hộp nhãn rộng hơn vật khoảng ba lần (mục 3.2.3), nên IoU giữa hộp track và hộp nhãn dao động quanh 0,5.", False)])
        c.rich([("ID switch tập trung ở video có track trùng. ", True), (f"{len(heavy)} video có ít nhất 30 frame chứa hai track chồng nhau (IoU ≥ {vn(pb['b']['dup_iou'], 1)}) chiếm {sw_heavy}/{sw_all} ID switch. Bốn video nhiều ID switch nhất là " + ", ".join(f"{r['video_id']} ({r['id_switches']})" for r in top) + f". Ví dụ V_AIRPLANE_047 có {pvb['V_AIRPLANE_047']['id_switches']} ID switch nhưng chỉ {pvb['V_AIRPLANE_047']['n_ids_on_target']} ID khớp mục tiêu; {ov['V_AIRPLANE_047']['frames']}/{ov['V_AIRPLANE_047']['frames_with_tracks']} frame có hai track chồng nhau, IoU trung vị {vn(ov['V_AIRPLANE_047']['median_pair_iou'], 2)}, thấp hơn ngưỡng NMS 0,7. Khi có hai track gần trùng, phép ghép \"IoU lớn nhất\" chuyển qua lại giữa hai track và mỗi lần chuyển bị tính là một ID switch. Track trùng cần được xử lý trước khi dùng track để cảnh báo (tuần 6).", False)])
        c.rich([("Tăng track_buffer gần như không có tác dụng. ", True), (f"Track log của cấu hình e1 trùng từng byte với cấu hình mặc định ở {pb['identical']}/{pb['files']} video với ByteTrack và {ps['identical']}/{ps['files']} video với BoT-SORT. Lý do là không có ID nào mất quá 30 frame rồi quay lại (ByteTrack: {g.get('1-5', 0)} khoảng mất 1–5 frame, {g.get('6-30', 0)} khoảng 6–30 frame; BoT-SORT-e1 có {gs.get('31-45', 0)} khoảng 31–45 frame). Với confidence 0,1, detector gần như luôn có hộp, nên ID switch trên tập này không đến từ mất phát hiện dài.", False)])
        c.rich([("Video detector bỏ sót hoàn toàn. ", True), (f"{', '.join(nm)} không có frame nào khớp mục tiêu; đây cũng là video có recall 0/33 trong phân tích baseline A (mục 5.4.1), nên lỗi nằm ở detector, không ở tracker.", False)])
        c.para("Hệ quả đã áp dụng ở tuần 6: không chỉnh NMS hay tracker; track trùng được xử lý ở tầng cảnh báo bằng luật xác nhận nhiều frame và nối sự kiện theo độ chồng hộp (mục 4.3), đúng đề xuất persistence của #61. Thử NMS không phân lớp hoặc ngưỡng NMS thấp hơn cần một giao thức đặt trước; việc này đã làm ở tuần 7 (ADR-0012, mục 5.3.7).")
        # --- W6
        c.heading3("5.4.4 Lỗi cảnh báo (tuần 6)")
        fa = [r for r in ALOG if r["roi"] == "center_hex" and r["point"] == "center" and r["rule"] == "R0" and r["matched"] == "False"]
        fa_nd = [r for r in fa if r["class_name"] != "Drone"]
        c.para(f"Lê Ngọc An xem lại từng cảnh báo sai trên video gốc và nhãn (Issue #78, docs/w6/alert_error_review.md); Quang kiểm lại các số đếm bằng script. Kết quả không dùng để đổi ngưỡng đã khóa.")
        c.rich([("Mọi cảnh báo sai của R0 trên video không Drone là nhầm lớp trên vật thể có nhãn. ", True), (f"{len(fa_nd)} cảnh báo sai nằm ở " + ", ".join(sorted({r['video_id'] for r in fa_nd})) + ". Ở mỗi cửa sổ, hộp Drone nằm trên đúng máy bay hoặc trực thăng đã gán nhãn; trong 120 frame có detection Drone ở các cửa sổ này, 104 frame có detection lớp khác chồng IoU ≥ 0,5 trên cùng vị trí. Nguyên nhân là NMS của Ultralytics chạy riêng từng lớp nên giữ cả hộp Drone lẫn hộp Airplane/Helicopter. R1 lọc được vì lớp xuất hiện nhiều nhất của track là lớp đúng.", False)])
        c.rich([("Một cảnh báo sai trên video Drone là FP trên nền trời. ", True), ("V_DRONE_080 frame 0: một hộp Drone (confidence 0,51) trong ROI nằm trên vùng trời trống, tách khỏi drone thật ở ngoài ROI. R1 không cảnh báo vì hộp này không được xác nhận qua nhiều frame.", False)])
        c.rich([("Hai cảnh báo lặp của R1 do đổi ID. ", True), ("V_DRONE_078 (track 6 → 13) và V_DRONE_096 (track 6 → 22): track mới không chồng hộp đủ hoặc xuất hiện quá thời gian nối với cảnh báo cũ, nên mở cảnh báo mới cho cùng sự kiện. Đây không phải sự kiện bị bỏ sót, nhưng làm precision một-một giảm còn " + vn(R1['event_precision_1to1']) + ".", False)])
        c.rich([("Hai cơ chế hộp trùng cần xử lý khác nhau. ", True), ("Cảnh báo sai của R0 đến từ hộp Drone khác lớp chồng lên vật thể lớp khác (cần NMS không phân lớp hoặc ưu tiên lớp ở tầng detector), còn ID switch của tracker đến từ hộp cùng lớp chồng nhau (cần ngưỡng NMS IoU thấp hơn). Hai thay đổi này được thử riêng ở tuần 7, mỗi lần một yếu tố, với luật đặt trước (mục 5.3.7).", False)])
        c.heading3("5.4.5 Ảnh val không nhãn (tuần 6)")
        cm = {k: sum(r["conclusion"] == k for r in MR) for k in {r["conclusion"] for r in MR}}
        b41 = [r for r in MR if r["video_id"] == "V_BIRD_041" and r.get("n_pred_total")]
        S = lambda k: sum(int(r[k]) for r in b41)
        c.para(f"Mục 5.4.1 ghi 38/40 ảnh val không nhãn có dự đoán ở ngưỡng 0,25. Tuần 6 dựng lại danh sách 40 ảnh từ bằng chứng run 14, đối chiếu với dự đoán của run 13 (scripts/reporting/val_negative_frames.py; khớp {VNS['negative_frames']}/{VNS['with_det']}), xuất ảnh gốc qua Kaggle run 16, và Lê Ngọc An xem bằng mắt từng ảnh (results/W06/val_negative_frames/manual_review_classification.csv).")
        c.bullets([
            f"Cả {cm.get('vat_that_thieu_nhan', 0)}/40 ảnh có vật thể thật nhưng nhãn rỗng, kể cả 2 ảnh không có dự đoán (ở đó mô hình bỏ sót drone).",
            "20 ảnh là frame 0 của các video dư một mục nhãn (17 Drone, 3 Bird); ở 18 ảnh có dự đoán, hộp dự đoán chồng hộp nhãn của frame 1 (IoU trung vị khoảng 0,73). Dù chiều lệch nhãn là offset 0 hay offset 1 (mục 3.2.3), frame 0 của các video này không phải frame không có vật thể.",
            f"20 ảnh là V_BIRD_041 từ frame 110 tới 300, sau khi nhãn dừng ở frame 107: có hai con chim thật suốt chuỗi ({S('n_visible_objects')} vật thể-frame). Trong {S('n_pred_total')} hộp dự đoán, {S('n_pred_on_object')} ghép một-một với chim, {S('n_pred_duplicate')} hộp trùng vật và {S('n_objects_missed')} vật thể-frame bị bỏ sót; {S('n_class_correct')} hộp đúng lớp Bird, {S('n_class_wrong')} hộp nhầm thành Airplane.",
            "FP trên nền trời trống duy nhất là hộp Drone thừa ở V_DRONE_080 frame 0 (mục 5.4.4)."])
        c.para(f"Hệ quả: Svanström không có ảnh nền trời trống đáng tin để đo FP nền, nên cần tập âm tính ngoài (mục 3.2.6). Precision lớp Bird trên val (0,548 ở ngưỡng 0,25, run 13) có thể bị kéo xuống chủ yếu bởi V_BIRD_041: 36/47 FP lớp Bird nằm ở các frame sau khi nhãn dừng. Tuần 7 tính lại: bỏ 40 ảnh này thì precision lớp Bird ở ngưỡng 0,25 là {vn(VS['V0']['detection']['per_class']['Bird']['tp'] / (VS['V0']['detection']['per_class']['Bird']['tp'] + VS['V0']['detection']['per_class']['Bird']['fp']))} (mục 5.4.6). 123 ảnh không nhãn của tập train có thể cùng loại lỗi và đang dạy mô hình rằng \"không có vật thể\" trên ảnh có vật thể; việc xử lý cần một giao thức riêng, tách khỏi thí nghiệm hard negative, và chưa làm ở tuần 7 (ADR-0013).")

    # ======================================================================== 3.1 (Quang, tuần 7)
    def s31(c):
        c.para("Yêu cầu được lấy từ Thuyết minh mục 6.3 (phạm vi), mục 9 (kiến trúc, chức năng người dùng, yêu cầu phi chức năng), mục 12–13 (đánh giá và kiểm thử) và đặc tả MVP tuần 1 (docs/w1/mvp_specification.md). Mỗi yêu cầu có mã để truy tới phép kiểm và minh chứng. Cột trạng thái ghi tình trạng tại đợt tuần 10 theo minh chứng đã có, không phải cam kết.")
        c.para("Hệ thống có hai vai trò người dùng (Thuyết minh mục 9.2). Người quan sát xem video, lớp đối tượng, độ tin cậy và trạng thái, mở sự kiện để xem bằng chứng, xác nhận hoặc báo sai. Quản trị nguyên mẫu thêm nguồn video, cập nhật vùng, ngưỡng, phiên bản mô hình và thời hạn lưu; mọi thay đổi cấu hình được ghi nhật ký.")
        c.heading3("3.1.1 Yêu cầu chức năng")
        c.table("Yêu cầu chức năng, phép kiểm và trạng thái tại đợt tuần 14.", ["Mã", "Yêu cầu", "Phép kiểm", "Trạng thái (minh chứng)"],
                [["FR1", "Tiếp nhận tệp video (camera thử nghiệm là mở rộng); gắn thời gian nguồn cho từng frame; báo trạng thái nguồn", "Số frame giải mã khớp kiểm kê dữ liệu; fps ghi theo video", "Có cho tệp video trong job Kaggle (run 12, 14; meta.csv); camera chưa làm"],
                 ["FR2", "Phát hiện và phân loại Drone, Bird, Airplane, Helicopter: hộp, lớp, confidence, thời gian xử lý", "mAP@0.5, mAP@0.5:0.95, P/R/F1 theo lớp và cỡ hộp", f"Có: YOLO11n chọn trên val (mục 5.3.3); test 32 video: mAP@0.5 {vn(TM10['point']['mAP50'])}, mAP@0.5:0.95 {vn(TM10['point']['mAP50_95'])} (mục 5.3.11)"],
                 ["FR3", "Theo dõi: track ID, quỹ đạo trên ảnh 2D, trạng thái track", "ID switch / 1000 frame GT dẫn xuất, độ phủ ID chính", f"Có: ByteTrack-e1 trên val (mục 5.3.4–5.3.8) và test (track recall gộp {vn(TM10['point']['track_recall_pooled'])}, mục 5.3.11)"],
                 ["FR4", "Vùng giám sát là đa giác trên ảnh, cấu hình được", "Kiểm thử hình học điểm trong đa giác, điểm sát biên", "Có: configs/roi_w6.yaml, 3 vùng mô phỏng; tests/test_alert.py"],
                 ["FR5", "Cảnh báo có xác nhận theo thời gian; loại vào vùng hoặc xuất hiện trong vùng; thời điểm bắt đầu, kết thúc, track tham gia", "Event recall, cảnh báo sai trên video không Drone, cảnh báo sai/giờ", "Có offline: luật R1 (mục 4.3, 5.3.6)"],
                 ["FR6", "Lưu sự kiện, bằng chứng (ảnh hoặc đoạn video), cấu hình và phiên bản mô hình để tra cứu, xuất", "Ghi và truy vấn lại cùng sự kiện", "Có ở chế độ phát lại: kho sự kiện SQLite gắn run, commit, model_version, cấu hình và SHA-256 (mục 4.2, 5.2); bằng chứng ảnh/đoạn video của từng sự kiện chưa làm"],
                 ["FR7", "Giao diện người quan sát: xem luồng, mở sự kiện, xác nhận hoặc báo sai", "Kiểm thử chức năng theo kịch bản", "Có ở chế độ phát lại: dashboard, review chỉ thêm (mục 5.2; E2E-13 PASS); chưa có luồng trực tiếp"],
                 ["FR8", "Quản trị: thêm nguồn video, sửa vùng, ngưỡng, phiên bản mô hình; ghi nhật ký thay đổi", "Kiểm thử phân quyền, nhật ký", "Một phần: nhật ký thay đổi cấu hình giữa các run (config_audit); chưa có giao diện quản trị, phân quyền (tuần 9)"],
                 ["FR9", "Bộ đánh giá tái lập: chạy lại cùng dữ liệu, cùng cấu hình cho cùng số liệu", "Chạy lại và đối chiếu", "Có theo từng tuần (Evidence/W0X); tuần 7 tái tạo run 14 offline ở 37/38 video; tuần 8 đánh giá run 17 ngoài Kaggle khớp số của Kaggle; tuần 10 tính lại toàn bộ số đo test ngoài Kaggle, sai khác ≤ 10⁻⁶ (mục 5.3.11); tuần 11 tính lại benchmark, độ bền và OOD ngoài Kaggle, khớp kết quả Kaggle (Evidence/W11)"]],
                [1.2, 5.4, 4.4, 5.2], size=8, key="t_fr")
        c.heading3("3.1.2 Yêu cầu phi chức năng")
        c.table("Yêu cầu phi chức năng và trạng thái tại đợt tuần 14.", ["Mã", "Yêu cầu (nguồn)", "Trạng thái"],
                [["NFR1", "Thời gian thực: ≥ 15 FPS toàn pipeline, độ trễ p95 ≤ 500 ms, đo ≥ 3 lần trên GPU công bố (Thuyết minh 12, ADR-0005)", f"Đạt trên val (tuần 9, mục 5.3.9): cấu hình {CHOICE} {vn(BS['timing'][CHOICE]['fps_median'], 1)} FPS, p95 {vn(BS['timing'][CHOICE]['p95_total_median'], 1)} ms, trung vị 3 lần trên Tesla T4; chạy liên tục 60 phút không lỗi, RSS phút 60 / phút 10 = {vn(BS['stability']['rss_ratio'], 3)}. Trên CPU không đạt ({vn(BS['timing']['CPU']['fps_median'], 1)} FPS). Đạt trên test với cấu hình đã khóa (tuần 11, mục 5.3.12): {vn(BS11['timing']['fps_median'], 1)} FPS, p95 {vn(BS11['timing']['p95_total_median'], 1)} ms; chạy 60 phút, RSS phút 60 / phút 10 = {vn(BS11['stability']['rss_ratio'], 4)}"],
                 ["NFR2", "Chất lượng phát hiện trên test: P, R lớp UAV ≥ 0,85; mAP@0.5 ≥ 0,80 (Bảng " + R('t_targets') + ")", f"Một phần (test, tuần 10, mục 5.3.11): mAP@0.5 lớp Drone {vn(TM10['point']['AP50_Drone'])} và recall {vn(TM10['point']['Drone_R'])} đạt; precision {vn(TM10['point']['Drone_P'])} < 0,85 không đạt"],
                 ["NFR3", "Cảnh báo: giảm ≥ 30% cảnh báo giả so với chỉ dùng detector, event recall giảm ≤ 5 điểm %, đo trên ≥ 2 giờ video không UAV", f"Một phần. Năm nguồn âm tính, {vn(NE10['total_with_airbirds_run23']['minutes'], 1)} phút (tuần 10, mục 5.4.9): R1 giảm {vn(100 * (1 - NE10['total_with_airbirds_run23']['R1']['false_alerts'] / NE10['total_with_airbirds_run23']['R0']['false_alerts']), 0)}% cảnh báo sai so với R0 (đạt ≥ 30%); event recall R1 trên test {TM10['alerts']['R1']['detected']}/{TM10['alerts']['events']} bằng R0 (đạt). Tần suất tuyệt đối còn {vn(NE10['total_with_airbirds_run23']['R1']['per_hour'], 1)} cảnh báo sai/giờ, quá cao để vận hành"],
                 ["NFR4", "Tái lập và truy vết: mỗi kết quả gắn phiên bản mô hình, commit, SHA-256 dữ liệu và weights; xử lý tất định (Thuyết minh 9.3, 12)", "Có: env.json, stage_status.json, manifest Evidence"],
                 ["NFR5", "Hiển thị trung thực: báo mất tín hiệu và kết quả quá hạn, không dùng frame cũ (Thuyết minh 9.3)", "Có ở dashboard: quá 1 giây không có kết quả thì báo quá hạn, xóa lớp vẽ và dừng video (E2E-09 PASS; kiểm thử Playwright)"],
                 ["NFR6", "Bảo mật, riêng tư: tách quyền xem và quyền sửa cấu hình, mật khẩu dạng băm, không đặt mật khẩu camera trong mã, chỉ nhận nguồn do quản trị cấu hình, dữ liệu lưu cục bộ và có thời hạn xóa (Thuyết minh 9.2, 9.3)", "Một phần (tuần 9, mục 4.4): API chỉ nghe 127.0.0.1, media chỉ theo ID trong bundle, dữ liệu hiển thị dạng chữ, bảng sự kiện chỉ thêm; chưa có tài khoản và phân quyền, không triển khai qua mạng dùng chung"],
                 ["NFR7", "Giới hạn an toàn: chỉ hỗ trợ quan sát; không can thiệp UAV, không quyết định điều hành bay, không nhận diện cá nhân (Thuyết minh 6.3)", "Ràng buộc thiết kế, áp dụng xuyên suốt"],
                 ["NFR8", "Giấy phép dữ liệu: kiểm giấy phép trước khi tải; video và weights không đưa vào Git", "Có: data/manifests/license_matrix.csv, license_evidence/, ADR-0011, ADR-0013, ADR-0014"]],
                [1.3, 9.4, 5.5], size=8, key="t_nfr")
        c.heading3("3.1.3 Tình huống kiểm thử bắt buộc")
        c.para(f"Thuyết minh mục 13.3 liệt kê mười hai tình huống kiểm thử, gồm cả các trường hợp không được phép tạo cảnh báo. Tới tuần 7, các tình huống thuộc lõi phát hiện – theo dõi – cảnh báo đã được kiểm bằng ca kiểm thử trên dữ liệu tổng hợp (tests/test_alert.py) hoặc trên video val. Tuần 8, Lê Ngọc An viết 13 kịch bản kiểm thử đầu-cuối trước khi chạy (docs/w8/e2e_test_cases.md) và chạy trên dashboard; kết quả ở Bảng {R('t_e2e')} (mục 5.2).")
        c.bullets([
            "Đã kiểm: UAV vào và ra vùng, chim và máy bay trong vùng không tạo cảnh báo, đối tượng rất nhỏ, che khuất ngắn, hai đối tượng đồng thời, cảnh báo sát biên đa giác, video kết thúc và kết quả quá hạn, phát lại trên dữ liệu val thật.",
            "Chưa kiểm được ở chế độ phát lại (tuần 9 trở đi): camera mất kết nối, FPS đầu vào vượt năng lực xử lý, đổi cấu hình giữa phiên, truy cập trái vai trò."])

    # ======================================================================== 3.3, 3.4 (bản nháp của An, tuần 7)
    def chapter3(c, text, sec):
        lines, i, sub = text.splitlines(), 0, 0
        while i < len(lines):
            raw = lines[i].strip(); s = raw.replace("`", "")
            if not s or s.startswith("<!--"):
                i += 1; continue
            if s.startswith("### "):
                sub += 1; c.heading3(f"{sec}.{sub} {s[4:].strip()}"); i += 1; continue
            if raw.startswith("```mermaid"):
                j = next(k for k in range(i + 1, len(lines)) if lines[k].strip() == "```")
                cap = next(lines[k] for k in range(j + 1, len(lines)) if lines[k].strip().startswith("**Hình"))
                cap = re.sub(r"^\*\*Hình [\d.]+\.?\*\*\s*", "", cap.strip())
                c.image(a.fig_w7 / "fig_w7_pipeline.png", 15.5, cap + " (Lê Ngọc An; vẽ lại từ sơ đồ Mermaid của bản nháp).", "f_pipeline")
                i = j + 1; continue
            if s.startswith("**Hình"):
                i += 1; continue
            if s.startswith("|"):
                rows = []
                while i < len(lines) and lines[i].strip().startswith("|"):
                    cells = [x.strip().replace("`", "") for x in lines[i].strip().strip("|").split("|")]
                    if not all(re.fullmatch(r"-+", x) for x in cells):
                        rows.append(cells)
                    i += 1
                c.table("Độ đo theo thành phần hệ thống (Lê Ngọc An tổng hợp).", rows[0], rows[1:], [3.0, 13.2], size=8.5, key="t_metrics")
                continue
            c.md(s); i += 1

    def s33(c):
        c.para("Bản nháp của Lê Ngọc An (Issue #100, PR #107). Khi tích hợp, Quang chỉ sửa ba câu ghi ADR-0012 \"đang Proposed\" vì ADR này đã được chấp nhận trước khi chạy V1 và V2.", italic=True)
        chapter3(c, S33, "3.3")

    def s34(c):
        chapter3(c, S34, "3.4")

    # ======================================================================== 5.3.7 (tuần 7)
    def s537(c):
        c.heading3("5.3.7 Hậu xử lý detection trước tracker (tuần 7)")
        tr = REPRO["track_logs"]
        c.para(f"Mục 5.3.5 và 5.4.4 cho thấy hai cơ chế hộp trùng: hộp cùng lớp chồng nhau làm tăng ID switch, hộp Drone khác lớp chồng lên máy bay hoặc trực thăng gây cảnh báo sai của R0. Tuần 7 thử hai biến thể hậu xử lý, mỗi biến thể đổi một yếu tố (ADR-0012, mục 3.3–3.4): V1 là NMS không phân lớp IoU 0,5, V2 là NMS cùng lớp IoU 0,5, so với V0 là detection hiện tại. Thí nghiệm không giải mã lại video: ByteTrack-e1 chạy offline trên detection đã lưu của run 14 (scripts/tracking/offline_track.py). Trước khi viết luật, nhóm kiểm cổng tái tạo: track log offline trùng run 14 ở {tr['videos_identical']}/{tr['videos']} video ({vn(100 * tr['row_match_rate'], 2)}% dòng; video lệch do detection lưu được làm tròn hai chữ số), cảnh báo R0/R1 và P/R mức ảnh giống hệt (repro_check.json). Mốc so sánh vì vậy là V0 offline. Luật chọn được viết trước và An duyệt trước khi chạy V1, V2 (PR #105); script từ chối chạy nếu ADR chưa được chấp nhận.")
        rows = []
        for t, lab in (("V0", "V0: hiện tại"), ("V1", "V1: không phân lớp 0,5"), ("V2", "V2: cùng lớp 0,5")):
            v = VS[t]; tk = v["tracking"]["all"]; dr = v["detection"]["per_class"]["Drone"]
            r0, r1 = v["alerts"]["center_hex|center|R0"], v["alerts"]["center_hex|center|R1"]
            rows.append([lab, f"{v['dets_kept']:,}".replace(",", "."), vn(tk["idsw_per_1000_gt_frames"], 2), vn(tk["track_recall_pooled"]),
                         f"{tk['videos_single_id']}/{tk['videos']}", tk["false_tracks"], vn(dr["tp"] / dr["gt"]), vn(dr["tp"] / (dr["tp"] + dr["fp"])),
                         f"{r1['detected']}/{r1['events']}", r1["false_alerts_nondrone"], r0["false_alerts_nondrone"]])
        c.table("Ba biến thể hậu xử lý trên 38 video val (results/W07/postproc/, tạo bằng scripts/experiments/w7_postproc.py).",
                ["Biến thể", "Detection giữ lại", "ID switch / 1000 frame GT", "Track recall", "Video chỉ 1 ID", "Track giả", "Recall Drone", "Precision Drone", "R1: sự kiện", "R1: sai, video không Drone", "R0: sai, video không Drone"],
                rows, [2.4, 1.5, 1.5, 1.3, 1.3, 1.1, 1.3, 1.4, 1.3, 1.5, 1.5], size=7.5, key="t_postproc",
                note=f"Recall và precision Drone đo trên ảnh val ở confidence 0,25, bỏ 40 ảnh lỗi nhãn (mục 5.4.5). Detection đầu vào: {VS['V0']['dets_in']:,} hộp có confidence ≥ 0,1 sau NMS cùng lớp IoU 0,7 của run 14.".replace(",", "."))
        c.image(a.fig_w7 / "fig_w7_postproc.png", 15.5, "ID switch trên 1000 frame GT theo lớp của ba biến thể hậu xử lý (V*/summary.json).", "f_postproc")
        cd = PPS["decision"]["candidates"]; a1, a2 = cd["agnostic_nms"], cd["nms_iou"]
        c.para(f"Áp dụng luật (Bảng {R('t_postproc')}, postproc_summary.json): cả hai biến thể giữ nguyên recall Drone, không mất sự kiện nào của R1 và không tăng cảnh báo sai của R1; ID switch giảm {vn(100 * a1['idsw_reduction'], 1)}% (V1) và {vn(100 * a2['idsw_reduction'], 1)}% (V2), đều vượt ngưỡng 20%, nên cả hai đạt. Hai mức giảm chênh {vn(100 * (a1['idsw_reduction'] - a2['idsw_reduction']), 1)} điểm %, dưới 5 điểm, nên luật chọn biến thể bỏ ít detection hơn: V2 (bỏ {vn(100 * a2['dets_removed_frac'], 1)}% so với {vn(100 * a1['dets_removed_frac'], 1)}% của V1). Không biến thể nào giảm được cảnh báo sai của R0; V1 còn tăng một cảnh báo. Hộp Drone trên máy bay chủ yếu là nhầm lớp chứ không phải hộp trùng (mục 5.4.6), nên NMS không loại được; việc chặn các cảnh báo này vẫn do xác nhận theo thời gian của R1.")
        e = EXP["variants"]["V2_nms_iou"]; ib = e["idsw_by_video"]; rd = e["removed_detections"]
        c.para(f"Mức giảm gần 90% được kiểm thêm trước khi tin. Theo video, V2 giảm ID switch ở {ib['better']}/38 video, không video nào tăng (Hình {R('f_idsw_video')}); bỏ video đóng góp nhiều nhất ({e['idsw_without_top1']['dropped'][0]}) thì vẫn giảm {vn(100 * e['idsw_without_top1']['reduction'], 1)}%. Mức giảm không đến từ việc mất ghép: track recall gộp chỉ đổi từ {vn(VS['V0']['tracking']['all']['track_recall_pooled'])} sang {vn(VS['V2']['tracking']['all']['track_recall_pooled'])}. Cơ chế phù hợp với số liệu: V2 bỏ {rd['removed']:,} hộp, trong đó {rd['removed_conf_ge_0.25']:,} hộp có confidence ≥ 0,25, đúng ngưỡng mở track mới của ByteTrack-e1; mỗi hộp trùng như vậy có thể sinh một track song song mà phép ghép với GT nhảy qua lại.".replace(",", "."))
        c.image(a.fig_w7 / "fig_w7_idsw_by_video.png", 15.5, "ID switch theo video của V0 và V2, các video có ID switch ở V0 (per_video_tracking.csv).", "f_idsw_video")
        c.para("Giới hạn: hậu xử lý chạy sau NMS 0,7 đã có trong detection lưu sẵn, nên chưa tương đương với việc đặt NMS 0,5 trong detector. Theo ADR-0012 mục 5, lần chạy Kaggle đầu tiên của tuần 8 phải đo lại V2 trên video thật; nếu kết quả ngược chiều số offline thì giữ V0. Kết quả đo lại ở mục 5.3.8: cùng chiều, V2 được áp dụng. Số liệu chỉ trên 38 video val; test vẫn khóa.")

    # ======================================================================== 5.4.6 (tuần 7)
    def s546(c):
        c.heading3("5.4.6 Phân tích nhầm lẫn và hard negative trên val (tuần 7)")
        cf = CA["confusion"]; nd = CA["nen_to_drone_categories"]; gd = CA["non_drone_gt_predicted_as_drone"]
        bird = VS["V0"]["detection"]["per_class"]["Bird"]; bp = REPRO["detection_conf025_all_images"]["Bird"]
        c.para(f"Lê Ngọc An phân tích nhầm lẫn của V0 trên {CA['images']:,} ảnh val (bỏ {CA['ignored_images']} ảnh lỗi nhãn) ở confidence 0,25 (Issue #98, docs/w7/confusion_analysis.md). Luật phân loại dự đoán sai được commit trước khi đếm; script tính lại từ dự đoán của run 13 và từ chối xuất kết quả nếu không khớp tổng hợp của V0 (scripts/reporting/w7_confusion_analysis.py; Quang chạy lại, khớp). Ma trận ở Hình {R('f_confusion')} ghép tham lam theo confidence, không phân lớp, IoU ≥ 0,5.".replace(",", "."))
        c.image(a.fig_w7 / "fig_w7_confusion.png", 12.5, "Ma trận nhầm của V0 trên val, confidence 0,25 (results/W07/confusion_analysis.json).", "f_confusion")
        nd_dup, nd_mis = nd.get("duplicate", {}).get("count", 0), nd.get("mislocalized", {}).get("count", 0)
        nd_bg = nd.get("background", {}).get("count", 0)
        c.rich([("Dự đoán Drone không khớp nhãn nào chủ yếu là lỗi định vị. ", True), (f"{cf['nen->Drone']} dự đoán Drone không ghép được với hộp nhãn nào gồm {nd_dup} hộp trùng một dự đoán đúng, {nd_mis} hộp lệch vị trí (IoU với nhãn 0,1–0,5) và {nd_bg} hộp trên nền trời. Hộp lệch vị trí nằm gần hết ở video Drone: mô hình thấy drone nhưng hộp không khớp đủ, nên một lỗi vừa là dự đoán sai vừa là một lần bỏ sót. Đây không phải hard negative; hướng xử lý là chất lượng định vị cho vật thể nhỏ (độ phân giải, xử lý theo ô ảnh, câu hỏi Q1), không phải thêm ảnh âm tính.", False)])
        c.rich([("Nhầm lớp sang Drone ít và tập trung. ", True), (f"Airplane → Drone {gd['Airplane']['count']} hộp ({', '.join(f'{k} {v}' for k, v in gd['Airplane']['videos'].items())}), Helicopter → Drone {gd['Helicopter']['count']}, Bird → Drone {gd['Bird']['count']}. Đây là các vật thể khó thật sự của val và khớp với nguồn cảnh báo sai của R0 (mục 5.4.4).", False)])
        c.rich([("Precision lớp Bird bị kéo xuống bởi lỗi nhãn. ", True), (f"Bỏ 40 ảnh lỗi nhãn, P/R lớp Bird ở confidence 0,25 là {vn(bird['tp'] / (bird['tp'] + bird['fp']))}/{vn(bird['tp'] / bird['gt'])}; giữ cả 40 ảnh là {vn(bp['P'][1])}/{vn(bp['R'][1])}. Recall không đổi vì các ảnh này không có hộp nhãn.", False)])
        dup = EXP["duplicates_on_same_val_frames"]; vp, iv = dup["video_predict"], dup["image_val"]
        c.para("Phân tích thăm dò của Quang sau khi xem kết quả mục 5.3.7 (results/W07/postproc/exploratory.json; không đổi quyết định):")
        c.bullets([
            f"Trên cùng {dup['frames']:,} frame val, ở confidence ≥ 0,25, detection của run 14 (model.predict trên video) có {vp['dup_same_class_iou_0.5_0.7']}/{vp['boxes']:,} hộp trùng cùng lớp với IoU 0,5–0,7 ({vn(100 * vp['dup_rate'], 1)}%), trong khi dự đoán ảnh val của run 13 (model.val) chỉ có {iv['dup_same_class_iou_0.5_0.7']}/{iv['boxes']:,} ({vn(100 * iv['dup_rate'], 1)}%). Vì vậy P/R mức ảnh gần như không thấy vấn đề mà tracker gặp. Nguyên nhân chưa xác minh (chế độ suy luận hoặc đầu vào giải mã từ video so với ảnh JPG); tuần 8 kiểm trên Kaggle, kết quả ở mục 5.4.7.".replace(",", "."),
            f"Track recall giảm ở {sum(r['delta'] < 0 for r in EXP['variants']['V2_nms_iou']['track_recall_changes_gt_0.01'])} video và tăng ở {sum(r['delta'] > 0 for r in EXP['variants']['V2_nms_iou']['track_recall_changes_gt_0.01'])} video khi thêm NMS 0,5 (thay đổi trên 0,01), giảm mạnh nhất " + ", ".join(f"{r['video_id']} ({vn(r['delta'], 2)})" for r in sorted(EXP['variants']['V2_nms_iou']['track_recall_changes_gt_0.01'], key=lambda r: r['delta'])[:2]) + "; IoU trung bình của hộp đã ghép cũng giảm. Giả thuyết: khi hai hộp chồng nhau, NMS giữ hộp confidence cao hơn nhưng lệch nhãn nhiều hơn, cùng cơ chế với nhóm hộp lệch vị trí ở trên. Lần chọn sau nên thêm điều kiện về track recall, ghi vào giao thức trước khi chạy.",
            "Đối chiếu với kế hoạch ở mục 5.4.2: tuần 7 đã làm thí nghiệm hậu xử lý và phân tích nhầm lẫn; ADR chiều lệch nhãn, sửa video nhãn lỗi và bổ sung ảnh nền trống chưa làm. Tập âm tính dời sang tuần 9 (ADR-0013, ADR-0014)."])


    # ======================================================================== 4.1, 4.2 (bản nháp của An, tuần 8)
    FIG4 = iter([("fig_w8_arch.png", 9.0, "f_arch"), ("fig_w8_deploy.png", 15.5, "f_deploy"),
                 ("fig_w8_erd.png", 15.5, "f_erd"), ("fig_w8_sequence.png", 15.5, "f_sequence")])
    TCAP4 = iter([("Lược đồ kho sự kiện SQLite của bundle (Lê Ngọc An; cập nhật theo cài đặt e1store.py).", [2.4, 6.6, 7.2], "t_schema"),
                  ("Hợp đồng API REST và WebSocket (Lê Ngọc An; OpenAPI ở docs/w8/openapi_w8.json).", [4.6, 11.6], "t_api")])

    def chapter4(c, text, sec):
        lines, i, sub = text.splitlines(), 0, 0
        while i < len(lines):
            raw = lines[i].strip(); s_ = raw.replace("`", "")
            if not s_ or s_.startswith("<!--"):
                i += 1; continue
            if s_.startswith("### "):
                sub += 1; c.heading3(f"{sec}.{sub} {s_[4:].strip()}"); i += 1; continue
            if raw.startswith("```mermaid"):
                j = next(k for k in range(i + 1, len(lines)) if lines[k].strip() == "```")
                cap = next(lines[k] for k in range(j + 1, len(lines)) if lines[k].strip().startswith("**Hình"))
                cap = re.sub(r"^\*\*Hình [\d.]+\.?\*\*\s*", "", cap.strip()).replace("`", "")
                f, w, key = next(FIG4)
                c.image(a.fig_w8 / f, w, cap + " (Lê Ngọc An; vẽ từ sơ đồ Mermaid của bản nháp).", key)
                i = j + 1; continue
            if s_.startswith("**Hình"):
                i += 1; continue
            if s_.startswith("|"):
                rows = []
                while i < len(lines) and lines[i].strip().startswith("|"):
                    cells = [x.strip().replace("`", "") for x in lines[i].strip().strip("|").split("|")]
                    if not all(re.fullmatch(r"-+", x) for x in cells):
                        rows.append(cells)
                    i += 1
                cap, wd, key = next(TCAP4)
                c.table(cap, rows[0], rows[1:], wd, size=8, key=key)
                continue
            c.md(s_); i += 1

    def s41(c):
        c.para("Bản nháp của Lê Ngọc An (Issue #117, PR #122), viết ngày 18/11/2026 trước khi code tuần 8 được merge. Khi tích hợp, Quang sửa các chỗ lệch với cài đặt và với ADR-0015 đã được chấp nhận: bước cảnh báo R1 chạy trên track log đã lưu chứ không trên Kaggle; khóa chính tổng hợp của bảng sources; trạng thái review theo review_id; lược đồ config_audit; đường dẫn media theo run và nguồn. Danh sách câu sửa ở scripts/reporting/w8_chapter4.py.", italic=True)
        chapter4(c, S41, "4.1")

    def s42(c):
        chapter4(c, S42, "4.2")

    # ======================================================================== 5.2 bổ sung (tuần 8)
    E2E_NAME = {"E2E-01": "UAV vào rồi ra ROI", "E2E-02": "Chim trong ROI", "E2E-03": "Máy bay trong ROI", "E2E-04": "Đối tượng rất nhỏ (6×6 px)",
                "E2E-05": "Che khuất", "E2E-06": "Hai đối tượng đồng thời", "E2E-07": "Sát biên đa giác", "E2E-08": "Camera mất kết nối",
                "E2E-09": "Video kết thúc", "E2E-10": "FPS đầu vào vượt năng lực", "E2E-11": "Đổi cấu hình giữa phiên",
                "E2E-12": "Truy cập sai vai trò", "E2E-13": "Phát lại dữ liệu val thật (run17/V_DRONE_060)"}

    def s52_w8(c):
        a17 = V2V["runs"]["run17"]["alerts"]["center_hex|center|R1"]; a14 = V2V["runs"]["run14"]["alerts"]["center_hex|center|R1"]
        c.para(f"Tuần 8 nối các phần đã có thành pipeline đầu-cuối ở chế độ phát lại (Issue #116, PR #124, ADR-0015; kiến trúc ở mục 4.1–4.2). Kaggle run 17 chạy detector YOLO11n với NMS cùng lớp IoU 0,5 (mục 5.3.8) và ByteTrack-e1 trên {IN17['videos']} video val, đồng thời mã hóa lại 38 video sang H.264 để trình duyệt phát được (cùng số frame, fps và kích thước; media_manifest.json). Trên máy cá nhân, build_bundle.py chạy luật cảnh báo R1 trên track log, ghi kho sự kiện SQLite và FrameResult theo từng frame; API FastAPI phát lại theo thời gian nguồn qua WebSocket; dashboard vẽ hộp, ID, ROI, dải cảnh báo, danh sách sự kiện và nút xác nhận hoặc báo sai. Bundle demo gồm run 14 và run 17, mỗi run 38 nguồn và lần lượt {a14['alerts']} và {a17['alerts']} sự kiện R1; bảng config_audit có một dòng ghi detector đổi từ run 14 sang run 17. Bundle chứa video nên không đưa vào Git; bundle.json giữ SHA-256 của mọi tệp.")
        c.para("Kiểm tra chéo: bundle dựng từ run 14 cho đúng 25 sự kiện R1 như alert_log.csv của tuần 6 (tests/test_w8_pipeline.py). Review của An trên PR #124 phát hiện bốn lỗi đã sửa trước khi merge: --overwrite có thể xóa thư mục ngoài bundle, dữ liệu bundle được chèn vào HTML không qua mã hóa, video vẫn chạy khi luồng kết quả quá hạn, và config_audit chưa được ghi. Mỗi lỗi có một kiểm thử riêng; hai kiểm thử dashboard đã được thử là trượt khi bỏ bản sửa.")
        rows = []
        for k in sorted(E2E_NAME):
            m = E2EM[k]; fx = E2EF["results"].get(k)
            man = {"PASS": "PASS", "CHUA_KIEM_DUOC": "Chưa kiểm được"}[m["status"]] + (f" ({m['source']})" if m["source"] else "")
            fxs = ("PASS" if fx["pass"] else "FAIL") + f" ({fx['source']})" if fx else "–"
            if m["status"] == "PASS" or (fx and fx["pass"]):
                res = "PASS"
            else:
                res = "Chưa kiểm được ở phát lại"
            rows.append([k, E2E_NAME[k], man, fxs, res])
        npass = sum(r[4] == "PASS" for r in rows)
        c.table("Kết quả 13 kịch bản kiểm thử đầu-cuối (results/W08/e2e/; kịch bản docs/w8/e2e_test_cases.md).",
                ["Ca", "Tình huống", "An chạy tay trên bundle demo (#118)", "Fixture tổng hợp, tự động (e2e_fixtures.py)", "Kết luận"],
                rows, [1.4, 3.6, 4.0, 4.4, 2.8], size=7.5, key="t_e2e",
                note="Fixture tổng hợp dựng bằng chính build_bundle.py; dashboard chạy thật trong Chromium headless. Kết quả \"chưa kiểm được\" không tính là PASS.")
        c.para(f"Tổng hợp: {npass}/13 ca đạt, 0 ca trượt, {13 - npass} ca không kiểm được ở chế độ phát lại. An chạy tay 6 ca trên bundle thật; 3 ca (E2E-01, 04, 07) cần fixture tổng hợp mà bundle demo không có. Ở các ca E2E-02, 03, 05, 06, 09, An dùng video val thay cho fixture đã mô tả trong kịch bản; riêng E2E-05 chỉ có khoảng vắng một frame, nên phép thử che khuất yếu hơn mô tả. Vì vậy Quang dựng fixture đúng mô tả cho E2E-01 đến 07 và 09, rồi chạy tự động trên dashboard: 8/8 PASS, mọi frame dashboard hiển thị khớp JSONL và SQLite. Lần chạy tự động đầu tiên, E2E-04 báo FAIL do lỗi của bộ đo (canvas bị xóa khi đóng kết nối, đúng thiết kế); bộ đo được sửa, tiêu chí giữ nguyên (results/W08/e2e/README.md).")
        c.para("Giới hạn: demo là đầu-cuối về luồng dữ liệu, không phải đo thời gian thực. FrameResult của tuần 8 không có độ trễ từng bước (stage_latency_ms để trống); FPS và độ trễ đo ở tuần 9 cùng pipeline chạy từng frame.")

    # ======================================================================== 5.3.8 (tuần 8)
    def s538(c):
        c.heading3("5.3.8 Kiểm lại hậu xử lý V2 trên video thật (tuần 8)")
        b = V2V["rule_b"]; cond = b["conditions"]; ex = b["reported_not_conditions"]
        c.para("ADR-0012 mục 5 yêu cầu đo lại V2 khi NMS chạy ngay trong detector, không phải sau detection đã lưu. Luật áp dụng được viết và commit trước lần chạy (docs/w8/W8_PLAN.md mục B, ngày 17/11/2026, An duyệt ở PR #122): V2 chỉ được dùng khi đạt đủ năm điều kiện, trong đó điều kiện track recall được thêm sau khi phân tích thăm dò ở mục 5.4.6. Kaggle run 17 chạy lại job tracking của run 14 với cùng weights, cùng ByteTrack-e1 và cùng 38 video val; chỉ đổi NMS IoU từ 0,7 sang 0,5. Hai run được đánh giá bằng cùng một script ngoài Kaggle (scripts/experiments/w8_v2_verify.py).")
        lab = {"1_drone_image_recall_drop_le_0.02": "Recall Drone mức ảnh giảm ≤ 0,02 (detection video, confidence 0,25, bỏ 40 ảnh lỗi nhãn)",
               "2_r1_event_recall_not_lower": "Event recall R1 không giảm (center_hex, điểm tâm)",
               "3_r1_false_nondrone_not_higher": "Cảnh báo sai R1 trên video không Drone không tăng",
               "4_idsw_reduction_ge_20pct": "ID switch / 1000 frame GT giảm ≥ 20%",
               "5_pooled_track_recall_drop_le_0.02": "Track recall gộp giảm ≤ 0,02"}
        fmt = lambda x: vn(x) if isinstance(x, float) else str(x)  # noqa: E731
        rows = [[k[0], lab[k], fmt(v["run14"]), fmt(v["run17"]) + (f" (−{vn(100 * v['reduction'], 1)}%)" if "reduction" in v else ""), "Đạt" if v["pass"] else "Không đạt"]
                for k, v in cond.items()]
        c.table("Luật áp dụng V2 trên video thật: run 14 (NMS 0,7) và run 17 (NMS 0,5) trên 38 video val (results/W08/v2_verify/v2_verify.json).",
                ["#", "Điều kiện (đặt trước)", "Run 14", "Run 17", "Kết quả"], rows, [0.7, 8.0, 2.2, 3.1, 2.2], size=8.5, key="t_v2verify")
        c.image(a.fig_w8 / "fig_w8_v2_verify.png", 15.5, "Ba chỉ số của luật áp dụng V2: run 14 so với run 17 trên val.", "f_v2verify")
        c.para(f"Cả năm điều kiện đạt, nên V2 (NMS cùng lớp IoU 0,5 trong detector) được dùng trong pipeline tuần 8 và bundle demo. ID switch trên video thật ({vn(cond['4_idsw_reduction_ge_20pct']['run17'], 3)}) bằng đúng con số offline của tuần 7 ({vn(ex['idsw_vs_v2_offline']['offline'], 3)}). Precision Drone mức ảnh tính từ detection video tăng từ {vn(V2V['runs']['run14']['image_level']['per_class']['Drone']['P'])} lên {vn(V2V['runs']['run17']['image_level']['per_class']['Drone']['P'])} vì hộp trùng không còn bị tính là dự đoán sai. Các số báo thêm, không phải điều kiện: fragment tăng từ {ex['fragments']['run14']} lên {ex['fragments']['run17']}; cảnh báo sai R0 trên video không Drone giữ {ex['r0_false_nondrone']['run17']}; FPS trung vị {vn(ex['median_fps']['run14'], 1)} và {vn(ex['median_fps']['run17'], 1)} (chỉ tham khảo).")
        ck = V2V["checks"]; cr = ck["run17_vs_offline_v2_on_run14"]
        drops = ex["track_recall_per_video_largest_drops"]
        c.para(f"Kiểm tra trước khi tin: đánh giá ngoài Kaggle khớp tổng hợp của Kaggle (ID switch {vn(ck['consistency_with_kaggle_summary']['run17_idsw_kaggle_vs_offline_eval'][0], 3)}, track recall {vn(ck['consistency_with_kaggle_summary']['run17_track_recall_kaggle_vs_offline_eval'][0], 4)}). Detection của run 17 trùng {vn(100 * cr['match_rate'], 1)}% với NMS 0,5 áp offline lên detection run 14 ({th(cr['dets_run17'])} so với {th(cr['dets_offline_v2'])} hộp). Một nguyên nhân có thể của phần chênh: NMS một bước có thể giữ một hộp mà NMS hai bước đã bỏ ở bước đầu; kết quả tracking và cảnh báo vẫn trùng với V2 offline. Track recall giảm ở {ex['videos_track_recall_lower']} video và tăng ở {ex['videos_track_recall_higher']}; giảm nhiều nhất " + ", ".join(f"{v} ({vn(d, 3)})" for v, d in drops[:3]) + ". Đây là rủi ro cần theo dõi khi đánh giá trên test ở tuần 10.")

    # ======================================================================== 5.4.7 (tuần 8)
    def s547(c):
        c.heading3("5.4.7 Chẩn đoán hộp trùng giữa video và ảnh val (tuần 8)")
        rc = V2V["rule_c"]; D = rc["dup_rate"]; cnd = DUPD["conditions"]; rep = DUPD["repro_frame_fp32_vs_run14"]
        c.para("Mục 5.4.6 ghi nhận: trên cùng frame val, detection trên video có tỷ lệ hộp trùng cùng lớp cao gấp khoảng 20 lần dự đoán ảnh val. Tuần 8 tách hai yếu tố có thể gây khác biệt bằng job chẩn đoán trên Kaggle (scripts/kaggle/w8_dup_diagnostic.py, cùng run 17): đầu vào (ảnh JPG của e1-yolo-v1 so với frame giải mã từ mp4) và độ chính xác số (fp32 so với fp16). Cả bốn điều kiện dùng cùng weights, confidence 0,1, NMS 0,7, imgsz 640 và cùng phép đếm với tuần 7. Luật diễn giải viết trước (W8_PLAN mục C; An sửa trước khi chạy để không quy cho một nguyên nhân duy nhất).")
        names = {"jpg_fp32": "Ảnh JPG, fp32", "frame_fp32": "Frame mp4, fp32 (như run 14)", "jpg_fp16": "Ảnh JPG, fp16", "frame_fp16": "Frame mp4, fp16"}
        rows = [[names[k], th(cnd[k]['boxes']), cnd[k]["dup_same_class_iou_0.5_0.7"], vn(100 * cnd[k]["dup_rate"], 2) + "%", cnd[k]["videos_with_dup"]]
                for k in ("jpg_fp32", "frame_fp32", "jpg_fp16", "frame_fp16")]
        c.table("Tỷ lệ hộp trùng cùng lớp (IoU 0,5–0,7, confidence ≥ 0,25) trên 1.202 ảnh val theo bốn điều kiện (dup_diagnostic.json).",
                ["Điều kiện", "Hộp", "Hộp trùng", "Tỷ lệ", "Video có hộp trùng"], rows, [5.4, 2.0, 2.2, 2.2, 3.0], size=8.5, key="t_dup")
        c.image(a.fig_w8 / "fig_w8_dup.png", 13.5, "Tỷ lệ hộp trùng cùng lớp theo đầu vào và độ chính xác số, so với mốc model.val của tuần 7.", "f_dup")
        c.para(f"Cổng tái tạo đạt: điều kiện frame mp4 fp32 trùng {th(rep['matched'])}/{th(rep['boxes'])} hộp với detection đã lưu của run 14, và tỷ lệ {vn(100 * D['frame_fp32'], 2)}% nằm trong khoảng 11,7% ± 1 điểm. Đổi đầu vào chỉ làm tỷ lệ lệch {vn(abs(rc['c1_diff_pp']), 2)} điểm %, đổi độ chính xác số lệch {vn(abs(rc['c2_diff_pp']), 2)} điểm %, đều dưới ngưỡng 3 điểm; cả bốn điều kiện đều trên 8%. Theo luật, đây là trường hợp 3: mức hộp trùng cao tồn tại ở mọi biến thể đầu vào và độ chính xác, trong khi model.val của tuần 7 chỉ có 0,6%. Khác biệt giữa đường đánh giá model.val và đường suy luận model.predict là một điểm có liên quan; kết quả không cho phép kết luận đó là nguyên nhân duy nhất. Ảnh JPG lệch frame giải mã trung bình {vn(DUPD['mean_abs_pixel_diff_jpg_vs_frame'], 2)} mức xám. fp16 có tác dụng thật: detection khác fp32 ở {th(V2V['checks']['fp16_effective']['images_with_different_dets_fp32_vs_fp16']['jpg'])}/1.202 ảnh JPG.")
        c.para("Hệ quả (đặt trước trong luật): từ tuần 9, số đo mức ảnh dùng để chọn mô hình hoặc báo cáo phải tính từ đầu ra predict, tức cùng đường với hệ thống, thay vì lấy từ model.val. Kết quả này chỉ đổi cách đánh giá, không đổi mô hình.")

    fill(57, mo_dau); fill(63, s11); fill(66, s12); fill(69, s13); fill(72, s14); fill(75, s15)
    fill(81, s21); fill(84, s22); fill(87, s23)
    fill(93, s31); fill(96, s32); fill(99, s33); fill(102, s34)
    fill(108, s41); fill(111, s42)
    fill(114, s43); fill(117, s44); fill(123, s51); fill(126, lambda c: (s52(c), s52_w8(c), s52_w9(c), s52_w13(c))); fill(129, lambda c: (s53(c), s53_w5(c), s537(c), s538(c), s539(c), s5310(c), s5311(c), s5312(c), s5313(c))); fill(132, lambda c: (s54(c), s546(c), s547(c), s548(c), s549(c), s5410(c), s5411(c), s5412(c)))
    fill(138, ch6("6.1")); fill(141, ch6("6.2")); fill(144, ch6("6.3"))
    for idx, fn in ((162, plA), (163, plB), (164, plC), (165, plD), (166, plE)):
        ph = P[idx]; assert ph.text.startswith("Phụ lục"), (idx, ph.text)
        ph.style = d.styles["Heading 2"]; ph.text = ph.text.rstrip("."); fn(Cursor(ph))
    assert P[167].text == ""; P[167]._p.getparent().remove(P[167]._p)

    replace_with_field(40, 'TOC \\o "1-3" \\h \\z \\u', "Nhấn F9 trong Word để cập nhật mục lục.")
    replace_with_field(46, 'TOC \\h \\z \\c "Hình"', "Nhấn F9 để cập nhật danh sách hình.")
    replace_with_field(51, 'TOC \\h \\z \\c "Bảng"', "Nhấn F9 để cập nhật danh sách bảng.")

    t = d.tables[2]
    extra = [("ADR", "Architecture Decision Record – bản ghi quyết định kỹ thuật"), ("AP", "Average Precision"),
             ("API", "Application Programming Interface – giao diện lập trình ứng dụng"), ("ERD", "Entity Relationship Diagram – sơ đồ thực thể – quan hệ"),
             ("JSONL", "JSON Lines – mỗi dòng một bản ghi JSON"),
             ("CVAT", "Computer Vision Annotation Tool – công cụ gán nhãn ảnh"), ("DETR", "DEtection TRansformer"),
             ("FPS", "Frames per second – số khung hình mỗi giây"), ("GMC", "Global Motion Compensation – bù chuyển động camera"), ("HOTA", "Higher Order Tracking Accuracy"),
             ("IDF1", "ID F1 score"), ("IoU", "Intersection over Union"), ("IR", "Infrared – hồng ngoại"),
             ("mAP", "mean Average Precision"), ("MOT", "Multi-Object Tracking – theo dõi đa đối tượng"),
             ("MVP", "Minimum Viable Product – sản phẩm khả dụng tối thiểu"), ("NMS", "Non-Maximum Suppression"), ("OOD", "Out-of-distribution – dữ liệu ngoài phân phối huấn luyện"),
             ("ReID", "Re-identification – tái nhận dạng"), ("ROI", "Region of Interest – vùng giám sát"),
             ("SORT", "Simple Online and Realtime Tracking"), ("UAV", "Unmanned Aerial Vehicle – phương tiện bay không người lái")]
    last = t.rows[-1]; last.cells[0].text, last.cells[1].text = extra[0]
    for k, v in extra[1:]:
        t._tbl.append(copy.deepcopy(last._tr)); row = t.rows[-1]; row.cells[0].text = k; row.cells[1].text = v

    REFS = [
        "[1] Ultralytics, “Multi-object tracking with Ultralytics YOLO,” Ultralytics Docs. [Online]. Available: https://docs.ultralytics.com/modes/track/ (accessed Oct. 21, 2026).",
        "[2] Y. Zhang, P. Sun, Y. Jiang, D. Yu, F. Weng, Z. Yuan, P. Luo, W. Liu, and X. Wang, “ByteTrack: Multi-object tracking by associating every detection box,” in Proc. Eur. Conf. Comput. Vis. (ECCV), 2022. [Online]. Available: https://arxiv.org/abs/2110.06864",
        "[3] N. Aharon, R. Orfaig, and B.-Z. Bobrovsky, “BoT-SORT: Robust associations multi-pedestrian tracking,” arXiv preprint arXiv:2206.14651, 2022.",
        "[4] Y. Cao et al., “VisDrone-DET2021: The vision meets drone object detection challenge results,” in Proc. IEEE/CVF Int. Conf. Comput. Vis. Workshops (ICCVW), 2021.",
        "[5] G. Chen et al., “VisDrone-MOT2021: The vision meets drone multiple object tracking challenge results,” in Proc. IEEE/CVF Int. Conf. Comput. Vis. Workshops (ICCVW), 2021.",
        "[6] Y. Zhao et al., “DETRs beat YOLOs on real-time object detection,” in Proc. IEEE/CVF Conf. Comput. Vis. Pattern Recognit. (CVPR), 2024. [Online]. Available: https://arxiv.org/abs/2304.08069",
        "[7] D. Du et al., “The unmanned aerial vehicle benchmark: Object detection and tracking,” in Proc. Eur. Conf. Comput. Vis. (ECCV), 2018. [Online]. Available: https://arxiv.org/abs/1804.00518",
        "[8] OpenCV, “OpenCV 4.x documentation.” [Online]. Available: https://docs.opencv.org/4.x/ (accessed Oct. 21, 2026).",
        "[9] PyTorch, “PyTorch documentation.” [Online]. Available: https://pytorch.org/docs/stable/index.html (accessed Oct. 21, 2026).",
        "[10] NVIDIA, “TensorRT documentation.” [Online]. Available: https://docs.nvidia.com/deeplearning/tensorrt/ (accessed Oct. 21, 2026).",
        "[11] F. Svanström, F. Alonso-Fernandez, and C. Englund, “A dataset for multi-sensor drone detection,” Data in Brief, vol. 39, Art. no. 107521, Dec. 2021. Dataset: https://github.com/DroneDetectionThesis/Drone-detection-dataset",
        "[12] G. Jocher, J. Qiu, and A. Chaurasia, “Ultralytics YOLO,” 2023. [Online]. Available: https://github.com/ultralytics/ultralytics (AGPL-3.0).",
    ] + REFS_AN + [
        "[20] Z.-W. Sun et al., “FBD-SV-2024: Flying bird object detection dataset in surveillance video,” arXiv preprint arXiv:2409.00317, 2024. Dataset: https://github.com/Ziwei89/FBD-SV-2024",
        "[21] J. Zhao et al., “Vision-based anti-UAV detection and tracking,” IEEE Trans. Intell. Transp. Syst., 2022. [Online]. Available: https://arxiv.org/abs/2205.10851. Dataset: https://github.com/wangdongdut/DUT-Anti-UAV",
        "[22] H. Sun et al., “AirBirds: A large-scale challenging dataset for bird strike prevention in real-world airports,” in Computer Vision – ACCV 2022, Lecture Notes in Computer Science, vol. 13845. Cham: Springer, 2023, doi: 10.1007/978-3-031-26348-4_24. Dataset: https://huggingface.co/datasets/auniquesun/AirBirds (CC BY-NC-SA 4.0).",
        "[23] Wikimedia Commons, Wikimedia Foundation. [Online]. Available: https://commons.wikimedia.org (giấy phép ghi riêng từng tệp; accessed Nov. 29, 2026).",
        "[24] Y.-H. Chen, “UAVDB: Point-guided masks for UAV detection and segmentation” (phiên bản đầu: “UAVDB: Trajectory-guided adaptable bounding boxes for UAV detection”), arXiv preprint arXiv:2409.06490, 2024. Dataset: https://doi.org/10.5281/zenodo.14534940 (dữ liệu nguồn CC BY-NC-SA 4.0).",
    ]
    ref_ps = [p for p in d.paragraphs if p.text[:4].startswith("[") and p.text[1:2].isdigit()]
    guide = next(p for p in d.paragraphs if p.text.startswith("[Dùng một chuẩn thống nhất"))
    anchor = ref_ps[-1]
    for i, p in enumerate(ref_ps):
        for r in list(p.runs):
            r._r.getparent().remove(r._r)
        p.add_run(REFS[i])
    cur = Cursor(anchor)
    for txt in REFS[len(ref_ps):]:
        q = cur.para(txt); q.style = anchor.style
        if anchor._p.pPr is not None:
            q._p.remove(q._p.get_or_add_pPr()); q._p.insert(0, copy.deepcopy(anchor._p.pPr))
    guide._p.getparent().remove(guide._p)
    st = d.settings.element
    uf = OxmlElement("w:updateFields"); uf.set(qn("w:val"), "true"); st.append(uf)
    return d, keys, dict(n)


_, k1, _ = build({})
doc, k2, counts = build(k1)
if k1 != k2:
    raise SystemExit("so hinh/bang khong on dinh giua hai luot")
a.out.parent.mkdir(parents=True, exist_ok=True)
doc.save(a.out)
print("saved", a.out, counts)
