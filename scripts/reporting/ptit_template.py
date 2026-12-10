"""Dua quyen do an ve mau "Mau_quyen_DATN_Khoa_CNTT1" (GVHD gui 08/12/2026).

Goi tu build_final_v11.py, truoc khi luu. Lam cac viec:
- thay bia cu (bang thong tin cua mau E1) bang bia + gay, trang lot, de cuong do an theo nhom va
  Phu luc 1 "Bang phan cong cong viec" theo dung thu tu cua mau;
- chia 3 section: trang bia..phan cong (khong so trang), Loi cam on..Danh sach bang (so La Ma i, ii...),
  Mo dau..het (so 1, 2...), header/footer theo muc 8 cua mau;
- le 30/20/25/25 mm, chu than bai Times New Roman 13, tieu de muc dam, muc con dam, muc nho dam nghieng;
- bang thuat ngu 3 cot (viet tat, viet day du, nghia), sap xep a, b, c;
- doi ten "BANG VIET TAT VA THUAT NGU" -> "THUAT NGU VIET TAT", "DANH MUC TAI LIEU THAM KHAO" -> "TAI LIEU THAM KHAO".

Thong tin chua biet (lop, khoa hoc, nganh, bo mon, ngay nop) de o INFO; con None thi in "[cần điền]" to vang.
"""
from __future__ import annotations

import copy
import re

from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt
from docx.table import Table
from docx.text.paragraph import Paragraph

PH = "[cần điền]"
INFO = {
    "khoa": "KHOA TRÍ TUỆ NHÂN TẠO",
    "bo_mon": None,
    "nhom": "E1",
    "sv": [("Lê Ngọc An", None), ("Dương Minh Quang", None)],   # (ho ten, lop)
    "khoa_hoc": None,
    "nganh": None,
    "gvhd": "TS. Nguyễn Tất Thắng",
    "ten": "Nghiên cứu và phát triển hệ thống phát hiện, phân loại và theo dõi UAV trong vùng trời sân bay dựa trên học sâu",
    "ngay_giao": "27/09/2026",
    "ngay_nop": None,
}
FONT = "Times New Roman"
CHUONG = [
    "Chương 1. Giới thiệu đề tài: bối cảnh giám sát UAV quanh sân bay, mục tiêu, ba câu hỏi nghiên cứu, phạm vi và đóng góp.",
    "Chương 2. Cơ sở lý thuyết: phát hiện vật thể một giai đoạn, theo dõi đa đối tượng, các độ đo; công trình liên quan và lựa chọn công nghệ.",
    "Chương 3. Yêu cầu, dữ liệu và phương pháp: bộ dữ liệu Svanström, chia theo video, kiểm chất lượng nhãn, dữ liệu âm tính, thiết kế thí nghiệm.",
    "Chương 4. Thiết kế hệ thống: kiến trúc detector – tracker – cảnh báo, kho sự kiện, API, module AI, bảo mật và rủi ro.",
    "Chương 5. Cài đặt và thực nghiệm: so sánh detector, tracker, luật cảnh báo, hiệu năng, đánh giá trên test, độ bền, ablation, phân tích lỗi.",
    "Chương 6. Kết luận, hạn chế và hướng phát triển.",
]
GAY_TEN = "HỆ THỐNG PHÁT HIỆN, PHÂN LOẠI VÀ THEO DÕI UAV TRONG VÙNG TRỜI SÂN BAY"   # ten de tai rut gon cho gay
REF_PICK = [11, 2, 3, 12, 6, 14]   # so thu tu trong muc Tai lieu tham khao
A, Q, AQ = "Lê Ngọc An", "Dương Minh Quang", "Dương Minh Quang, Lê Ngọc An"
PHAN_CONG = [   # (chuong, [(noi dung, sv, ghi chu)]) - lay tu Bang 2 (dong gop theo Issue)
    ("Chương 1. Giới thiệu đề tài", [
        ("Khung Mở đầu và Chương 1: bối cảnh, mục tiêu, phạm vi", A, "#8"),
        ("Cập nhật kết quả và đóng góp qua các phiên bản quyển", Q, "#9, #21, #49, #62, #79, #101, #119, #134, #162, #190, #209, #220"),
    ]),
    ("Chương 2. Cơ sở lý thuyết và công trình liên quan", [
        ("Mục 2.1–2.2: kiến thức nền, công trình liên quan", A, "#41"),
        ("Mục 2.3: công nghệ và lý do lựa chọn; kiểm giấy phép Ultralytics", A, "#20, #60"),
    ]),
    ("Chương 3. Phân tích yêu cầu, dữ liệu và phương pháp", [
        ("Mục 3.1: yêu cầu chức năng và phi chức năng", Q, "#101"),
        ("Mục 3.2: EDA/audit, split v1, review nhãn, kiểm lệch nhãn, xuất e1-yolo-v1", Q, "#2, #3, #6, #10, #11, #16, #36"),
        ("Tiêu chí audit, giao thức split, tập chuẩn CVAT 168 ảnh, review độc lập 40 video", A, "#4, #5, #24"),
        ("Dữ liệu bổ sung và âm tính: khảo sát, chỉ mục, đo theo nguồn", Q, "#88, #99, #131, #157"),
        ("Dữ liệu âm tính: rà soát giấy phép, sàng lọc độc lập", A, "PR #106, #160, #165"),
        ("Mục 3.3–3.4: phương pháp và thiết kế thí nghiệm", A, "#100"),
    ]),
    ("Chương 4. Phân tích thiết kế hệ thống", [
        ("Mục 4.1–4.2: kiến trúc tổng thể, cơ sở dữ liệu và API", A, "#117"),
        ("Cài đặt kho sự kiện SQLite, API FastAPI + WebSocket, dashboard (ADR-0015)", Q, "#116"),
        ("Mục 4.3–4.4: module AI, bảo mật, riêng tư và rủi ro", A, "#133"),
    ]),
    ("Chương 5. Cài đặt, triển khai và thực nghiệm", [
        ("Huấn luyện baseline A, so sánh cấu hình, ba seed", Q, "#18, #39, #59"),
        ("Giao thức huấn luyện, config detector B, RT-DETR-l, model card", A, "#17, #19, #38, #39, #40"),
        ("Tracking, cảnh báo R0/R1, hậu xử lý V2", Q, "#57, #74, #76, #97, #115"),
        ("Cấu hình tracker, phân tích lỗi liên kết, cảnh báo và nhầm lẫn", A, "#58, #61, #75, #78, #98"),
        ("Pipeline e1pipe, benchmark, hard negative, test run 24, freeze, độ bền, OOD, ablation", Q,
         "#129, #130, #158, #159, #185, #186, #187, #205, #206"),
        ("Giao thức test, phân tích lỗi test, độ bền, OOD và ablation (mục 5.4.10–5.4.12)", A, "#161 (PR #168, #180), #189, #208"),
        ("Demo run 30, bundle phát lại, fixture E2E", Q, "#217"),
        ("Kiểm thử E2E thủ công, video thao tác dashboard", A, "#218, PR #229"),
    ]),
    ("Chương 6. Kết luận và hướng phát triển; Phụ lục", [
        ("Chương 6: kết quả, hạn chế, hướng phát triển", A, "#219"),
        ("Phụ lục A–E, release v1.0, bản nộp cuối", Q, "#221, #231"),
        ("Review cuối toàn quyển, đối chiếu số liệu", A, "#222"),
    ]),
]
GLOSS_FULL = {   # viet tat -> (viet day du, nghia) cho cac dong khong tach duoc tu dong
    "AP": ("Average Precision", "Độ chính xác trung bình của một lớp, diện tích dưới đường precision–recall"),
    "API": ("Application Programming Interface", "Giao diện lập trình ứng dụng"),
    "AGPL-3.0": ("GNU Affero General Public License 3.0", "Giấy phép của Ultralytics"),
    "DETR": ("DEtection TRansformer", "Detector dựa trên transformer"),
    "HOTA": ("Higher Order Tracking Accuracy", "Độ đo theo dõi kết hợp phát hiện và liên kết"),
    "IDF1": ("ID F1 score", "Điểm F1 của việc giữ đúng định danh"),
    "IoU": ("Intersection over Union", "Tỷ lệ diện tích giao trên diện tích hợp của hai hộp"),
    "mAP": ("mean Average Precision", "AP trung bình trên các lớp"),
    "NMS": ("Non-Maximum Suppression", "Loại bỏ các hộp chồng nhau, giữ hộp có độ tin cậy cao nhất"),
    "SORT": ("Simple Online and Realtime Tracking", "Thuật toán theo dõi trực tuyến dùng bộ lọc Kalman và ghép Hungarian"),
    "SHA-256": ("Secure Hash Algorithm 256-bit", "Hàm băm dùng để kiểm tra tính toàn vẹn của tệp"),
    "CC0, CC BY-NC-SA": ("Creative Commons Zero; Creative Commons Attribution-NonCommercial-ShareAlike",
                         "Giấy phép Creative Commons: CC0 từ bỏ quyền; CC BY-NC-SA ghi nguồn, phi thương mại, chia sẻ cùng giấy phép"),
    "CPU, GPU": ("Central Processing Unit; Graphics Processing Unit", "Bộ xử lý trung tâm; bộ xử lý đồ họa"),
}


def _val(v):
    return v if v else PH


def _run(p, text, bold=False, italic=False, size=None, caps=False):
    for k, seg in enumerate(re.split(r"(\[cần điền\])", text)):
        if not seg:
            continue
        r = p.add_run(seg)
        r.font.name = FONT
        r._r.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), FONT)
        r.bold, r.italic, r.font.all_caps = bold, italic, caps
        if size:
            r.font.size = Pt(size)
        if seg == PH:
            r.font.highlight_color = WD_COLOR_INDEX.YELLOW
    return p


def _para(container, text="", align=None, size=12, bold=False, italic=False, before=0, after=0, indent=None):
    p = container.add_paragraph()
    pf = p.paragraph_format
    pf.space_before, pf.space_after, pf.line_spacing = Pt(before), Pt(after), 1.05
    pf.first_line_indent = Pt(0)
    if align is not None:
        pf.alignment = align
    if indent is not None:
        pf.left_indent = Mm(indent)
    if text:
        _run(p, text, bold, italic, size)
    return p


def _borders(tbl, val="single", sz=6):
    tblPr = tbl._tbl.tblPr
    b = tblPr.find(qn("w:tblBorders"))
    if b is not None:
        tblPr.remove(b)
    b = OxmlElement("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{side}")
        e.set(qn("w:val"), val)
        if val != "nil":
            e.set(qn("w:sz"), str(sz)); e.set(qn("w:space"), "0"); e.set(qn("w:color"), "000000")
        b.append(e)
    tblPr.append(b)


def _row_height(row, mm):
    trPr = row._tr.get_or_add_trPr()
    h = OxmlElement("w:trHeight")
    h.set(qn("w:val"), str(int(mm * 56.7))); h.set(qn("w:hRule"), "exact")
    trPr.append(h)


def _table(d, rows, widths_mm, borders="single", sz=6):
    t = d.add_table(rows=rows, cols=len(widths_mm))
    t.autofit = False
    _borders(t, borders, sz)
    _widths(t, widths_mm)
    return t


def _widths(t, widths_mm):
    grid = t._tbl.tblGrid
    for gc, w in zip(grid.findall(qn("w:gridCol")), widths_mm):
        gc.set(qn("w:w"), str(int(w * 56.7)))
    tw = t._tbl.tblPr.find(qn("w:tblW"))
    if tw is None:
        tw = OxmlElement("w:tblW"); t._tbl.tblPr.append(tw)
    tw.set(qn("w:type"), "dxa"); tw.set(qn("w:w"), str(int(sum(widths_mm) * 56.7)))
    for row in t.rows:
        for c, w in zip(row.cells, widths_mm):
            c.width = Mm(w)


def _cell_text(cell, text, bold=False, italic=False, size=12, align=None):
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0); p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.first_line_indent = Pt(0)
    if align is not None:
        p.paragraph_format.alignment = align
    _run(p, text, bold, italic, size)
    return p


def _page_break(d):
    p = d.add_paragraph()
    p.add_run().add_break(__import__("docx").enum.text.WD_BREAK.PAGE)
    return p


def _cover_content(cell, lot: bool):
    C = WD_ALIGN_PARAGRAPH.CENTER
    cell.paragraphs[0].paragraph_format.space_after = Pt(0)
    _run(cell.paragraphs[0], "HỌC VIỆN CÔNG NGHỆ BƯU CHÍNH VIỄN THÔNG", True, size=13)
    cell.paragraphs[0].paragraph_format.alignment = C
    _para(cell, INFO["khoa"], C, 13, True)
    for _ in range(5):
        _para(cell)
    _para(cell, "ĐỒ ÁN", C, 28, True)
    _para(cell, "TỐT NGHIỆP ĐẠI HỌC", C, 20, True, after=24)
    for _ in range(2):
        _para(cell)
    if lot:
        _para(cell, f"Đề tài: {INFO['ten']}", WD_ALIGN_PARAGRAPH.CENTER, 15, True, True)
    else:
        _para(cell, f"“{INFO['ten'].upper()}”", C, 15, True)
    for _ in range(6):
        _para(cell)
    names = [n for n, _ in INFO["sv"]]
    _para(cell, f"Sinh viên thực hiện:   - {names[0]}", None, 13, True, italic=False, indent=18)
    for n in names[1:]:
        _para(cell, f"- {n}", None, 13, True, indent=58)
    _para(cell, "", None)
    _para(cell, f"Giảng viên hướng dẫn: {INFO['gvhd']}", None, 13, True, indent=18)
    for _ in range(6):
        _para(cell)
    _para(cell, "Hà Nội 2026", C, 13, True)


def _build_front(d, refs: dict[int, str]) -> list:
    """Tao cac phan tu cua phan dau quyen o cuoi body; tra ve danh sach phan tu theo thu tu."""
    body = d.element.body
    start = len(body) - 1   # phan tu cuoi la sectPr cua body; add_paragraph/add_table chen truoc no
    C, R, L = WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.LEFT
    names = [n for n, _ in INFO["sv"]]

    # 1. bia + gay
    t = _table(d, 1, [14, 146])
    _row_height(t.rows[0], 238)
    g = t.rows[0].cells[0]
    tcPr = g._tc.get_or_add_tcPr()
    td = OxmlElement("w:textDirection"); td.set(qn("w:val"), "btLr"); tcPr.append(td)
    g.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    _cell_text(g, f"NHÓM {INFO['nhom']}; {names[0].upper()}, {names[1].upper()}   –   {GAY_TEN}", True, size=9, align=C)
    _cover_content(t.rows[0].cells[1], lot=False)
    _page_break(d)
    # 2. trang lot
    t = _table(d, 1, [160], sz=18)
    _row_height(t.rows[0], 238)
    _cover_content(t.rows[0].cells[0], lot=True)
    _page_break(d)
    # 3. de cuong do an tot nghiep theo nhom
    t = _table(d, 1, [80, 80], borders="nil")
    l, r = t.rows[0].cells
    _cell_text(l, "HỌC VIỆN CÔNG NGHỆ BƯU CHÍNH VIỄN THÔNG", size=10, align=C)
    _para(l, INFO["khoa"], C, 10)
    _para(l, f"BỘ MÔN {_val(INFO['bo_mon'])}", C, 10, True)
    _cell_text(r, "CỘNG HOÀ XÃ HỘI CHỦ NGHĨA VIỆT NAM", True, size=10, align=C)
    _para(r, "Độc lập - Tự do - Hạnh phúc", C, 10, True)
    _para(d, "", after=6)
    _para(d, "ĐỀ CƯƠNG ĐỒ ÁN TỐT NGHIỆP THEO NHÓM", C, 13, True, after=8)
    _para(d, f"Họ và tên nhóm sinh viên, nhóm số {INFO['nhom']}:", None, 12, True)
    for k, (n, lop) in enumerate(INFO["sv"], 1):
        _para(d, f"{k}) {n}; Lớp: {_val(lop)}", None, 12)
    _para(d, f"Khoá: {_val(INFO['khoa_hoc'])}", None, 12, before=4)
    p = _para(d, "", None, 12)
    _run(p, f"Ngành đào tạo: {_val(INFO['nganh'])}", size=12); _run(p, "          Hệ đào tạo: Chính quy", size=12)
    p = _para(d, "", None, 12, before=4)
    _run(p, "1/ Tên đồ án tốt nghiệp: ", True, size=12); _run(p, INFO["ten"], size=12)
    p = _para(d, "", None, 12, before=4)
    _run(p, "3/ Nội dung, nhiệm vụ nghiên cứu", True, size=12)
    for s in CHUONG:
        _para(d, f"•  {s}", None, 11, indent=6)
    _para(d, "4/ Tài liệu tham khảo", None, 12, True, before=4)
    for k, n in enumerate(REF_PICK, 1):
        _para(d, f"{k}. {refs[n]}", None, 10, indent=6)
    p = _para(d, "", None, 12, before=4); _run(p, "5/ Ngày giao: ", True, size=12); _run(p, INFO["ngay_giao"], size=12)
    p = _para(d, "", None, 12); _run(p, "6/ Ngày nộp quyển: ", True, size=12); _run(p, _val(INFO["ngay_nop"]), size=12)
    _para(d, "Hà Nội, ngày      tháng      năm 2026", R, 12, italic=True, before=6)
    t = _table(d, 1, [80, 80], borders="nil")
    for c, s in zip(t.rows[0].cells, ("CÁN BỘ, GIẢNG VIÊN HƯỚNG DẪN", "TRƯỞNG NHÓM SINH VIÊN")):
        _cell_text(c, s, True, size=11, align=C); _para(c, "(Ký, ghi rõ họ tên)", C, 10, italic=True)
    for _ in range(2):
        _para(d)
    _para(d, "TRƯỞNG BỘ MÔN", C, 11, True); _para(d, "(Ký, ghi rõ họ tên)", C, 10, italic=True)
    _page_break(d)
    # 4. phu luc 1: bang phan cong cong viec
    _para(d, "PHỤ LỤC 1", R, 12, True)
    _para(d, "BẢNG PHÂN CÔNG CÔNG VIỆC", C, 13, True)
    _para(d, "(Đính kèm đề cương chi tiết)", C, 12, italic=True, after=6)
    _para(d, f"Họ và tên nhóm sinh viên, nhóm số {INFO['nhom']}:", None, 12, True)
    for k, (n, lop) in enumerate(INFO["sv"], 1):
        _para(d, f"{k}) {n}; Lớp: {_val(lop)}", None, 12)
    nrow = 1 + sum(1 + len(v) for _, v in PHAN_CONG)
    t = _table(d, nrow, [10, 86, 32, 32])
    for c, s in zip(t.rows[0].cells, ("STT", "Nội dung chi tiết", "SV thực hiện", "Ghi chú (Issue)")):
        _cell_text(c, s, True, size=11, align=C)
    i = 1
    for k, (ch, items) in enumerate(PHAN_CONG, 1):
        row = t.rows[i]; i += 1
        _cell_text(row.cells[0], str(k), True, size=11, align=C)
        m = row.cells[1].merge(row.cells[3])
        _cell_text(m, ch, True, size=11)
        for nd, sv, gc in items:
            row = t.rows[i]; i += 1
            _cell_text(row.cells[1], nd, size=11); _cell_text(row.cells[2], sv, size=11); _cell_text(row.cells[3], gc, size=10)
    _para(d, "Nguồn: Bảng 2 (Mở đầu) và Phụ lục D; mỗi dòng truy được tới Issue/PR trên GitHub.", None, 10, italic=True, before=4)
    t = _table(d, 1, [80, 80], borders="nil")
    for c, s in zip(t.rows[0].cells, ("GIẢNG VIÊN HƯỚNG DẪN", "ĐẠI DIỆN NHÓM SINH VIÊN")):
        _cell_text(c, s, True, size=11, align=C); _para(c, "(Ký và ghi rõ họ tên)", C, 10, italic=True)
    return list(body)[start:len(body) - 1]


def _insert_pgnum(sectPr, fmt, start):
    old = sectPr.find(qn("w:pgNumType"))
    if old is not None:
        sectPr.remove(old)
    e = OxmlElement("w:pgNumType")
    e.set(qn("w:fmt"), fmt); e.set(qn("w:start"), str(start))
    after_tags = [qn(f"w:{x}") for x in ("cols", "formProt", "vAlign", "noEndnote", "titlePg", "textDirection", "bidi",
                                          "rtlGutter", "docGrid", "printerSettings", "sectPrChange")]
    for ch in sectPr:
        if ch.tag in after_tags:
            ch.addprevious(e); return
    sectPr.append(e)


def _field(p, instr, size=12, bold=True, italic=True):
    def r(tag, **attrs):
        run = OxmlElement("w:r")
        rpr = OxmlElement("w:rPr")
        for t_, on in (("w:b", bold), ("w:i", italic)):
            if on:
                rpr.append(OxmlElement(t_))
        sz = OxmlElement("w:sz"); sz.set(qn("w:val"), str(size * 2)); rpr.append(sz)
        run.append(rpr)
        e = OxmlElement(tag)
        for k, v in attrs.items():
            e.set(qn(k), v)
        if tag == "w:instrText":
            e.set(qn("xml:space"), "preserve"); e.text = instr
        if tag == "w:t":
            e.text = "1"
        run.append(e)
        p._p.append(run)
    r("w:fldChar", **{"w:fldCharType": "begin"}); r("w:instrText")
    r("w:fldChar", **{"w:fldCharType": "separate"}); r("w:t"); r("w:fldChar", **{"w:fldCharType": "end"})


def _hf_para(part, width):
    for p in part.paragraphs[1:]:
        p._p.getparent().remove(p._p)
    p = part.paragraphs[0]
    for ch in list(p._p):
        if ch.tag != qn("w:pPr"):
            p._p.remove(ch)
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.tab_stops.add_tab_stop(width, WD_TAB_ALIGNMENT.RIGHT)
    return p


def _glossary(d, log):
    tbl = next((t for t in d.tables if t.rows[0].cells[0].text.startswith("Từ viết tắt")), None)
    if tbl is None:
        raise SystemExit("khong tim thay bang thuat ngu")
    rows = []
    for r in tbl.rows[1:]:
        ab, m = r.cells[0].text.strip(), r.cells[1].text.strip()
        if ab in GLOSS_FULL:
            full, mean = GLOSS_FULL[ab]
        else:
            mm = re.match(r"^([A-Za-z0-9][A-Za-z0-9 /\-.,()]*?[A-Za-z)])\s+[–-]\s+(.+)$", m)
            if mm and re.fullmatch(r"[A-Z][A-Za-z0-9]*([-/][A-Za-z0-9]+)*|p95|mAP|ReID|JSONL", ab):
                full, mean = mm.group(1), mm.group(2)
                mean = mean[0].upper() + mean[1:]
            else:
                full, mean = "—", m
        rows.append((ab, full, mean))
    rows.sort(key=lambda x: x[0].lower())
    new = d.add_table(rows=len(rows) + 1, cols=3)
    new.autofit = False
    new._tbl.remove(new._tbl.tblPr)
    new._tbl.insert(0, copy.deepcopy(tbl._tbl.tblPr))
    _borders(new)
    _widths(new, (32, 55, 73))
    for c, s in zip(new.rows[0].cells, ("Viết tắt", "Viết đầy đủ", "Ý nghĩa")):
        _cell_text(c, s, True, size=12, align=WD_ALIGN_PARAGRAPH.CENTER)
    for row, (ab, full, mean) in zip(new.rows[1:], rows):
        _cell_text(row.cells[0], ab, size=12); _cell_text(row.cells[1], full, size=12); _cell_text(row.cells[2], mean, size=12)
    tbl._tbl.addprevious(new._tbl)
    tbl._tbl.getparent().remove(tbl._tbl)
    log["edits"]["glossary_3_columns"] = len(rows)


def apply(d, log: dict) -> None:
    body = d.element.body
    P = d.paragraphs
    # tai lieu tham khao (dang ngan, cho de cuong)
    i0 = next(i for i, p in enumerate(P) if p.style.name == "Heading 1" and "TÀI LIỆU THAM KHẢO" in p.text)
    refs = {}
    for p in P[i0 + 1:]:
        m = re.match(r"^\[(\d+)\]\s+(.*)$", p.text)
        if m:
            refs[int(m.group(1))] = re.split(r"\s*\[Online\]|\s*https?://|\s*Dataset:", m.group(2))[0].rstrip(" .,") + "."
    miss = [n for n in REF_PICK if n not in refs]
    if miss:
        raise SystemExit(f"thieu tai lieu tham khao {miss}")
    # 1. bo bia cu (moi phan tu truoc doan ngat trang dung truoc LOI CAM ON)
    ack = next(p for p in P if p.style.name == "Heading 1" and p.text == "LỜI CẢM ƠN")
    brk1 = ack._p.getprevious()
    if brk1 is None or not any(b.get(qn("w:type")) == "page" for b in brk1.iter(qn("w:br"))):
        raise SystemExit("khong thay ngat trang truoc LOI CAM ON")
    old = [e for e in body if e is not brk1 and list(body).index(e) < list(body).index(brk1)]
    for e in old:
        body.remove(e)
    log["edits"]["old_cover_elements_removed"] = len(old)
    # 2. phan dau theo mau
    front = _build_front(d, refs)
    for e in front:
        brk1.addprevious(e)
    log["edits"]["front_elements_added"] = len(front)
    # 3. section
    mo = next(p for p in d.paragraphs if p.style.name == "Heading 1" and p.text == "MỞ ĐẦU")
    brk2 = mo._p.getprevious()
    while brk2 is not None and not any(b.get(qn("w:type")) == "page" for b in brk2.iter(qn("w:br"))):
        brk2 = brk2.getprevious()
        if brk2 is not None and brk2.tag != qn("w:p"):
            brk2 = None
    if brk2 is None:
        raise SystemExit("khong thay ngat trang truoc MO DAU")
    final = body.find(qn("w:sectPr"))
    for brk, fmt in ((brk1, None), (brk2, "lowerRoman")):
        for b in list(brk.iter(qn("w:br"))):
            if b.get(qn("w:type")) == "page":
                b.getparent().remove(b)
        sp = copy.deepcopy(final)
        for ref in sp.findall(qn("w:headerReference")) + sp.findall(qn("w:footerReference")):
            sp.remove(ref)
        if fmt:
            _insert_pgnum(sp, fmt, 1)
        brk.get_or_add_pPr().append(sp)
    _insert_pgnum(final, "decimal", 1)
    secs = d.sections
    if len(secs) != 3:
        raise SystemExit(f"{len(secs)} section, ky vong 3")
    for s in secs:
        s.left_margin, s.right_margin, s.top_margin, s.bottom_margin = Mm(30), Mm(20), Mm(25), Mm(25)
        s.header_distance = s.footer_distance = Mm(12)
    width = secs[0].page_width - Mm(50)
    s1, s2, s3 = secs
    for part in (s1.header, s1.footer, s2.header, s2.footer):
        part.is_linked_to_previous = False
    for part in (s1.header, s1.footer, s2.header):
        _hf_para(part, width)
    p = _hf_para(s2.footer, width); p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _field(p, " PAGE ", bold=False, italic=False)
    s3.header.is_linked_to_previous = False; s3.footer.is_linked_to_previous = False
    # ten chuong dai (toi 53 ky tu in hoa) khong vua mot dong cung "Do an tot nghiep Dai hoc" o co 12,
    # nen header chi giu ten chuong (canh phai), dong chu ben trai chuyen xuong footer
    p = _hf_para(s3.header, width); p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    _field(p, ' STYLEREF "Heading 1" ')
    p = _hf_para(s3.footer, width)
    _run(p, "Đồ án tốt nghiệp Đại học – " + ", ".join(n for n, _ in INFO["sv"]) + "\t", True, True, 12)
    _field(p, " PAGE ")
    log["edits"]["sections"] = ["bia..phu luc 1: khong so", "loi cam on..danh sach bang: i, ii", "mo dau..: 1, 2"]
    # 4. kieu chu
    st = {s.name: s for s in d.styles if s.type == 1}
    st["Normal"].font.size = Pt(13); st["Normal"].font.name = FONT
    for name, size, italic in (("Heading 1", 16, False), ("Heading 2", 14, False), ("Heading 3", 13, False), ("Heading 4", 13, True)):
        s = st[name]
        s.font.size, s.font.bold, s.font.italic, s.font.name = Pt(size), True, italic, FONT
        s.paragraph_format.space_after = Pt(6)
    for name in ("TOC 1", "TOC 2", "TOC 3", "Table of Figures"):
        if name in st:
            st[name].font.size = Pt(13); st[name].font.name = FONT
    for p in d.paragraphs:
        if p.style.name in ("Heading 2", "Heading 3", "Heading 4"):
            for r in p.runs:
                r.font.size = None; r.italic = None; r.bold = None
    # 5. thuat ngu, ten muc
    _glossary(d, log)
    ren = {"BẢNG VIẾT TẮT VÀ THUẬT NGỮ": "THUẬT NGỮ VIẾT TẮT", "DANH MỤC TÀI LIỆU THAM KHẢO": "TÀI LIỆU THAM KHẢO"}
    n = 0
    for p in d.paragraphs:
        if p.style.name == "Heading 1" and p.text in ren:
            runs = [r for r in p.runs if r.text]
            runs[0].text = ren[p.text]
            for r in runs[1:]:
                r.text = ""
            n += 1
    if n != 2:
        raise SystemExit(f"doi ten muc: {n}/2")
    log["edits"]["headings_renamed_template"] = n
    log["template_placeholders"] = [k for k, v in INFO.items() if v is None] + [f"lop {n}" for n, lop in INFO["sv"] if lop is None]
