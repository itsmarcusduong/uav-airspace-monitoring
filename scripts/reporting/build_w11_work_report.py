#!/usr/bin/env python3
"""Bao cao cong viec dot W11 (1-2 trang) -> docx. So lieu doc tu file ket qua trong repo, khong nhap tay.

    python scripts/reporting/build_w11_work_report.py --out reports/w11/E1_W11_bao_cao_cong_viec.docx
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
ap.add_argument("--tag-sha", default="", help="SHA commit gan tag w11 (de trong neu chua tao)")
ap.add_argument("--close-pr", type=int, required=True, help="so PR chot tuan"); a = ap.parse_args()


def rj(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


BS = rj("results/W11/benchmark/benchmark_summary.json")
RS = rj("results/W11/robustness/robustness_summary.json")
OU = rj("results/W11/kaggle_run_27d/w11_ood/uavdb/ood_metrics.json")
OA = rj("results/W11/kaggle_run_27c/w11_ood/antiuav300/ood_metrics.json")
XU = rj("results/W11/ood/ood_explore_uavdb.json")
XA = rj("results/W11/ood/ood_explore_antiuav300.json")
FZ = rj("data/manifests/freeze_w11.json")
S27C = rj("results/W11/kaggle_run_27c/w11_ood/stage_status.json")["antiuav300"]
C = RS["codes"]; CL = C["clean"]["point"]
SIG = [k for k, x in C.items() if k != "clean" and x["paired"]["AP50_Drone"]["significant_degradation"]]
if not (BS["gate"]["pass"] and BS["nfr1"]["pass"] and BS["stability"]["pass"] and RS["gate_clean_vs_run24"]["pass"] and len(SIG) == 10):
    raise SystemExit("ket qua W11 khac noi dung bao cao - cap nhat builder")
EV = rj("Evidence/W11/test-results.json")
N_PYTEST = sum(1 for c in EV["checks"] if c["check"].startswith("pytest::"))
GS = (ROOT / "docs/status/W11_github_structure.md").read_text(encoding="utf-8")
GS_SUM = next(l for l in GS.splitlines() if l.startswith("FAIL:")).split(". Tạo")[0]
GS_WARN = [l.split("|")[2].strip() for l in GS.splitlines() if "| WARN |" in l]
TAG_SHA = a.tag_sha


def dci(k, m="AP50_Drone", n=3):
    lo, hi = C[k]["paired"][m]["delta_ci95"]
    return f"{vn(C[k]['point'][m] - CL[m], n)} [{vn(lo, n)}; {vn(hi, n)}]"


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
PRS = [(191, "Quang", "kế hoạch và luật đặt trước W11: feature freeze, benchmark, độ bền, OOD (#185–#187)", ["f883e710102ffc19b27d0c61ff9c422fe39f3301"], "0dab6776268363dd75a3508b8b576bcd9eaac59f"),
       (193, "Quang", "job OOD run 27 (UAVDB, Anti-UAV300 RGB), license #188, G1/G2 (#187)", ["33f868d42cd84fa9e2c178b8c68069a18a154638"], "11f14008efd299aa3097b33ff604f3ed18ea5d2d"),
       (194, "Quang", "exist = 1 mà hộp hỏng là lỗi, G3 (review của An ở #193)", ["28b09aa137c31c9d56d1896d94c4436b4fbb2394"], "11f3536c99882db7afa838280ed82b4806c658ab"),
       (196, "Quang", "kết quả run 26 (benchmark test) và run 25 (độ bền, ghép cặp) (#186, #187)", ["c237953b9eb422e38c36740a8bb4b8cd3e3f9ce4", "66e42523f73c093cede672762212c7c903bd0d9f"], "e38b05976f81ff3f7cbda60ef74555d6d77bd222"),
       (197, "Quang", "Anti-UAV300 tải tay → bản con có manifest SHA-256, job run 27c, G4 (#187)", ["99f65692f65fe65cfd87b8107c311453203e2a13"], "0c850378998cb1d2f25fa0431f90c38d553211e9"),
       (198, "Quang", "đọc UAVDB theo cấu trúc zip thật, G5, run 27d (#187)", ["5570fe5ee90e61266c27c45f3493d2285fdff76b"], "656c22bb182966eb1fe860d3bf96be21eddbad68"),
       (199, "Quang", "G6: loại 25 frame Anti-UAV300 nhãn hỏng; exist phải đúng 0/1 (#187)", ["0956ad93db3f95b98cd661d85480c35bcb4a60eb", "54de34cb1c667510a2a2b3346197caa9ffdb630d"], "616c2ca228b6ed33406cfb15d17cb4a14603eebc"),
       (201, "Quang", "kết quả OOD UAVDB run 27d + thăm dò; run 27/27b FAILED (#187)", ["37cc3995ee61bd76164ec1fae23c69513a34c916"], "7dea2b8ac9e2aba3d4096a5e1132c78efd1b59c4"),
       (202, "An", "phân tích độ bền và OOD, nháp mục 5.4.11 (#189)", ["69ce549052877c3e0ee4b8e66362ae62467d2243", "ff9db10abe39124d43c6a8e88aba26b0466fc554"], "9d6a77a1f9c69741982c3bb7eeec69e960866460"),
       (203, "Quang", "kết quả OOD Anti-UAV300 run 27c + thăm dò (#187)", ["40679c220c423eb7bec96034e9ad1eabb392dbf8"], "df15394f05dccc0f7887ee37d8617452014c063f")]
SMALL = [(192, "commons_download không nuốt lỗi"), (195, "notebook OOD chọn nguồn"), (200, "Actions báo đỏ khi Output FAILED")]

para("BÁO CÁO CÔNG VIỆC ĐỢT TUẦN 11 — NHÓM E1", True, 13, WD_ALIGN_PARAGRAPH.CENTER)
para("Đề tài: Nghiên cứu và phát triển hệ thống phát hiện, phân loại và theo dõi UAV trong vùng trời sân bay dựa trên học sâu", False, 9.5, WD_ALIGN_PARAGRAPH.CENTER, True)
para("Đợt tuần 11 (03–05/12/2026, lịch rút gọn ADR-0017) — Milestone Tuan11: robustness + feature freeze + benchmark cố định; tag bắt buộc w11 (Đề cương mục 10). GVHD: TS. Nguyễn Tất Thắng. Sinh viên: Lê Ngọc An, Dương Minh Quang.")
para("1. GitHub: Issue / PR / Tag (theo mẫu GVHD, ADR-0010)", True)
t = d.add_table(rows=1, cols=2); t.style = "Table Grid"
for i, h in enumerate(["Hạng mục", "Liên kết"]):
    c = t.rows[0].cells[i]; c.text = ""; r = c.paragraphs[0].add_run(h); r.bold = True; r.font.size = Pt(8); shade(c)


def row(label):
    cells = t.add_row().cells; cells[0].text = ""; r = cells[0].paragraphs[0].add_run(label); r.font.size = Pt(8)
    cells[1].text = ""; return cells[1].paragraphs[0]


p = row("Milestone / Issues")
add_link(p, "Milestone Tuan11", REPO + "/milestone/11", 8); plain(p, " · Issues #185–#190 (mỗi issue một sinh viên, một kết quả, đúng 1 assignee)", 8)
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
p = row("PR chốt tuần")
add_link(p, f"#{a.close_pr}", f"{REPO}/pull/{a.close_pr}", 8); plain(p, " báo cáo, v0.11, Evidence/W11, README, license_matrix (#190)", 8)
p = row("Review chéo")
plain(p, "An: approve #191 (luật W11) trước mọi job; nhận xét #192–#196, #199–#201, #203 (yêu cầu sửa 2 lỗi đọc nhãn Anti-UAV ở #193, #194 và cho Actions báo đỏ khi Output FAILED, đã sửa ở #194, #199, #200); đồng ý G6 khi review sau merge. Quang: review #202 hai vòng (yêu cầu sửa 4 điểm, rồi approve). " + (f"{', '.join(GS_WARN)}: An nhận xét bằng comment, chưa bằng review chính thức (hoặc chưa nhận xét) lúc tạo báo cáo." if GS_WARN else ""), 8)
p = row("Tag w11")
if TAG_SHA:
    add_link(p, "w11", f"{REPO}/releases/tag/w11", 8); plain(p, " trỏ tới commit ", 8); add_link(p, TAG_SHA[:7], f"{REPO}/commit/{TAG_SHA}", 8); plain(p, f" (merge PR #{a.close_pr}); release W11 — v0.11 đính 2 PDF", 8)
else:
    plain(p, f"w11 tạo trên commit merge PR #{a.close_pr} (release W11 — v0.11, đính 2 PDF)", 8)
p = row("check_structure.py --weeks 11")
plain(p, f"{GS_SUM}. File: docs/status/W11_github_structure.md", 8)
widths(t, [3.4, 14.0])
d.add_paragraph().paragraph_format.space_after = Pt(0)

para("2. Phân chia công việc", True)
table(["Issue", "Nội dung", "Phụ trách", "Review", "Trạng thái"],
      [["#185 W11-01", "Feature freeze: tệp khóa SHA-256 và bộ kiểm", "Quang", "An", "Xong (freeze_w11.json; kiểm trong pytest và mọi job W11)"],
       ["#186 W11-02", "Benchmark cố định C0 trên test ×3, chạy ổn định 60 phút", "Quang", "An", "Xong (run 26): NFR1 và ổn định đạt"],
       ["#187 W11-03", "Độ bền dưới 10 biến đổi tổng hợp (run 25); OOD UAVDB, Anti-UAV300", "Quang", "An", "Xong (run 25, 27d, 27c; 27, 27b FAILED, ghi lý do)"],
       ["#188 W11-04", "Duyệt luật W11 trước khi chạy; license OOD", "An", "Quang", "Xong (approve #191; G1; đồng ý G6 hậu kiểm)"],
       ["#189 W11-05", "Phân tích độ bền/OOD, nháp mục 5.4.11", "An", "Quang", "Xong (PR #202)"],
       ["#190 W11-06", "Báo cáo W11, v0.11, Evidence/W11, README, tag w11", "Quang", "An", f"Bản nộp (PR #{a.close_pr})"]],
      [1.8, 7.2, 1.5, 1.3, 5.6], size=8)

para("3. Planned – Done – Evidence – Problems – Next", True)
b = BS["timing"]
table(["Planned", "Done", "Evidence", "Problems", "Next (W12)"],
      [["Luật A–D viết trước và An duyệt; freeze; benchmark test; độ bền; OOD có điều kiện; phân tích (An)",
        f"NFR1 đạt trên test ({vn(b['fps_median'], 1)} FPS, p95 {vn(b['p95_total_median'], 1)} ms); 60 phút ổn định. {len(SIG)}/10 biến đổi làm AP@0,5 Drone giảm có ý nghĩa. OOD: AP@0,5 Drone {vn(OU['registered']['AP50_Drone'], 4)} (UAVDB), {vn(OA['registered']['AP50_Drone'], 4)} (Anti-UAV300)",
        "results/W11/ (benchmark/, robustness/, ood/, kaggle_run_25–27d); data/manifests/freeze_w11.json; docs/w11/; Evidence/W11/; reports/w11/",
        "Không bền với ảnh tối, nhiễu, độ phân giải thấp; OOD gần 0; run 27/27b FAILED; license OOD needs_review",
        "Ablation chỉ chọn trên val, luật viết trước; chỉ số phụ OOD không xét lớp"]],
      [3.2, 4.7, 3.4, 3.3, 2.8], size=8)

para("4. Kết quả đo (v1 s20261030, cấu hình C0 đã khóa; chỉ báo cáo, không chọn lại)", True)
n_pass = sum(c["status"] == "PASS" for c in EV["checks"])
g, sb = BS["gate"], BS["stability"]
sp = b["stage_p50_median_ms"]
table(["Chỉ số", "Giá trị", "Nguồn"],
      [["Cổng tái tạo benchmark", f"{th(g['matched'])}/{th(g['track_rows_run24'])} dòng track và {g['events_e1pipe']}/{g['events_run24']} sự kiện R1 khớp run 24 → đạt", "results/W11/benchmark/benchmark_summary.json"],
       ["NFR1 trên test (T4, 3 lần)", f"{vn(b['fps_median'], 2)} FPS ({vn(b['fps_min'], 2)}–{vn(b['fps_max'], 2)}); p95 total {vn(b['p95_total_median'], 2)} ms; p50 detect {vn(sp['detect'], 2)} ms, track {vn(sp['track'], 2)} ms → đạt (≥ 15 FPS, ≤ 500 ms)", "nt"],
       ["Chạy ổn định 60 phút", f"{vn(sb['minutes'], 2)} phút, RSS phút 60 / phút 10 = {vn(sb['rss_ratio'], 4)} (≤ 1,10), không lỗi; độ dốc {vn(sb['rss_slope_mb_per_min'], 3)} MB/phút (W9: 1,76)", "nt"],
       ["Độ bền: AP@0,5 Drone, Δ [CI 95% ghép cặp]", f"clean {vn(CL['AP50_Drone'], 3)}; làm tối ×0,25: {dci('dark_025')}; nhiễu σ=15: {dci('noise_s15')}; độ phân giải ×0,25: {dci('res_025')}; blur σ=2: {dci('blur_s2')}; JPEG q50 (nhẹ nhất): {dci('jpeg_q50')}", "results/W11/robustness/robustness_summary.json"],
       ["Độ bền: recall Drone @0,25, event recall R1", f"clean {vn(CL['Drone_R'], 3)}, R1 11/11; làm tối ×0,25: {vn(C['dark_025']['point']['Drone_R'], 3)}, R1 {round(C['dark_025']['point']['R1_event_recall'] * 11)}/11; nhiễu σ=15: {vn(C['noise_s15']['point']['Drone_R'], 3)}, track recall {vn(C['noise_s15']['point']['track_recall_pooled'], 3)}", "nt"],
       ["OOD UAVDB test (run 27d)", f"{th(OU['images'])} ảnh: AP@0,5 Drone {vn(OU['registered']['AP50_Drone'], 4)}, recall Drone {vn(OU['registered']['Drone_R_at_0.25'], 4)}, recall không xét lớp {vn(OU['registered']['any_class_R_at_0.25'], 4)}; cạnh GT trung vị {vn(XU['gt_side_px']['median'], 0)} px (thăm dò)", "kaggle_run_27d/…/ood_metrics.json"],
       ["OOD Anti-UAV300 RGB test (run 27c)", f"{th(OA['images'])} frame, {OA['groups']} chuỗi (G6 loại {S27C['excluded_invalid_frames_sampled']} frame): AP@0,5 Drone {vn(OA['registered']['AP50_Drone'], 4)}, recall Drone {vn(OA['registered']['Drone_R_at_0.25'], 4)}, không xét lớp {vn(OA['registered']['any_class_R_at_0.25'], 4)}; GT khớp khi bỏ qua lớp: Airplane {th(OA['exploratory']['matched_class_at_0.25'].get('Airplane', 0))}, Helicopter {OA['exploratory']['matched_class_at_0.25'].get('Helicopter', 0)}, Drone {OA['exploratory']['matched_class_at_0.25'].get('Drone', 0)} (thăm dò)", "kaggle_run_27c/…/ood_metrics.json"],
       ["Kiểm tra Evidence/W11", f"{n_pass}/{len(EV['checks'])} PASS (gồm tính lại benchmark, độ bền, OOD ngoài Kaggle); pytest {N_PYTEST} test; freeze --check PASS", "Evidence/W11/test-results.json"]],
      [3.4, 10.2, 3.8], size=8)

para("5. Dataset card / model card", True)
para(f"Hệ thống khóa (data/manifests/freeze_w11.json): e1-yolo-v1 YOLO11n s20261030 (weights SHA-256 {FZ['model']['weights_sha256'][:12]}…), C0 PyTorch fp32, conf 0,1, NMS cùng lớp IoU 0,5, imgsz 640, Ultralytics {FZ['ultralytics']}; ByteTrack-e1, ROI center_hex, R0/R1. Test: 32/43 video khả kiến (test_manifest_v1.csv). OOD, chỉ đánh giá nội bộ, không huấn luyện, không lưu ảnh: UAVDB (Zenodo 10.5281/zenodo.14534940, CC BY-NC-SA 4.0 theo dữ liệu nguồn) và Anti-UAV300 RGB test (dữ liệu không ghi license; dataset Kaggle Private kèm manifest SHA-256); cả hai needs_review, hai người ghi nhận (#188).")
para("6. Demo/video", True)
para("W11 không thêm video demo; kết quả là số đo benchmark, độ bền và OOD. Demo với cấu hình cuối làm ở W13 (demo rehearsal).")
para("7. Vấn đề và rủi ro (trung thực)", True)
risks = [f"Hệ thống không bền với ảnh xấu: cả 10 biến đổi làm AP@0,5 Drone giảm có ý nghĩa; làm tối ×0,25 còn recall Drone {vn(C['dark_025']['point']['Drone_R'], 3)} và chỉ {round(C['dark_025']['point']['R1_event_recall'] * 11)}/11 sự kiện R1. Đây là phép thử biến đổi tổng hợp trên test cố định, không thay thế dữ liệu thật ban đêm hay sương.",
         f"Tổng quát hóa ra ngoài Svanström rất kém (AP@0,5 Drone ≤ {vn(max(OU['registered']['AP50_Drone'], OA['registered']['AP50_Drone']), 4)}). Thăm dò gợi ý hai cơ chế khác nhau: UAVDB vật thể rất nhỏ (≈7 px sau khi về 640) và quy ước hộp khác; Anti-UAV300 gọi UAV thành Airplane/Helicopter và nhiều Drone sai trên nền. Đây là giả thuyết, chưa phân rã nhân quả.",
         "Run 27 và 27b FAILED (Google Drive chặn gdown; zip UAVDB xếp ảnh và nhãn cùng thư mục). Sửa phần đọc và nguồn tải theo G4, G5; G6 loại 25 frame nhãn hỏng (2 frame rơi vào mẫu). Mọi sai lệch ghi trước khi có số của nguồn đó; PR #199 (G6) merge trước khi An review, An đồng ý sau merge.",
         "License UAVDB và Anti-UAV300 vẫn needs_review: chỉ đánh giá nội bộ không thương mại; repo, Drive, Kaggle Output không có ảnh/video; dataset Kaggle để Private.",
         "Cảnh báo sai trên phần test không Drone chỉ 3,66 phút: chỉ báo số đếm, không kết luận. Lịch W12–W14 còn 4 ngày (ADR-0017)."]
if GS_WARN:
    risks.append(f"Quy trình: {len(GS_WARN)} PR chưa có review chính thức của An lúc tạo báo cáo ({', '.join(GS_WARN)}); An đã nhận xét bằng comment trên phần lớn các PR này (check_structure: {GS_SUM}).")
for t_ in risks:
    d.add_paragraph(t_, style="List Bullet")
a.out.parent.mkdir(parents=True, exist_ok=True); d.save(a.out); print("saved", a.out)
