#!/usr/bin/env python3
"""Bao cao cong viec dot W14 (release) (1-2 trang) -> docx. So lieu doc tu file ket qua trong repo, khong nhap tay.

    python scripts/reporting/build_w14_work_report.py --out reports/w14/E1_W14_bao_cao_cong_viec.docx --close-pr <n>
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


TM10 = rj("results/W10/kaggle_run_24/w10_test/metrics/test_metrics.json")["point"]
BS11 = rj("results/W11/benchmark/benchmark_summary.json")
EV = rj("Evidence/W14/test-results.json")
N_PYTEST = sum(1 for c in EV["checks"] if c["check"].startswith("pytest::"))
GS = (ROOT / "docs/status/W14_github_structure.md").read_text(encoding="utf-8")
GS_SUM = next(l for l in GS.splitlines() if l.startswith("FAIL:")).split(". Tạo")[0]
GS_WARN = [l.split("|")[2].strip() for l in GS.splitlines() if "| WARN |" in l]
DRIVE = "https://drive.google.com/drive/folders/171NhYkf0eJPcKczEuq2iaEfFq8Bi04z6"
VID_AN = "https://drive.google.com/file/d/1t11MB7hr_CfbIZdswp6yqutiIuOlakAZ/view"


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






para("BÁO CÁO CÔNG VIỆC ĐỢT TUẦN 14 (RELEASE CUỐI) — NHÓM E1", True, 13, WD_ALIGN_PARAGRAPH.CENTER)
para("Đề tài: Nghiên cứu và phát triển hệ thống phát hiện, phân loại và theo dõi UAV trong vùng trời sân bay dựa trên học sâu", False, 9.5, WD_ALIGN_PARAGRAPH.CENTER, True)
para("Đợt tuần 14 (06/12/2026, ADR-0019) — Milestone Tuan14: release cuối. Tag w14 bắt buộc (Đề cương mục 10), release v1.0 đính hai PDF. GVHD: TS. Nguyễn Tất Thắng. Sinh viên: Lê Ngọc An, Dương Minh Quang.")
para("1. GitHub: Issue / PR / tag (theo mẫu GVHD, ADR-0010)", True)
t = d.add_table(rows=1, cols=2); t.style = "Table Grid"
for i, h in enumerate(["Hạng mục", "Liên kết"]):
    c = t.rows[0].cells[i]; c.text = ""; r = c.paragraphs[0].add_run(h); r.bold = True; r.font.size = Pt(8); shade(c)


def row(label):
    cells = t.add_row().cells; cells[0].text = ""; r = cells[0].paragraphs[0].add_run(label); r.font.size = Pt(8)
    cells[1].text = ""; return cells[1].paragraphs[0]


p = row("Milestone / Issues")
add_link(p, "Milestone Tuan14", REPO + "/milestone/14", 8); plain(p, " · Issues #221 (Quang: release, quyển v1.0), #222 (An: review cuối)", 8)
p = row("PR chốt tuần")
add_link(p, f"#{a.close_pr}", f"{REPO}/pull/{a.close_pr}", 8); plain(p, " Phụ lục A–E, quyển v1.0, Evidence/W14, README cuối, báo cáo W14 (#221)", 8)
p = row("Tag / release")
add_link(p, "w14", f"{REPO}/releases/tag/w14", 8); plain(p, f" tại commit merge PR #{a.close_pr}; release v1.0 (Latest) đính hai PDF: báo cáo W14 và quyển v1.0", 8)
p = row("Review chéo")
plain(p, "An: review cuối toàn quyển và release (#222). " + (f"{', '.join(GS_WARN)}: chưa có review chính thức của An lúc tạo báo cáo." if GS_WARN else ""), 8)
p = row("check_structure.py --weeks 14")
plain(p, f"{GS_SUM}. File: docs/status/W14_github_structure.md", 8)
widths(t, [3.4, 14.0])
d.add_paragraph().paragraph_format.space_after = Pt(0)

para("2. Phân chia công việc", True)
table(["Issue", "Nội dung", "Phụ trách", "Review", "Trạng thái"],
      [["#221 W14-01", "Phụ lục A–E, quyển v1.0, Evidence/W14, README cuối, báo cáo W14, release v1.0 và tag w14", "Quang", "An", f"Bản nộp (PR #{a.close_pr})"],
       ["#222 W14-02", "Review cuối toàn quyển và release: đối chiếu số với Evidence, kiểm link", "An", "Quang", "Theo PR chốt tuần"]],
      [1.8, 7.2, 1.5, 1.3, 5.6], size=8)

para("3. Planned – Done – Evidence – Problems – Next", True)
table(["Planned", "Done", "Evidence", "Problems", "Next"],
      [["Quyển v1.0 (phụ lục, rà soát), README cuối, release v1.0, tag w14",
        "Phụ lục A–E sinh từ tệp trong kho; Evidence/W14 kiểm 13 tuần Evidence còn nguyên, đủ báo cáo, README không dẫn tới tệp không tồn tại",
        "reports/w14/; Evidence/W14/; release v1.0",
        "Không chạy thêm thí nghiệm; các hạn chế ở Chương VI giữ nguyên",
        "Bảo vệ đồ án; hướng phát triển ở mục 6.3"]],
      [3.4, 4.4, 3.4, 3.4, 2.8], size=8)

para("4. Kết quả cuối của hệ thống (đã báo cáo ở các tuần trước, nhắc lại để tổng hợp)", True)
n_pass = sum(c["status"] == "PASS" for c in EV["checks"])
tm = BS11["timing"]
table(["Chỉ số", "Giá trị", "Nguồn"],
      [["Detection trên test (32 video, mở một lần ở W10)", f"mAP@0.5 {vn(TM10['mAP50'])}; AP@0.5 Drone {vn(TM10['AP50_Drone'])}; P/R Drone {vn(TM10['Drone_P'])}/{vn(TM10['Drone_R'])}", "results/W10/kaggle_run_24/w10_test/metrics/test_metrics.json"],
       ["Tracking và cảnh báo trên test", f"track recall gộp {vn(TM10['track_recall_pooled'])}; event recall R1 {vn(TM10['R1_event_recall'], 1)}", "nt"],
       ["Tốc độ C0 trên test (Tesla T4)", f"{vn(tm['fps_median'], 1)} FPS trung vị; p95 {vn(tm['p95_total_median'], 1)} ms (NFR1: ≥ 15 FPS, ≤ 500 ms)", "results/W11/benchmark/benchmark_summary.json"],
       ["Kiểm tra Evidence/W14", f"{n_pass}/{len(EV['checks'])} PASS; pytest {N_PYTEST} test; freeze --check PASS", "Evidence/W14/test-results.json"]],
      [3.6, 10.0, 3.8], size=8)

para("5. Dataset card / model card", True)
para("Không đổi so với W11 (data/manifests/freeze_w11.json). Phụ lục C của quyển v1.0 tổng hợp giấy phép và cách dùng từng nguồn dữ liệu.")
para("6. Demo/video", True)
p = d.add_paragraph(); plain(p, "Drive demo/W13: ", 10); add_link(p, DRIVE, DRIVE, 10)
plain(p, " (4 video overlay và hai video thao tác dashboard; demo chính là bản thao tác tay của Lê Ngọc An: ", 10); add_link(p, VID_AN, VID_AN, 10); plain(p, ").", 10)
para("7. Vấn đề và rủi ro (trung thực)", True)
risks = ["Release v1.0 không thêm thí nghiệm mới; các hạn chế ở Chương VI (độ bền, ngoài phân phối, phạm vi test ban ngày ba sân bay, demo phát lại) vẫn còn nguyên.",
         "Tag và release phải tạo bằng trình duyệt hoặc GitHub Desktop (proxy chặn API); hai PDF do Quang tự đính."]
if GS_WARN:
    risks.append(f"Quy trình: {len(GS_WARN)} PR chưa có review chính thức của An lúc tạo báo cáo ({', '.join(GS_WARN)}); check_structure: {GS_SUM}.")
for t_ in risks:
    d.add_paragraph(t_, style="List Bullet")
a.out.parent.mkdir(parents=True, exist_ok=True); d.save(a.out); print("saved", a.out)
