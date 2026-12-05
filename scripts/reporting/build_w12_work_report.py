#!/usr/bin/env python3
"""Bao cao cong viec dot W12 (1-2 trang) -> docx. So lieu doc tu file ket qua trong repo, khong nhap tay.

    python scripts/reporting/build_w12_work_report.py --out reports/w12/E1_W12_bao_cao_cong_viec.docx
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
ap = argparse.ArgumentParser(); ap.add_argument("--out", type=Path, required=True)
ap.add_argument("--close-pr", type=int, required=True, help="so PR chot tuan"); a = ap.parse_args()


def rj(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


AB = rj("results/W12/ablation/ablation_summary.json")
SEL = rj("results/W12/uavdb/uavdb_selection.json")
IN28 = rj("results/W12/kaggle_run_28/w12_ablation/inputs.json")
V = AB["variants"]; B0 = AB["B0"]["point"]; CD = SEL["candidates"]
if not (AB["gate_B0_vs_run17"]["pass"] and SEL["choice"] == "U0" and not SEL["shared_groups_val_test"]):
    raise SystemExit("ket qua W12 khac noi dung bao cao - cap nhat builder")
EV = rj("Evidence/W12/test-results.json")
N_PYTEST = sum(1 for c in EV["checks"] if c["check"].startswith("pytest::"))
GS = (ROOT / "docs/status/W12_github_structure.md").read_text(encoding="utf-8")
GS_SUM = next(l for l in GS.splitlines() if l.startswith("FAIL:")).split(". Tạo")[0]
GS_WARN = [l.split("|")[2].strip() for l in GS.splitlines() if "| WARN |" in l]


def dd(c, k, n=3):
    x = V[c]["delta"][k]
    return f"{'+' if x['delta'] > 0 else ''}{vn(x['delta'], n)} [{vn(x['ci95'][0], n)}; {vn(x['ci95'][1], n)}]"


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
PRS = [(210, "Quang", "kế hoạch và luật W12 viết trước: ablation val, UAVDB chọn trên val (#205); An approve", ["cedff4c31b16464a0ba328d398cb7c0212ee9223", "0d3d383f067d14c4b070157f9aa2603666418171"], "6719cc4cdf46663f8be00a25bf1320f82e1438bb"),
       (211, "Quang", "build_evidence chỉ cho phép vắng đúng tệp đã liệt kê (góp ý của An ở #204) (#206)", ["1403eefa4ccde37d66d9573b60a0cca9ba81eb46"], "15bfb9cf11b0e3888b89251ff35998d7fd703f06"),
       (212, "Quang", "job run 28, run 29, script tính lại ngoài Kaggle, notebook, Actions, test (#205, #206)", ["6da28d877ff7022a92871ea9836a5be03535ebaa"], "4504acefe8f2d815288401c29e747242ae6cfe19"),
       (213, "Quang", "kết quả run 28: ablation val, cổng B0, bootstrap ghép cặp (#205)", ["583d6d7c43e93a5e813ddbc8fbc9830f9e57f208"], "8a944a9d5da845391731e12d5ba9c91865823a6b"),
       (214, "Quang", "kết quả run 29a: UAVDB val, luật B.4 giữ U0, không chạy test (#206)", ["6854a7d44da58701f0a5b9b8959856f460edc797"], "f6803037b42eee77e52ed709ac179c1db8d7275c"),
       (215, "An", "nháp phân tích ablation mục 5.4.12 (#208)", ["2160e1b2b7cad77128bfe2aaa725ea88ab440d93"], "d3a484d2166c7b3b1273284cef025136ad245faf")]

para("BÁO CÁO CÔNG VIỆC ĐỢT TUẦN 12 — NHÓM E1", True, 13, WD_ALIGN_PARAGRAPH.CENTER)
para("Đề tài: Nghiên cứu và phát triển hệ thống phát hiện, phân loại và theo dõi UAV trong vùng trời sân bay dựa trên học sâu", False, 9.5, WD_ALIGN_PARAGRAPH.CENTER, True)
para("Đợt tuần 12 (06–07/12/2026, lịch rút gọn ADR-0017; làm sớm từ 05/12) — Milestone Tuan12: hoàn thiện thực nghiệm/ablation. Tag không bắt buộc ở W12 (Đề cương mục 10); commit cuối tuần ghi ở mục 1. GVHD: TS. Nguyễn Tất Thắng. Sinh viên: Lê Ngọc An, Dương Minh Quang.")
para("1. GitHub: Issue / PR / commit cuối tuần (theo mẫu GVHD, ADR-0010)", True)
t = d.add_table(rows=1, cols=2); t.style = "Table Grid"
for i, h in enumerate(["Hạng mục", "Liên kết"]):
    c = t.rows[0].cells[i]; c.text = ""; r = c.paragraphs[0].add_run(h); r.bold = True; r.font.size = Pt(8); shade(c)


def row(label):
    cells = t.add_row().cells; cells[0].text = ""; r = cells[0].paragraphs[0].add_run(label); r.font.size = Pt(8)
    cells[1].text = ""; return cells[1].paragraphs[0]


p = row("Milestone / Issues")
add_link(p, "Milestone Tuan12", REPO + "/milestone/12", 8); plain(p, " · Issues #205–#209 (mỗi issue một sinh viên, một kết quả, đúng 1 assignee)", 8)
for num, who, desc, commits, merge in PRS:
    p = row(f"PR #{num} ({who})")
    add_link(p, f"#{num}", f"{REPO}/pull/{num}", 8); plain(p, f" {desc}. Commit ", 8)
    for i, full in enumerate(commits):
        add_link(p, full[:7], f"{REPO}/commit/{full}", 8)
        if i < len(commits) - 1:
            plain(p, ", ", 8)
    plain(p, "; merge ", 8); add_link(p, merge[:7], f"{REPO}/commit/{merge}", 8)
p = row("PR chốt tuần")
add_link(p, f"#{a.close_pr}", f"{REPO}/pull/{a.close_pr}", 8); plain(p, " báo cáo, v0.12, Evidence/W12, README (#209)", 8)
p = row("Review chéo")
plain(p, "An: approve #210 (luật W12) trước mọi job; review sau merge approve #211. Quang: đối chiếu từng số và approve #215 (nháp 5.4.12 của An). " + (f"{', '.join(GS_WARN)}: chưa có review chính thức của An lúc tạo báo cáo (review sau merge vẫn ghi nhận được)." if GS_WARN else ""), 8)
p = row("Commit cuối tuần")
plain(p, f"commit merge PR #{a.close_pr} vào main (SHA ghi ở issue #209 sau khi merge). Tag không bắt buộc ở W12; tag tiếp theo là w14", 8)
p = row("check_structure.py --weeks 12")
plain(p, f"{GS_SUM}. File: docs/status/W12_github_structure.md", 8)
widths(t, [3.4, 14.0])
d.add_paragraph().paragraph_format.space_after = Pt(0)

para("2. Phân chia công việc", True)
table(["Issue", "Nội dung", "Phụ trách", "Review", "Trạng thái"],
      [["#205 W12-01", "Luật W12; ablation một yếu tố trên val (run 28)", "Quang", "An", "Xong: cổng B0 đạt; P0 kém hơn có ý nghĩa; P1, T1 không khác"],
       ["#206 W12-02", "Ablation suy luận UAVDB (run 29a); kiểm tra tệp vắng mặt trong Evidence", "Quang", "An", "Xong: luật B.4 giữ U0, không chạy test UAVDB"],
       ["#207 W12-03", "Duyệt luật W12 trước khi chạy; kiểm chồng lấn nhóm camera val/test UAVDB", "An", "Quang", "Xong: approve #210; val/test không chung nhóm"],
       ["#208 W12-04", "Phân tích ablation, nháp mục 5.4.12", "An", "Quang", "Xong (PR #215, ghép vào v0.12)"],
       ["#209 W12-05", "Báo cáo W12, v0.12, Evidence/W12, README", "Quang", "An", f"Bản nộp (PR #{a.close_pr})"]],
      [1.8, 7.2, 1.5, 1.3, 5.6], size=8)

para("3. Planned – Done – Evidence – Problems – Next", True)
table(["Planned", "Done", "Evidence", "Problems", "Next (W13)"],
      [["Luật W12 viết trước và An duyệt; ablation một yếu tố trên val; ablation suy luận UAVDB chọn trên val; phân tích (An)",
        f"Run 28 và 29a PASS, tính lại ngoài Kaggle khớp. Không biến thể nào tốt hơn B0 có ý nghĩa; NMS 0,7 kém hơn rõ. UAVDB: luật giữ U0, không chạy test",
        "results/W12/ (ablation/, uavdb/, kaggle_run_28, kaggle_run_29a); docs/w12/; Evidence/W12/; reports/w12/",
        "Ngưỡng hòa 0,01 thô khi AP gần 0; chia ô không đạt NFR1 do chạy từng ô; run 29a phải chạy tay",
        "Video demo với hệ thống cuối, hoàn thiện Chương V–VI (W13); release v1.0, tag w14"]],
      [3.4, 4.4, 3.4, 3.4, 2.8], size=8)

para("4. Kết quả đo (val; hệ thống đã khóa ở W11 không đổi; chỉ báo cáo)", True)
g = AB["gate_B0_vs_run17"]
n_pass = sum(c["status"] == "PASS" for c in EV["checks"])
a0 = V["A0"]["delta"]["fa_per_hour_nondrone"]
table(["Chỉ số", "Giá trị", "Nguồn"],
      [["Cổng B0 so với run 17 (val)", f"{th(g['matched'])}/{th(g['track_rows_run17'])} dòng track, {g['events_e1pipe']}/{g['events_run17']} sự kiện R1 → đạt", "results/W12/ablation/ablation_summary.json"],
       ["B0 trên val (38 video)", f"AP@0.5 Drone {vn(B0['AP50_Drone'])}; P/R Drone {vn(B0['Drone_P'])}/{vn(B0['Drone_R'])}; ID switch {vn(B0['idsw_per_1000_gt_frames'], 2)}/1000 frame GT; event recall R1 {vn(B0['R1_event_recall'], 1)}", "nt"],
       ["P0: NMS cùng lớp 0,7 (Δ [CI 95%])", f"ID switch {dd('P0', 'idsw_per_1000_gt_frames', 2)}; Drone P {dd('P0', 'Drone_P')}; AP@0.5 Drone {dd('P0', 'AP50_Drone')}: kém hơn có ý nghĩa. mAP@0.5:0.95 {dd('P0', 'mAP50_95')}: hòa (< 0,01)", "nt"],
       ["P1: NMS không xét lớp; T1: BoT-SORT-e1", f"Không khác có ý nghĩa. P1 ID switch {dd('P1', 'idsw_per_1000_gt_frames', 2)}; T1 ID switch {dd('T1', 'idsw_per_1000_gt_frames', 2)}", "nt"],
       ["A0: R0 so với R1 (cùng track B0)", f"Event recall như nhau ({vn(V['A0']['point']['event_recall']['R0'], 1)}); cảnh báo sai/giờ trên video không Drone +{vn(a0['delta'], 1)} [{vn(a0['ci95'][0], 1)}; {vn(a0['ci95'][1], 1)}] với R0", "nt"],
       ["UAVDB val (run 29a, 2.720 ảnh)", f"AP@0.5 Drone U0 {vn(CD['U0']['AP50_Drone'], 4)} / U1 {vn(CD['U1']['AP50_Drone'], 4)} / U2 {vn(CD['U2']['AP50_Drone'], 4)}; ảnh/s {vn(CD['U0']['throughput_img_s'], 1)} / {vn(CD['U1']['throughput_img_s'], 1)} / {vn(CD['U2']['throughput_img_s'], 2)}. U2 không đạt NFR1; U1 hòa → giữ U0, không chạy test", "results/W12/uavdb/uavdb_selection.json"],
       ["Recall không xét lớp UAVDB (chẩn đoán)", f"U0 {vn(CD['U0']['any_class_R_at_0.25_diagnostic'], 3)} → U2 {vn(CD['U2']['any_class_R_at_0.25_diagnostic'], 3)}, trong khi recall Drone U2 {vn(CD['U2']['Drone_R_at_0.25'], 3)} (thăm dò, không dùng để chọn)", "nt"],
       ["Kiểm tra Evidence/W12", f"{n_pass}/{len(EV['checks'])} PASS (gồm tính lại ablation có bootstrap và luật chọn UAVDB ngoài Kaggle); pytest {N_PYTEST} test; freeze --check PASS", "Evidence/W12/test-results.json"]],
      [3.6, 10.0, 3.8], size=8)

para("5. Dataset card / model card", True)
para(f"Hệ thống không đổi so với W11 (data/manifests/freeze_w11.json): e1-yolo-v1 YOLO11n s20261030 (weights SHA-256 {IN28['weights_sha256'][:12]}…), C0, ByteTrack-e1, center_hex, R1. Ablation dùng 38 video val Svanström (danh sách run 17); không dùng test. UAVDB: split val, chỉ đánh giá nội bộ, không huấn luyện, không lưu ảnh (#188).")
para("6. Demo/video", True)
para("W12 không thêm video demo. Video demo với hệ thống cuối làm ở W13 (demo rehearsal).")
para("7. Vấn đề và rủi ro (trung thực)", True)
risks = ["Ablation một seed trên 38 video val: “không khác có ý nghĩa” (P1, T1) là chưa đủ bằng chứng, không phải bằng nhau. Chỉ số cảnh báo sai mỗi giờ có CI rộng vì thời lượng video không Drone trên val ngắn.",
         f"Ngưỡng hòa tuyệt đối 0,01 thô khi AP gần 0: U1 cao hơn U0 khoảng 90 lần theo tỷ lệ nhưng vẫn là hòa theo luật đã đặt. Chia ô (U2) chạy từng ô với batch 1 nên chỉ {vn(CD['U2']['throughput_img_s'], 2)} ảnh/s; gộp ô thành batch là hướng phát triển, chưa thử.",
         "Run 29a: bản Actions xếp hàng khoảng 48 phút khi GPU đang chạy run 28 rồi bị huỷ; Quang chạy tay cùng commit, Output lấy bằng job fetch. Không có số nào từ bản bị huỷ.",
         "Lịch còn W13 (08/12) và W14 (09/12): demo, hoàn thiện quyển, release v1.0."]
if GS_WARN:
    risks.append(f"Quy trình: {len(GS_WARN)} PR chưa có review chính thức của An lúc tạo báo cáo ({', '.join(GS_WARN)}); check_structure: {GS_SUM}.")
for t_ in risks:
    d.add_paragraph(t_, style="List Bullet")
a.out.parent.mkdir(parents=True, exist_ok=True); d.save(a.out); print("saved", a.out)
