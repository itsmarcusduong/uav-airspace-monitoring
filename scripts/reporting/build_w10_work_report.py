#!/usr/bin/env python3
"""Bao cao cong viec dot W10 (1-2 trang) -> docx. So lieu doc tu file ket qua trong repo, khong nhap tay.

    python scripts/reporting/build_w10_work_report.py --out reports/w10/E1_W10_bao_cao_cong_viec.docx
"""
import argparse
import json
from pathlib import Path

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

ROOT = Path(__file__).resolve().parents[2]
ap = argparse.ArgumentParser(); ap.add_argument("--out", type=Path, required=True); a = ap.parse_args()


def rj(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


TM = rj("results/W10/kaggle_run_24/w10_test/metrics/test_metrics.json")
NE = rj("results/W10/neg_eval/neg_eval_summary.json")
HN = rj("results/W10/hn/hn_decision.json")
RC = rj("results/W10/kaggle_run_24/reproduce_offline/reproduce_check.json")
CH = rj("data/manifests/test_model_choice.json")
if HN["choose_hn"] or CH["model"] != "e1-yolo-v1" or not RC["pass"] or not NE["total_with_airbirds_run23"]["ge_120_min"]:
    raise SystemExit("ket qua W10 khac noi dung bao cao - cap nhat builder")
EV = rj("Evidence/W10/test-results.json")
N_PYTEST = sum(1 for c in EV["checks"] if c["check"].startswith("pytest::"))
GS = (ROOT / "docs/status/W10_github_structure.md").read_text(encoding="utf-8")
GS_SUM = next(l for l in GS.splitlines() if l.startswith("FAIL:")).split(". Tạo")[0]
GS_WARN = [l.split("|")[2].strip() for l in GS.splitlines() if "| WARN |" in l]
P = TM["point"]; B = TM["bootstrap"]["metrics"]; AL = TM["alerts"]; TR = TM["tracking"]["all"]


def ci(k, n=3):
    lo, hi = B[k]["ci95"]
    return f"{vn(P[k], n)} [{vn(lo, n)}; {vn(hi, n)}]"


def th(n):
    return f"{int(n):,}".replace(",", ".")


def vn(x, n=3):
    return f"{float(x):.{n}f}".replace(".", ",")


d = docx.Document()
s = d.sections[0]; s.page_width, s.page_height = Cm(21), Cm(29.7)
for m in ("left_margin", "right_margin"):
    setattr(s, m, Cm(1.8))
s.top_margin = s.bottom_margin = Cm(1.1)
st = d.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(10)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
st.paragraph_format.space_after = Pt(2)


def para(text, bold=False, size=None, align=None, italic=False):
    p = d.add_paragraph(); r = p.add_run(text); r.bold = bold; r.italic = italic
    if size:
        r.font.size = Pt(size)
    if align:
        p.alignment = align
    return p


REPO = "https://github.com/itsmarcusduong/uav-airspace-monitoring"


def add_link(par, text, url, size=8.5):
    rid = d.part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
    h = OxmlElement("w:hyperlink"); h.set(qn("r:id"), rid)
    r = OxmlElement("w:r"); rp = OxmlElement("w:rPr")
    c = OxmlElement("w:color"); c.set(qn("w:val"), "0563C1"); rp.append(c)
    u = OxmlElement("w:u"); u.set(qn("w:val"), "single"); rp.append(u)
    sz = OxmlElement("w:sz"); sz.set(qn("w:val"), str(int(size * 2))); rp.append(sz)
    r.append(rp); t = OxmlElement("w:t"); t.text = text; t.set(qn("xml:space"), "preserve"); r.append(t); h.append(r)
    par._p.append(h)


def plain(par, text, size=8.5):
    r = par.add_run(text); r.font.size = Pt(size)


def shade(c):
    sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:fill"), "D9E2F3"); c._tc.get_or_add_tcPr().append(sh)


def widths(t, ws):
    for row in t.rows:
        for i, w in enumerate(ws):
            row.cells[i].width = Cm(w)
    for gc, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), ws):
        gc.set(qn("w:w"), str(int(Cm(w).twips)))


def table(header, rows, ws, size=8.5):
    t = d.add_table(rows=1, cols=len(header)); t.style = "Table Grid"
    for i, h in enumerate(header):
        c = t.rows[0].cells[i]; c.text = ""; r = c.paragraphs[0].add_run(h); r.bold = True; r.font.size = Pt(size); shade(c)
    for row in rows:
        nr = t.add_row(); nr._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        cells = nr.cells
        for i, v in enumerate(row):
            cells[i].text = ""; r = cells[i].paragraphs[0].add_run(str(v)); r.font.size = Pt(size)
    widths(t, ws)
    d.add_paragraph().paragraph_format.space_after = Pt(0)






# (PR, tac gia, mo ta, [commit], merge)
PRS = [(163, "Quang", "ADR-0017 lịch rút gọn, ADR-0018 nguồn âm tính v2 (#157, #160)", ["2c85c2617cddd4e4e8929346e4a3529ca767e5f7", "e746637a27d1df06d00a27278b04ddc4d7fc26c5"], "8f2dfa6e346af927ff0fb6b5b00b79ab130582cd"),
       (165, "Quang", "quy tắc chuỗi AirBirds viết trước khi tải ảnh (#157)", ["a38b87fee1c2bb351471fe3b012a654f9a2bdefe", "0d0838d6244bf5e5c94ea51b68546075e3415b62"], "26e9bbe3ded34baf2c441138c9109bcd94f205ea"),
       (167, "Quang", "thí nghiệm hard negative: cách áp ADR-0011 mục 4, job run 22, bộ áp luật (#158)", ["be441a21a9b48fb8558a2475d16f55517ee8e18b"], "6bd4ebfabd5fdd8f96ed92ab3170757244079f66"),
       (168, "An", "giao thức đánh giá test viết trước (#161)", ["4ec5da1960af22a985506ce1b5c02eca48b5960f", "6867f05973e85018dea11e878b1bb6e5708c4a3e"], "0c99728710f7b5fcae9aea0cb9ba29345908b5ee"),
       (169, "Quang", "danh sách test 32/43 video theo luật run 03b (#159)", ["6de59b16797189a379b62c64115f304a609bf328"], "9d627755f209fdf898509b13beab1c144d6aae1b"),
       (170, "Quang", "job run 24 mở test một lần, bộ đánh giá + bootstrap (#159)", ["74b2f27a3e63665b4b841d01c4294be7a0ea4975", "eb29172a1e50b72f61866ce84c14123bce1efd57"], "dd992527cab8f10d1bd1e0c77b9a4b95202f0fab"),
       (171, "Quang", "AirBirds: chỉ mục zip, trang sàng lọc, job run 23 (#157)", ["44ab01e7eed0c78bedc0c0b69a9cf6973c04071c", "7962e761db48f8b23389b11f15f5b437e0ee5959"], "2b4d0a6d2d0e86de2854ea1648e2a770c14ca705"),
       (172, "Quang", "gộp sàng lọc Commons v1 (22/83), v2 (14/99) (#157)", ["416338e10939f09d4391a6b5884c66088d67dfac"], "5ce31e830877616983da6d2a0542939a6049017c"),
       (174, "Quang", "AirBirds thêm phần 4, giao thức 3d (#157)", ["d27cf7cde1fff119d57ba1268461b6d6efd4df58", "ec46405680667cf7c49586b6e5465106b73e56c3"], "292e7eda7bbbb7c5e3e37a890b6cca65b27b3d8e"),
       (175, "Quang", "kết quả hard negative: giữ v1; ghi mô hình cho test (#158, #159)", ["bf917a8c7b6b89a98368f4d7adfd1b33d8d3a736"], "ab87faaaa2b89432632175bb79f23355ca2616d5"),
       (179, "Quang", "kết quả test run 24, tái lập ngoài Kaggle (#159)", ["558f48287c967d4ecdb4d2b3311de7a35ca570a5"], "8dc30d92423b6763227a2c033935e4cf6d2cd874"),
       (180, "An", "phân tích lỗi hậu nghiệm trên test (#161)", ["1aa9dc3ebbb48044d4d093eb3ffd5a0cf154ae1f", "7f4ba2566c3ebadd1936803a078201a061468d97"], "6eda0d6d6bee2f573c8bd27913546819871e9d67"),
       (182, "Quang", "kết quả run 23 AirBirds, job chẩn đoán run 23b (#157)", ["dbcc32cee3016eda34a72d80db3cce7e3412a7b2"], "8f5d68b470fc461ff867f56a6a1adce5f6b49218"),
       (183, "Quang", "xoá chữ OSD camera (sai lệch 6.3), run 23c (#157)", ["48814b5021c326a1fb2eb540094a13af553812cd"], "f1ec3ff26ce58e6c8bbdc391abbdca96fce5ac53")]
SMALL = [(164, "job run 21"), (166, "công cụ sàng lọc Commons"), (173, "sửa run 21, 22"), (176, "gộp AirBirds v1"), (177, "job fetch"), (178, "gộp AirBirds v2"), (181, "fetch chờ bản chạy tay")]

para("BÁO CÁO CÔNG VIỆC ĐỢT TUẦN 10 — NHÓM E1", True, 13, WD_ALIGN_PARAGRAPH.CENTER)
para("Đề tài: Nghiên cứu và phát triển hệ thống phát hiện, phân loại và theo dõi UAV trong vùng trời sân bay dựa trên học sâu", False, 9.5, WD_ALIGN_PARAGRAPH.CENTER, True)
para("Đợt tuần 10 (30/11–02/12/2026, lịch rút gọn ADR-0017) — Milestone Tuan10: đánh giá detection + tracking trên test; đợt không bắt buộc tag (ghi commit cuối đợt). GVHD: TS. Nguyễn Tất Thắng. Sinh viên: Lê Ngọc An, Dương Minh Quang.")
para("1. GitHub: Issue / PR / Commit cuối đợt (theo mẫu GVHD, ADR-0010)", True)
t = d.add_table(rows=1, cols=2); t.style = "Table Grid"
for i, h in enumerate(["Hạng mục", "Liên kết"]):
    c = t.rows[0].cells[i]; c.text = ""; r = c.paragraphs[0].add_run(h); r.bold = True; r.font.size = Pt(8); shade(c)


def row(label):
    cells = t.add_row().cells; cells[0].text = ""; r = cells[0].paragraphs[0].add_run(label); r.font.size = Pt(8)
    cells[1].text = ""; return cells[1].paragraphs[0]


p = row("Milestone / Issues")
add_link(p, "Milestone Tuan10", REPO + "/milestone/10", 8); plain(p, " · Issues #157–#162 (mỗi issue một sinh viên, một kết quả, đúng 1 assignee)", 8)
for num, who, desc, commits, merge in PRS:
    p = row(f"PR #{num} ({who})")
    add_link(p, f"#{num}", f"{REPO}/pull/{num}", 8); plain(p, f" {desc}. Commit ", 8)
    for i, full in enumerate(commits):
        add_link(p, full[:7], f"{REPO}/commit/{full}", 8)
        if i < len(commits) - 1:
            plain(p, ", ", 8)
    plain(p, "; merge ", 8); add_link(p, merge[:7], f"{REPO}/commit/{merge}", 8)
p = row("PR nhỏ (Quang)")
for i, (num, desc) in enumerate(SMALL):
    add_link(p, f"#{num}", f"{REPO}/pull/{num}", 8)
    plain(p, f" ({desc})" + (", " if i < len(SMALL) - 1 else ""), 8)
p = row("PR chốt đợt")
add_link(p, "#184", f"{REPO}/pull/184", 8); plain(p, " run 23b/23c, neg_eval tổng, báo cáo, v0.10, Evidence/W10 (#162)", 8)
p = row("Review chéo")
plain(p, "An: approve #163 (ADR-0017, ADR-0018); request changes 2 lần rồi approve #165 (sửa quy tắc chuỗi AirBirds trước khi tải ảnh); review #167, #169–#172, #174, #175. Quang: request changes rồi approve #168 (giao thức test) và #180 (phân tích lỗi). " + (f"{', '.join(GS_WARN)}: chưa có review của An lúc tạo báo cáo (merge theo ADR-0017 mục 5, PR không có luật mới); An review sau merge." if GS_WARN else ""), 8)
p = row("Commit cuối đợt")
plain(p, "W10 không bắt buộc tag (Đề cương mục 10); commit cuối đợt là commit merge PR #184, SHA ghi ở ", 8); add_link(p, "issue #162", f"{REPO}/issues/162", 8)
p = row("check_structure.py --weeks 10")
plain(p, f"{GS_SUM}. File: docs/status/W10_github_structure.md", 8)
widths(t, [3.4, 14.0])
d.add_paragraph().paragraph_format.space_after = Pt(0)

para("2. Phân chia công việc", True)
table(["Issue", "Nội dung", "Phụ trách", "Review", "Trạng thái"],
      [["#157 W10-01", "Tập âm tính v2: Commons v1, v2, AirBirds; đo cảnh báo sai/giờ theo nguồn", "Quang", "An", f"Xong: tổng neg_eval {vn(NE['total_with_airbirds_run23']['minutes'], 1)} phút (run 21, 23, 23c)"],
       ["#158 W10-02", "Hard negative e1-yolo-v1-hn 3 seed, áp luật ADR-0011 mục 4", "Quang", "An", "Xong (run 22): giữ v1, kết quả âm"],
       ["#159 W10-03", "Mở test: detection + tracking + cảnh báo với mô hình chọn trên val", "Quang", "An", "Xong (run 24, một lần; tái lập khớp)"],
       ["#160 W10-04", "Sàng lọc độc lập Commons v1, v2, AirBirds; duyệt ADR-0017, ADR-0018", "An", "Quang", "Xong (PR #163, tệp sàng lọc của An)"],
       ["#161 W10-05", "Giao thức test viết trước; phân tích lỗi trên test", "An", "Quang", "Xong (PR #168, #180)"],
       ["#162 W10-06", "Báo cáo W10, v0.10, Evidence/W10, commit cuối đợt", "Quang", "An", "Bản nộp (PR #184)"]],
      [1.8, 7.2, 1.5, 1.3, 5.6], size=8)

para("3. Planned – Done – Evidence – Problems – Next", True)
table(["Planned", "Done", "Evidence", "Problems", "Next (W11)"],
      [["Tập âm tính ≥ 120 phút; hard negative 3 seed theo luật; mở test một lần; giao thức test và phân tích lỗi (An)",
        f"neg_eval {vn(NE['total_with_airbirds_run23']['minutes'], 1)} phút. -hn: recall Drone −{vn(HN['conditions']['2_drone_recall_drop_le_0.02']['v1'] - HN['conditions']['2_drone_recall_drop_le_0.02']['hn'], 3)} → giữ v1. Test: mAP@0,5 {vn(P['mAP50'], 3)}, AP@0,5 Drone {vn(P['AP50_Drone'], 3)}, P Drone {vn(P['Drone_P'], 3)}",
        "results/W10/ (kaggle_run_21–24, hn/, neg_eval/); data/manifests/; docs/w10/; Evidence/W10/; reports/w10/",
        "P Drone < 0,85; R1 vẫn 56 cảnh báo sai/giờ trên âm tính; 10 PR chưa review",
        "Độ bền, feature freeze, benchmark cố định, tag w11"]],
      [3.2, 4.7, 3.4, 3.3, 2.8], size=8)

para(f"4. Kết quả đo (test {TM['videos']} video, mô hình v1 s20261030, C0; CI 95% bootstrap theo video)", True)
n_pass = sum(c["status"] == "PASS" for c in EV["checks"])
A5 = TM["adr0005"]
tw, tn = NE["total_with_airbirds_run23"], NE["total_without_airbirds"]
table(["Chỉ số", "Giá trị", "Nguồn"],
      [["mAP@0,5 / mAP@0,5:0,95", f"{ci('mAP50')} / {ci('mAP50_95')}", "kaggle_run_24/…/test_metrics.json"],
       ["AP@0,5 theo lớp", f"Drone {ci('AP50_Drone')} ({'đạt' if A5['drone_ap50_ge_0.80'] else 'không đạt'} ≥ 0,80); Bird {vn(P['AP50_Bird'], 3)}; Airplane {vn(P['AP50_Airplane'], 3)}; Helicopter {vn(P['AP50_Helicopter'], 3)}", "nt"],
       ["Drone tại conf 0,25", f"P {ci('Drone_P')} ({'đạt' if A5['drone_precision_ge_0.85'] else 'không đạt'} ≥ 0,85); R {ci('Drone_R')} ({'đạt' if A5['drone_recall_ge_0.85'] else 'không đạt'})", "nt"],
       ["Tracking (ByteTrack-e1)", f"track recall gộp {ci('track_recall_pooled')}; ID switch {TR['id_switches']} ({vn(P['idsw_per_1000_gt_frames'], 2)}/1.000 frame GT)", "nt"],
       ["Cảnh báo trên test", f"event recall R0 {AL['R0']['detected']}/{AL['events']}, R1 {AL['R1']['detected']}/{AL['events']}; cảnh báo sai trên {vn(AL['hours_nondrone'] * 60, 2)} phút không Drone: R0 {AL['R0']['false_alerts_nondrone']}, R1 {AL['R1']['false_alerts_nondrone']} → tiêu chí giảm ≥ 30% không đạt trên mẫu này", "nt"],
       ["neg_eval mọi nguồn", f"{vn(tw['minutes'], 2)} phút (có AirBirds): R0 {tw['R0']['false_alerts']} ({vn(tw['R0']['per_hour'], 1)}/giờ), R1 {tw['R1']['false_alerts']} ({vn(tw['R1']['per_hour'], 1)}/giờ, cận trên {vn(tw['R1']['per_hour_upper95'], 1)}) → R1 giảm {vn(100 * (1 - tw['R1']['false_alerts'] / tw['R0']['false_alerts']), 0)}%; không AirBirds {vn(tn['minutes'], 2)} phút: R1 {vn(tn['R1']['per_hour'], 1)}/giờ", "results/W10/neg_eval/neg_eval_summary.json"],
       ["Hard negative (val)", f"-hn s{HN['representative_seed']}: mAP TB {vn(HN['conditions']['1_map_mean_drop_le_0.01']['hn'], 4)} (v1 {vn(HN['conditions']['1_map_mean_drop_le_0.01']['v1'], 4)}); recall Drone {vn(HN['conditions']['2_drone_recall_drop_le_0.02']['hn'], 4)} (v1 {vn(HN['conditions']['2_drone_recall_drop_le_0.02']['v1'], 4)}); frame Drone trên neg_eval {HN['conditions']['4_neg_eval_drone_frames_reduction_ge_30pct']['hn']} (v1 {th(HN['conditions']['4_neg_eval_drone_frames_reduction_ge_30pct']['v1'])}) → giữ v1", "results/W10/hn/hn_decision.json"],
       ["Kiểm tra Evidence/W10", f"{n_pass}/{len(EV['checks'])} PASS; pytest {N_PYTEST} test; tái lập test ngoài Kaggle: {len(RC['differences'])} khác biệt", "Evidence/W10/test-results.json"]],
      [3.4, 10.2, 3.8], size=8)

para("5. Dataset card / model card", True)
para(f"Mô hình đánh giá trên test: e1-yolo-v1, YOLO11n s20261030 (weights SHA-256 {CH['weights_sha256'][:12]}…), chọn trên val trước khi mở test (data/manifests/test_model_choice.json). Test: {TM['videos']}/43 video khả kiến (data/manifests/test_manifest_v1.csv). Tập âm tính: Commons v1+v2 (36 clip, CC0/CC BY/CC BY-SA, neg_train 15 / neg_eval 21), AirBirds (CC BY-NC-SA 4.0, chỉ neg_eval, không lưu ảnh ở đâu), FBD-SV-2024 (chỉ neg_eval). Manifest + SHA-256 trong data/manifests/.")
para("6. Demo/video", True)
para("Đợt W10 không thêm video demo; kết quả là số đo trên test và tập âm tính. Demo cảnh báo và dashboard phát lại của W6, W8 vẫn dùng được; demo trên test làm ở W13 (demo rehearsal).")
para("7. Vấn đề và rủi ro (trung thực)", True)
risks = [f"Precision Drone trên test {vn(P['Drone_P'], 3)} < 0,85 (ADR-0005). Theo phân tích của An, 31/63 FP Drone liên quan máy bay (22 nhầm lớp, 9 hộp Drone trùng lên Airplane đã ghép vì NMS chỉ lọc cùng lớp). Không đổi ngưỡng hay NMS theo test; đề xuất ablation NMS khác lớp ở W12 với luật đặt trước, chỉ chọn trên val.",
         f"Cảnh báo sai trên chim vẫn cao: R1 {vn(tw['R1']['per_hour'], 1)}/giờ trên {vn(tw['minutes'], 1)} phút âm tính. Mô hình -hn giảm 98,7% frame Drone sai nhưng mất 0,031 recall Drone nên luật đặt trước giữ v1; đây là kết quả âm, không sửa luật sau khi xem.",
         f"Tiêu chí R1 giảm ≥ 30% cảnh báo sai không đánh giá được trên phần test không Drone ({vn(AL['hours_nondrone'] * 60, 2)} phút, 3 cảnh báo mỗi luật). Trên {vn(tw['minutes'], 1)} phút âm tính đa nguồn, R1 giảm {vn(100 * (1 - tw['R1']['false_alerts'] / tw['R0']['false_alerts']), 0)}%.",
         "AirBirds: chuỗi 5 fps, chim rất nhỏ; chữ OSD camera bị gọi là Drone ở 97,7% frame (run 23). Đã chạy lại có xoá OSD (run 23c, sai lệch 6.3): R1 65 → 71, R0 360 → 353. Số chính vẫn là run 23 theo giao thức; run 23c báo kèm.",
         "Kiểm tái lập hn_experiment.md mục 5 (so với số Kaggle in ra) không làm được vì run 22 không in số đó; thay bằng chạy lại bộ áp luật ngoài Kaggle, khớp hn_decision.json.",
         "Kaggle hay để job ở QUEUED khi gọi qua GitHub Actions; Quang chạy tay, Actions chỉ tải Output (PR #177, #181). Lịch W11–W14 còn 7 ngày (ADR-0017)."]
if GS_WARN:
    risks.append(f"Quy trình: {len(GS_WARN)} PR chưa có review của An lúc tạo báo cáo ({', '.join(GS_WARN)}); An review sau merge (check_structure: {GS_SUM}).")
for t_ in risks:
    d.add_paragraph(t_, style="List Bullet")
a.out.parent.mkdir(parents=True, exist_ok=True); d.save(a.out); print("saved", a.out)
