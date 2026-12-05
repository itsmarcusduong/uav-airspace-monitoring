#!/usr/bin/env python3
"""Bao cao cong viec dot W13 (1-2 trang) -> docx. So lieu doc tu file ket qua trong repo, khong nhap tay.

    python scripts/reporting/build_w13_work_report.py --out reports/w13/E1_W13_bao_cao_cong_viec.docx --close-pr <n>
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


DEMO = rj("results/W13/kaggle_run_30/w13_demo/demo_index.json")
ST30 = rj("results/W13/kaggle_run_30/w13_demo/stage_status.json")
IN30 = rj("results/W13/kaggle_run_30/w13_demo/inputs.json")
FX = rj("results/W13/e2e/e2e_fixture_results.json")
MN = rj("results/W13/e2e/e2e_w13_manual.json")
TM10 = rj("results/W10/kaggle_run_24/w10_test/metrics/test_metrics.json")["point"]
if not (all(v["status"] == "OK" for v in ST30.values()) and ST30["alerts"]["r1_identical_run24"] and FX["summary"]["fail"] == [] and "FAIL" not in MN["summary"]):
    raise SystemExit("ket qua W13 khac noi dung bao cao - cap nhat builder")
EV = rj("Evidence/W13/test-results.json")
N_PYTEST = sum(1 for c in EV["checks"] if c["check"].startswith("pytest::"))
GS = (ROOT / "docs/status/W13_github_structure.md").read_text(encoding="utf-8")
GS_SUM = next(l for l in GS.splitlines() if l.startswith("FAIL:")).split(". Tạo")[0]
GS_WARN = [l.split("|")[2].strip() for l in GS.splitlines() if "| WARN |" in l]
CH6 = (ROOT / "docs/w13/chuong6_nhap_An.md").is_file()
DRIVE = "https://drive.google.com/drive/folders/171NhYkf0eJPcKczEuq2iaEfFq8Bi04z6"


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
PRS = [(223, "Quang", "ADR-0019, kế hoạch W13–W14, luật chọn video demo viết trước; script dựng bundle phát lại; An yêu cầu sửa 2 điểm rồi approve (#217)",
        ["59bd7220f2becebe39631519ff83beed7868e76a", "7e46d9b4c1f45c6738c4113843c2fecf7777ffd0", "7ba092178f47950be05376848b6b20335f9af9f4"], "8fe7a311e24d7c61394641e8f93d950d3ce1b3e5"),
       (224, "Quang", "job Kaggle run 30 (video demo từ bằng chứng run 24), notebook, Actions, test (#217)", ["dc93ed5cb9597a6b166cfdd37cb2fe2f8c365926"], "7e2c46009a570c5e7905e8c3d37ce8bee8cd54f6"),
       (226, "Quang", "kết quả run 30 và link Drive video (#217)", ["71124d46676a88c1e375e410cc42f8c8cc17326c"], "d2ecbf5d0b467271e96ab8e01ff38a82b2e6f02c")]
PRS += [(228, "An", "bản nháp Chương VI, mỗi số kèm tệp nguồn (#219); Quang đối chiếu và approve", ["0d3e510e6e955dff6b6fe778e4ee44ec4f828b0b", "5d318025e5f532eaa1f0ee06509817ba0ba5290c"], "1e9c95e37c92780006cbd615a114d915f7795b5c"),
        (229, "An", "đối chiếu hai video demo theo 5 tiêu chí chốt trước: bản thao tác tay là demo chính (#218)", ["8cebbaea29b6e61aa655b6c7e31ed7848d35cac1", "a69dd4ca2bcdcc142cd7f617360722a082def28b"], "cece9b6237c77d059c34c307f9542d18e3531057")]

para("BÁO CÁO CÔNG VIỆC ĐỢT TUẦN 13 — NHÓM E1", True, 13, WD_ALIGN_PARAGRAPH.CENTER)
para("Đề tài: Nghiên cứu và phát triển hệ thống phát hiện, phân loại và theo dõi UAV trong vùng trời sân bay dựa trên học sâu", False, 9.5, WD_ALIGN_PARAGRAPH.CENTER, True)
para("Đợt tuần 13 (05–06/12/2026, ADR-0019 đẩy W13–W14 lên sớm) — Milestone Tuan13: demo rehearsal và báo cáo. Tag không bắt buộc ở W13 (Đề cương mục 10); commit cuối tuần ghi ở mục 1. GVHD: TS. Nguyễn Tất Thắng. Sinh viên: Lê Ngọc An, Dương Minh Quang.")
para("1. GitHub: Issue / PR / commit cuối tuần (theo mẫu GVHD, ADR-0010)", True)
t = d.add_table(rows=1, cols=2); t.style = "Table Grid"
for i, h in enumerate(["Hạng mục", "Liên kết"]):
    c = t.rows[0].cells[i]; c.text = ""; r = c.paragraphs[0].add_run(h); r.bold = True; r.font.size = Pt(8); shade(c)


def row(label):
    cells = t.add_row().cells; cells[0].text = ""; r = cells[0].paragraphs[0].add_run(label); r.font.size = Pt(8)
    cells[1].text = ""; return cells[1].paragraphs[0]


p = row("Milestone / Issues")
add_link(p, "Milestone Tuan13", REPO + "/milestone/13", 8); plain(p, " · Issues #217–#220 (mỗi issue một sinh viên, một kết quả, đúng 1 assignee)", 8)
for num, who, desc, commits, merge in PRS:
    p = row(f"PR #{num} ({who})")
    add_link(p, f"#{num}", f"{REPO}/pull/{num}", 8); plain(p, f" {desc}. Commit ", 8)
    for i, full in enumerate(commits):
        add_link(p, full[:7], f"{REPO}/commit/{full}", 8)
        if i < len(commits) - 1:
            plain(p, ", ", 8)
    plain(p, "; merge ", 8); add_link(p, merge[:7], f"{REPO}/commit/{merge}", 8)
p = row("PR chốt tuần")
add_link(p, f"#{a.close_pr}", f"{REPO}/pull/{a.close_pr}", 8); plain(p, " kết quả E2E, script quay dashboard, báo cáo, v0.13, Evidence/W13, README (#220)", 8)
p = row("Review chéo")
plain(p, "An: request changes rồi approve #223 trước khi chạy run 30; chạy tay độc lập các ca E2E (#218); review sau merge #224, #226; review #227. Quang: đối chiếu từng số và approve #228 (Chương VI), #229 (đối chiếu video). " + (f"{', '.join(GS_WARN)}: chưa có review chính thức của An lúc tạo báo cáo (review sau merge vẫn ghi nhận được)." if GS_WARN else ""), 8)
p = row("Commit cuối tuần")
plain(p, f"commit merge PR #{a.close_pr} vào main (SHA ghi ở issue #220 sau khi merge). Tag không bắt buộc ở W13; tag tiếp theo là w14", 8)
p = row("check_structure.py --weeks 13")
plain(p, f"{GS_SUM}. File: docs/status/W13_github_structure.md", 8)
widths(t, [3.4, 14.0])
d.add_paragraph().paragraph_format.space_after = Pt(0)

para("2. Phân chia công việc", True)
table(["Issue", "Nội dung", "Phụ trách", "Review", "Trạng thái"],
      [["#217 W13-01", "Video demo hệ thống cuối (run 30), bundle dashboard, video thao tác dashboard", "Quang", "An", "Xong: run 30 PASS, 4 video trên Drive"],
       ["#218 W13-02", "Tập dượt đầu-cuối: chạy tay các ca E2E W8 trên dashboard", "An", "Quang", f"Xong: PASS {MN['summary'].get('PASS', 0)}, chưa kiểm được {MN['summary'].get('CHUA_KIEM_DUOC_W8', 0)}, FAIL 0"],
       ["#219 W13-03", "Bản nháp Chương VI: kết quả, hạn chế, hướng phát triển", "An", "Quang", "Xong, ghép vào v0.13" if CH6 else "Chưa có"],
       ["#220 W13-04", "Báo cáo W13, v0.13, Evidence/W13, README", "Quang", "An", f"Bản nộp (PR #{a.close_pr})"]],
      [1.8, 7.2, 1.5, 1.3, 5.6], size=8)

para("3. Planned – Done – Evidence – Problems – Next", True)
table(["Planned", "Done", "Evidence", "Problems", "Next (W14)"],
      [["Luật chọn video demo viết trước, An duyệt; video demo với hệ thống cuối; tập dượt E2E; Chương VI (An); v0.13",
        "Run 30 PASS: R1 tính lại trùng run 24; 4 video H.264 trên Drive; bundle dashboard; E2E: tự động 8/8, An chạy tay 9 PASS, 0 FAIL; Chương VI ghép vào v0.13",
        "results/W13/ (kaggle_run_30, e2e); docs/w13/; Evidence/W13/; reports/w13/; Drive demo/W13",
        "Plan ban đầu ghi nhầm phạm vi Drone test (An bắt được); một commit sửa nhầm tệp đã khóa (đã trả lại, freeze PASS); 5 ca E2E không kiểm được ở chế độ phát lại",
        "Release v1.0 (Latest), tag w14, quyển v1.0, README cuối"]],
      [3.4, 4.4, 3.4, 3.4, 2.8], size=8)

para("4. Kết quả đo và minh chứng (hệ thống đã khóa ở W11 không đổi)", True)
n_pass = sum(c["status"] == "PASS" for c in EV["checks"])
table(["Chỉ số", "Giá trị", "Nguồn"],
      [["Run 30 (Actions 47510432876, commit " + IN30["commit"][:7] + ")", f"Tất cả bước OK; {ST30['alerts']['r1_events']} sự kiện R1 tính lại trùng events.sqlite run 24; 4 video, số frame ffprobe = video gốc, H.264", "results/W13/kaggle_run_30/w13_demo/"],
       ["Video chọn theo luật", "; ".join(f"luật {x['rule_no']}: {x['video_id']}" for x in DEMO), "demo_index.json"],
       ["Hệ thống trong demo (test, run 24)", f"mAP@0.5 {vn(TM10['mAP50'])}; AP@0.5 Drone {vn(TM10['AP50_Drone'])}; P/R Drone {vn(TM10['Drone_P'])}/{vn(TM10['Drone_R'])}; event recall R1 {vn(TM10['R1_event_recall'], 1)}", "results/W10/kaggle_run_24/w10_test/metrics/test_metrics.json"],
       ["E2E fixture tự động (commit " + FX["commit"] + ")", f"PASS {len(FX['summary']['pass'])}/8, FAIL 0", "results/W13/e2e/e2e_fixture_results.json"],
       ["E2E An chạy tay (#218)", f"PASS {MN['summary'].get('PASS', 0)} (E2E-01–07, 09, 13b); chưa kiểm được ở chế độ phát lại {MN['summary'].get('CHUA_KIEM_DUOC_W8', 0)} (08, 10, 11, 12, 13 gốc); FAIL 0", "results/W13/e2e/e2e_w13_manual.json"],
       ["Kiểm tra Evidence/W13", f"{n_pass}/{len(EV['checks'])} PASS (gồm tính lại cảnh báo và luật chọn video ngoài Kaggle); pytest {N_PYTEST} test; freeze --check PASS", "Evidence/W13/test-results.json"]],
      [3.6, 10.0, 3.8], size=8)

para("5. Dataset card / model card", True)
para("Hệ thống không đổi so với W11 (data/manifests/freeze_w11.json). Video demo lấy từ tập test Svanström (CC0) đã mở một lần ở W10; run 30 chỉ đọc bằng chứng đã lưu, không suy luận lại và không mở test lần nữa.")
para("6. Demo/video", True)
p = d.add_paragraph(); plain(p, "Drive demo/W13: ", 10); add_link(p, DRIVE, DRIVE, 10)
plain(p, ". Gồm 4 video overlay (luật 1–4) và hai video thao tác dashboard. Lê Ngọc An đối chiếu hai bản theo 5 tiêu chí chốt trước (PR #229): hai bản hòa 4–4, cùng đạt hai tiêu chí bắt buộc, nên theo luật hòa bản thao tác tay của An là demo chính; bản Quang quay tự động bằng Playwright (scripts/demo/record_dashboard_w13.js) là bằng chứng dựng lại được.", 10)
para("7. Vấn đề và rủi ro (trung thực)", True)
risks = ["Demo chạy ở chế độ phát lại kết quả đã tính, không phải chạy trực tiếp: video cho thấy chức năng, không chứng minh hiệu năng thời gian thực (hiệu năng xem benchmark W11). Các ca E2E-08, 10, 11, 12 chưa kiểm được.",
         "Ca lỗi V_AIRPLANE_035 được đưa vào demo có chủ đích: detector gán lớp Drone cho chính chiếc máy bay (track 8: 46/47 frame, track 9: 33/35 frame) nên R1 cảnh báo sai; luật R1 không sửa được nhầm lớp kéo dài.",
         "Quy trình: kế hoạch ban đầu ghi nhầm “17 video Drone” (chỉ 11 được chấm vì 6 video bị loại do nhãn sai); một commit trên nhánh #223 sửa nhầm hai tệp đã khóa, phát hiện bằng kiểm tra freeze và trả lại trước khi An duyệt.",
         "Lịch: W14 (06/12) còn release v1.0, tag w14 và quyển v1.0."]
if GS_WARN:
    risks.append(f"Quy trình: {len(GS_WARN)} PR chưa có review chính thức của An lúc tạo báo cáo ({', '.join(GS_WARN)}); check_structure: {GS_SUM}.")
for t_ in risks:
    d.add_paragraph(t_, style="List Bullet")
a.out.parent.mkdir(parents=True, exist_ok=True); d.save(a.out); print("saved", a.out)
