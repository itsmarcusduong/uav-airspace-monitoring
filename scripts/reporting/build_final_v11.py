#!/usr/bin/env python3
"""Quyen ban nop cuoi v1.1 (#231): hau xu ly tat dinh tu quyen v1.0 (reports/w14/E1_DoAn_v1.0_W14.docx, tag w14).

    python scripts/reporting/build_final_v11.py --out reports/final/E1_DoAn_v1.1_raw.docx
    python scripts/reporting/update_docx_fields.py reports/final/E1_DoAn_v1.1_raw.docx \
        reports/final/E1_DoAn_v1.1.docx reports/final/E1_DoAn_v1.1.pdf

Khong doi so lieu. Chi hoan thien trinh bay theo ra soat 06/12/2026:
- bo khung huong dan cua template (trang ke hoach viet, checklist, 24 hop "Han hoan thanh ban nhap", 24 dong "Noi dung nhom
  viet o duoi day:", tieu de "Mo dau" lap, ghi chu phien ban, ghi chu qua trinh tich hop ban nhap);
- Loi cam on, ten Khoa tren bia (Khoa Tri tue Nhan tao), Bang 1 da duoc GVHD xac nhan (#7, ADR-0005);
- van phong trang thai cuoi: bo hau to "(tuan N)" o tieu de, sua cac cau loi thoi da liet ke trong EDITS, them mot doan han che
  (6.2) chi dung so da co trong quyen;
- dinh dang: than bai can deu hai ben, Heading 1 mau den, Heading 2 13 pt, Heading 3 nghieng, chu trong bang 9 pt, so thap
  phan dau phay, danh so cong thuc, bang viet tat day du va sap xep.
Moi sua doi deu co so lan ap dung ky vong; lech -> dung (SystemExit). Ket qua kiem ghi vao --check-out (JSON).
"""
from __future__ import annotations

import argparse
import copy
import json
import re
from pathlib import Path

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor, Cm

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ptit_template  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "reports/w14/E1_DoAn_v1.0_W14.docx"

ACK = [
    "Nhóm xin bày tỏ lòng biết ơn chân thành tới TS. Nguyễn Tất Thắng, người đã trực tiếp hướng dẫn đồ án. "
    "Thầy đã giúp nhóm xác định phạm vi bài toán, góp ý kế hoạch, định hướng phân tích và yêu cầu mọi kết quả đều có "
    "bằng chứng kiểm chứng được.",
    "Nhóm xin trân trọng cảm ơn các thầy cô Khoa Trí tuệ Nhân tạo, Học viện Công nghệ Bưu chính Viễn thông đã truyền đạt "
    "kiến thức nền tảng và tạo điều kiện thuận lợi để nhóm hoàn thành đồ án.",
    "Đồ án sử dụng dữ liệu và phần mềm mở của nhiều tác giả. Nhóm xin ghi nhận Fredrik Svanström và các cộng sự đã công bố "
    "Drone-detection-dataset theo giấy phép CC0 làm nguồn dữ liệu chính; đồng thời xin cảm ơn các tác giả FBD-SV-2024, "
    "AirBirds, UAVDB, Anti-UAV và những người đóng góp video trên Wikimedia Commons. Việc sử dụng các nguồn này được thực "
    "hiện đúng phạm vi đánh giá đã ghi trong license matrix. Nhóm cũng cảm ơn các nhóm phát triển Ultralytics YOLO, "
    "PyTorch, OpenCV, ByteTrack và BoT-SORT; nền tảng Kaggle đã hỗ trợ GPU cho huấn luyện và đánh giá, còn GitHub hỗ trợ "
    "quản lý mã nguồn và minh chứng.",
    "Cuối cùng, nhóm xin cảm ơn gia đình, bạn bè và những người thân đã luôn động viên trong suốt thời gian thực hiện đồ án.",
    "Do thời gian và kinh nghiệm còn hạn chế, đồ án khó tránh khỏi thiếu sót. Nhóm kính mong nhận được ý kiến góp ý của "
    "thầy cô để tiếp tục hoàn thiện.",
]
ACK_SIGN = ["Hà Nội, tháng 12 năm 2026", "Sinh viên thực hiện", "Lê Ngọc An        Dương Minh Quang"]

# (doan van bat dau bang | chuoi cu | chuoi moi | so lan ky vong trong toan bo than bai)
EDITS = [
    ("Mục tiêu tổng quát: xây dựng nguyên mẫu", " Bản v0.6 diễn đạt Q1 và Q3 khác Thuyết minh; từ v0.7 dùng đúng nguyên văn trên.", "", 1),
    ("Chương I trình bày", "sản phẩm dự kiến và đóng góp", "sản phẩm và đóng góp", 1),
    ("Kết quả dự kiến của đồ án", "Kết quả dự kiến của đồ án gồm", "Kết quả của đồ án gồm", 1),
    ("Kết quả của đồ án gồm", "trạng thái tại ngày 05/12/2026", "trạng thái ở bản nộp cuối", 1),
    ("Phân chia công việc được ghi", "tới hết đợt tuần 14", "tới bản nộp cuối", 1),
    ("Phân tích thăm dò (thêm sau khi xem kết quả, không thay luật)",
     "Tuần 7 chưa làm ADR này vì ưu tiên thí nghiệm hậu xử lý (mục 5.3.7); dữ liệu huấn luyện vẫn là e1-yolo-v1.",
     "Nhóm không lập ADR này vì ưu tiên các thí nghiệm hậu xử lý, tập âm tính và đánh giá ở Chương V; dữ liệu huấn luyện "
     "giữ nguyên e1-yolo-v1 trong toàn bộ đồ án (hạn chế ghi ở mục 6.2).", 1),
    ("Review nhãn lần 2", "tới hết tuần 7 việc này chưa thực hiện và chỉ làm cùng một phiên bản dữ liệu mới có ADR.",
     "đồ án không tạo phiên bản dữ liệu mới nên 5 video này vẫn nằm trong tập train của e1-yolo-v1 (mục 6.2).", 1),
    ("Kế hoạch quay video âm tính tự quay đã bị bỏ.",
     "Theo ADR-0013, nguồn video công khai có giấy phép phù hợp sẽ được sàng lọc, ghi manifest và thu thập ở W8; nguồn chỉ "
     "đánh giá được tách khỏi dữ liệu train, không đưa video nguồn vào Git. Vì vậy, ở W7 chưa có tập video âm tính công khai "
     "để xác nhận cảnh báo sai/giờ trên nhiều nguồn. Q3 về thay đổi camera, nền cảnh và nén video được để lại cho đánh giá "
     "ngoài phân phối theo kế hoạch sau này, không được xem là đã kiểm chứng trong bản nháp này.",
     "Theo ADR-0013, chỉ dùng video công khai có giấy phép phù hợp, có sàng lọc và manifest; nguồn chỉ dùng để đánh giá được "
     "tách khỏi dữ liệu train và không đưa video nguồn vào Git. Tập âm tính được trình bày ở mục 3.2.6, 5.4.8 và 5.4.9; câu hỏi "
     "Q3 về thay đổi camera, nền cảnh và chất lượng ảnh được đánh giá ở mục 5.4.11.", 1),
    ("Bundle được tạo từ bằng chứng", "W8 chưa triển khai tài khoản hay phân quyền", "Hệ thống chưa triển khai tài khoản hay phân quyền", 1),
    ("API phát lại W8 chỉ bind", "API phát lại W8 chỉ bind", "API phát lại chỉ bind", 1),
    ("Các biện pháp trên giảm rủi ro", "được đánh giá trong W9 chưa chứng minh", "được đánh giá trong đồ án chưa chứng minh", 1),
    ("RSS tăng gần tuyến tính",
     "Ở các lần đo sau, bộ đo sẽ ghi độ trễ xuống đĩa theo từng video để phép đo ổn định không bị chính nó làm nhiễu.",
     "Ở tuần 11, bộ đo ghi độ trễ xuống đĩa sau mỗi video; trong lần chạy 60 phút trên test, độ dốc RSS còn 0,087 MB/phút "
     "(results/W11/benchmark/benchmark_summary.json, mục 5.3.12).", 1),
    ("Hệ quả: Svanström không có ảnh nền trời trống", "và chưa làm ở tuần 7 (ADR-0013).",
     "và đồ án chưa thực hiện (hạn chế ghi ở mục 6.2).", 1),
    ("Trên cùng 1.194 frame val.",
     "Trên cùng 1.194 frame val. ở confidence ≥ 0.25. detection của run 14 (model.predict trên video) có 153/1.307 hộp trùng "
     "cùng lớp với IoU 0.5–0.7 (11.7%). trong khi dự đoán ảnh val của run 13 (model.val) chỉ có 7/1.183 (0.6%). Vì vậy P/R "
     "mức ảnh gần như không thấy vấn đề mà tracker gặp. Nguyên nhân chưa xác minh (chế độ suy luận hoặc đầu vào giải mã từ "
     "video so với ảnh JPG); tuần 8 kiểm trên Kaggle. kết quả ở mục 5.4.7.",
     "Trên cùng 1.194 frame val, ở confidence ≥ 0,25, detection của run 14 (model.predict trên video) có 153/1.307 hộp trùng "
     "cùng lớp với IoU 0,5–0,7 (11,7%), trong khi dự đoán ảnh val của run 13 (model.val) chỉ có 7/1.183 (0,6%). Vì vậy P/R "
     "mức ảnh gần như không thấy vấn đề mà tracker gặp. Nguyên nhân được kiểm ở tuần 8 (mục 5.4.7).", 1),
    ("Đối chiếu với kế hoạch ở mục 5.4.2",
     "ADR chiều lệch nhãn, sửa video nhãn lỗi và bổ sung ảnh nền trống chưa làm. Tập âm tính dời sang tuần 9 (ADR-0013, ADR-0014).",
     "tập âm tính được làm ở tuần 8–10 (ADR-0013, ADR-0014, ADR-0018); ADR chiều lệch nhãn, sửa video nhãn lỗi và bổ sung ảnh "
     "nền trống không được thực hiện trong đồ án (mục 6.2).", 1),
    ("Giới hạn: tổng thời lượng âm tính mới có 19 phút", "Wikimedia Commons đo ở tuần 10 sau khi sàng lọc, báo riêng theo nguồn.",
     "Wikimedia Commons và AirBirds được đo ở tuần 10, báo riêng theo nguồn (mục 5.4.9).", 1),
    ("Mục này trả lời câu hỏi nghiên cứu Q3.",
     " Phần độ bền dùng bản nháp của Lê Ngọc An (Issue #189, docs/w11/analysis_5.4.11_draft.md, PR #202); Quang chỉ thêm bảng và "
     "hình sinh từ tệp kết quả và phần đánh giá ngoài phân phối.", "", 1),
    ("Bảng trên giữ nguyên các hàng", "Bảng trên giữ nguyên các hàng và giá trị của bảng luật cảnh báo trong bản v0.8. ", "", 1),
    ("Mã nguồn: https://github.com/itsmarcusduong/uav-airspace-monitoring, tag w14 (release v1.0).",
     "tag w14 (release v1.0).", "tag v1.1 (bản nộp cuối; tag w14 là release v1.0 của tuần 14).", 1),
]
CAPTION_EDITS = [
    # chi sua phan chu sau truong SEQ, de khong lam phang chu thich (tung de lai so "1" thua o cuoi Bang 1)
    (". Mục tiêu định lượng đề xuất (chưa được giảng viên hướng dẫn xác nhận).",
     ". Mục tiêu định lượng do nhóm đề xuất, đã được giảng viên hướng dẫn xác nhận (ADR-0005)."),
    (" (cập nhật tới đợt tuần 11)", ""),
    ("tới đợt tuần 14", "tới bản nộp cuối"), ("tại đợt tuần 14", "ở bản nộp cuối"),
    ("; giữ nguyên bảng của v0.8)", ")"),
    (" (Lê Ngọc An tổng hợp)", ""), (" (Lê Ngọc An; vẽ lại từ sơ đồ Mermaid của bản nháp).", ""),
    (" (Lê Ngọc An; vẽ từ sơ đồ Mermaid của bản nháp).", ""), (" (Lê Ngọc An; ", " ("), (" (Lê Ngọc An)", ""),
    (", trạng thái tại tuần 9", ", trạng thái kiểm ở tuần 9"),
]
HEADING_EDITS = {"1.4 Kết quả dự kiến và đóng góp": "1.4 Kết quả và đóng góp",
                 "4.3.2 Quy tắc R0/R1 của v0.8, ROI và nguồn ngưỡng": "4.3.2 Quy tắc R0/R1, ROI và nguồn ngưỡng",
                 "5.4.2 Kết quả so sánh tuần 4": "5.4.2 Phân tích so sánh các cấu hình detector"}
REMOVE_STARTS = ("Nội dung nhóm viết ở dưới đây:", "Phiên bản v1.0 (đợt tuần 14", "Bản nháp của Lê Ngọc An",
                 "Mục này dùng bản nháp của Lê Ngọc An", "Chương VI dùng bản nháp của Lê Ngọc An")
LIMIT_62 = ("Về độ chính xác và dữ liệu huấn luyện: precision lớp Drone trên test là 0,832, thấp hơn ngưỡng 0,85 (khoảng tin cậy "
            "95% [0,752; 0,912]); trên 137,21 phút video âm tính, luật R1 còn 55,97 cảnh báo sai mỗi giờ, giảm 78,3% so với "
            "258,44 của R0 nhưng vẫn cao cho vận hành thực tế. Tập huấn luyện e1-yolo-v1 giữ nguyên trong toàn bộ đồ án: 5 video "
            "train đã chốt nhãn sai, 123 ảnh train không nhãn có thể chứa vật thể thật và hiện tượng lệch nhãn một frame ở các "
            "video Drone dư một mục nhãn chưa được xử lý (mục 3.2.3, 5.4.5). Thí nghiệm hard negative giảm 98,7% số frame Drone sai trên "
            "neg_eval, từ 12.001 xuống 152, nhưng làm recall Drone trên val giảm 0,031, vượt giới hạn 0,02; vì vậy biến thể hard "
            "negative không được chọn (mục 5.3.10). (Nguồn: "
            "results/W10/kaggle_run_24/w10_test/metrics/test_metrics.json; results/W10/neg_eval/neg_eval_summary.json; "
            "results/W10/hn/hn_decision.json.)")
GLOSSARY_ADD = {
    "A0, B0, P0, P1, T1": "Mã biến thể ablation tuần 12: B0 hệ thống cuối; P0, P1 đổi hậu xử lý NMS; T1 đổi tracker sang BoT-SORT-e1; A0 dùng luật R0",
    "AGPL-3.0": "GNU Affero General Public License 3.0, giấy phép của Ultralytics",
    "Bootstrap": "Lấy mẫu lại có hoàn lại (theo video) để ước lượng khoảng tin cậy",
    "BoT-SORT": "Thuật toán theo dõi đa đối tượng, dùng làm tracker đối chứng",
    "ByteTrack": "Thuật toán theo dõi đa đối tượng tận dụng cả hộp confidence thấp, dùng làm tracker chính",
    "C0, C1, C2": "Cấu hình suy luận của benchmark: C0 PyTorch fp32; C1 PyTorch fp16; C2 TensorRT fp16",
    "CC0, CC BY-NC-SA": "Giấy phép Creative Commons: CC0 từ bỏ quyền; CC BY-NC-SA ghi nguồn, phi thương mại, chia sẻ cùng giấy phép",
    "CI": "Confidence Interval - khoảng tin cậy",
    "CPU, GPU": "Central/Graphics Processing Unit - bộ xử lý trung tâm/đồ họa",
    "E2E": "End-to-End - kiểm thử đầu-cuối",
    "Event recall": "Tỷ lệ sự kiện Drone trong vùng giám sát được hệ thống cảnh báo",
    "Feature freeze": "Khóa weights, cấu hình và mã vận hành (tuần 11) trước benchmark cố định",
    "GT": "Ground Truth - nhãn chuẩn",
    "Hard negative": "Mẫu âm tính khó, dễ bị nhầm thành UAV (chim, máy bay, nền phức tạp)",
    "MOTA": "Multiple Object Tracking Accuracy - độ chính xác theo dõi đa đối tượng",
    "NFR": "Non-Functional Requirement - yêu cầu phi chức năng",
    "p95": "Phân vị 95 của độ trễ: 95% số khung hình xử lý không chậm hơn giá trị này",
    "PR": "Pull Request - yêu cầu gộp mã trên GitHub, có review chéo",
    "R0, R1": "Luật cảnh báo: R0 chỉ dựa trên detection; R1 dựa trên track, xác nhận nhiều khung hình và đa số lớp Drone",
    "RSS": "Resident Set Size - bộ nhớ thường trú của tiến trình",
    "RT-DETR": "Real-Time DEtection TRansformer - detector dựa trên transformer",
    "SHA-256": "Hàm băm dùng để kiểm tra tính toàn vẹn của tệp",
    "Track recall": "Tỷ lệ frame có mục tiêu được một track khớp đúng",
    "U0, U1, U2": "Cấu hình suy luận trên UAVDB: U0 imgsz 640; U1 imgsz 1280; U2 chia ô 640",
    "V0, V1, V2": "Biến thể hậu xử lý detection (ADR-0012): V0 hiện trạng; V1 NMS không xét lớp; V2 NMS cùng lớp",
    "YOLO": "You Only Look Once - họ detector một giai đoạn",
}
TABLE_PT = 9
# chi so thap phan bat dau bang "0." hoac phan tram co mot chu so thap phan; khong dong vao so co dau cham phan nghin (2.413),
# so muc (5.3.10), giay phep (CC BY 4.0) hay ma JSON (font Consolas)
DEC = re.compile(r"(?<=[\s(≥≤])(0|\d{1,2}(?=\.\d%))\.(\d{1,4})(?=%?[\s,;)]|%?\.(?:\s|$)|%?$)")


def ptext(e) -> str:
    return "".join(t.text or "" for t in e.iter(qn("w:t")))


def pstyle(e) -> str:
    ps = e.find(qn("w:pPr"))
    s = ps.find(qn("w:pStyle")) if ps is not None else None
    return s.get(qn("w:val")) if s is not None else ""


def set_text(p, new: str) -> None:
    runs = [r for r in p.runs if r.text]
    if not runs:
        p.add_run(new); return
    runs[0].text = new
    for r in runs[1:]:
        r.text = ""


def replace_in(p, old: str, new: str) -> bool:
    for r in p.runs:
        if old in r.text:
            r.text = r.text.replace(old, new, 1); return True
    if old in p.text:
        set_text(p, p.text.replace(old, new, 1)); return True
    return False


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--src", type=Path, default=SRC)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--check-out", type=Path, default=ROOT / "docs/status/final_v11_check.json")
    a = ap.parse_args()
    d = docx.Document(str(a.src))
    body = d.element.body
    log: dict = {"src": str(a.src.relative_to(ROOT)), "removed": {}, "edits": {}}

    # ---- 1. bo khung template
    els = list(body.iterchildren())
    i0 = next(i for i, e in enumerate(els) if e.tag == qn("w:p") and ptext(e) == "KẾ HOẠCH VIẾT BÁO CÁO VÀ NỘP MINH CHỨNG")
    i1 = next(i for i, e in enumerate(els) if e.tag == qn("w:p") and ptext(e) == "LỜI CẢM ƠN")
    block = els[i0:i1]   # gom doan ngat trang ngay truoc LOI CAM ON; doan ngat trang truoc KE HOACH duoc giu
    assert not any(e.find(".//" + qn("w:sectPr")) is not None for e in block), "khoi bo co sectPr"
    for e in block:
        body.remove(e)
    log["removed"]["template_plan_checklist_elements"] = len(block)
    n = 0
    for t in list(body.iter(qn("w:tbl"))):
        if ptext(t).startswith("Hạn hoàn thành bản nháp"):
            t.getparent().remove(t); n += 1
    log["removed"]["guidance_tables"] = n
    for k in REMOVE_STARTS:
        log["removed"][k] = 0
    els = list(body.iterchildren())
    for i, e in enumerate(els):
        if e.tag != qn("w:p"):
            continue
        t = ptext(e)
        k = next((k for k in REMOVE_STARTS if t.startswith(k)), None)
        if k:
            body.remove(e); log["removed"][k] += 1
        elif pstyle(e) == "Heading2" and t == "Mở đầu":
            body.remove(e); log["removed"]["heading2_mo_dau"] = 1
    exp = {"guidance_tables": 24, "Nội dung nhóm viết ở dưới đây:": 24, "Phiên bản v1.0 (đợt tuần 14": 1, "Bản nháp của Lê Ngọc An": 3,
           "Mục này dùng bản nháp của Lê Ngọc An": 1, "Chương VI dùng bản nháp của Lê Ngọc An": 1, "heading2_mo_dau": 1}
    for k, v in exp.items():
        if log["removed"].get(k) != v:
            raise SystemExit(f"bo {k}: {log['removed'].get(k)} != {v}")

    P = d.paragraphs
    # ---- 2. bia, loi cam on
    cov = P[0]
    if not replace_in(cov, "KHOA CÔNG NGHỆ THÔNG TIN 1", "KHOA TRÍ TUỆ NHÂN TẠO"):
        raise SystemExit("khong thay ten Khoa tren bia")
    ph = next(p for p in P if p.text.startswith("[Khoảng 1 trang. Nêu lời cảm ơn"))
    set_text(ph, ACK[0]); ph.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    cur = ph
    for t in ACK[1:] + ACK_SIGN:
        np_ = copy.deepcopy(cur._p); cur._p.addnext(np_)
        cur = docx.text.paragraph.Paragraph(np_, cur._parent); set_text(cur, t)
        cur.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.RIGHT if t in ACK_SIGN else WD_ALIGN_PARAGRAPH.JUSTIFY
        for r in cur.runs:
            r.bold = t in ACK_SIGN[1:]; r.italic = t == ACK_SIGN[0]
    P = d.paragraphs

    # ---- 3. sua van ban (than bai)
    body_start = next(i for i, p in enumerate(P) if p.text == "MỞ ĐẦU" and p.style.name == "Heading 1")
    for start, old, new, cnt in EDITS:
        hits = [p for p in P[body_start:] if p.text.startswith(start) and old in p.text]
        if len(hits) != cnt:
            raise SystemExit(f"EDIT '{start[:40]}': {len(hits)} doan khop, ky vong {cnt}")
        for p in hits:
            replace_in(p, old, new)
        log["edits"][start[:50]] = len(hits)
    for p in P[body_start:]:
        if p.style.name.startswith("Heading") and p.text in HEADING_EDITS:
            set_text(p, HEADING_EDITS[p.text]); log["edits"].setdefault("headings_renamed", 0); log["edits"]["headings_renamed"] += 1
    n = 0
    for p in P[body_start:]:
        if p.style.name in ("Heading 2", "Heading 3"):
            t = re.sub(r"\s*\((?:Lê Ngọc An, )?tuần \d+(?:–\d+)?(?:, [^()]*)?\)$", "", p.text)
            if t != p.text:
                set_text(p, t); n += 1
    log["edits"]["heading_week_suffix_removed"] = n
    n = 0
    for p in P:
        if p.style.name == "Caption":   # danh sach hinh/bang dung lai tu chu thich khi cap nhat truong
            for o, nw in CAPTION_EDITS:
                k = 0
                while o in p.text:
                    replace_in(p, o, nw); n += 1; k += 1
                    if k > 3:
                        raise SystemExit(f"khong sua duoc chu thich: {p.text[:80]}")
    log["edits"]["caption_edits"] = n
    # so thap phan dau phay trong than bai (khong dong vao ma nguon, duong dan, ten chi so mAP@0.5)
    n = 0
    for p in P[body_start:]:
        if p.style.name not in ("Normal", "List Bullet"):
            continue
        for r in p.runs:
            if r.font.name == "Consolas" or not r.text:
                continue
            t2 = DEC.sub(r"\1,\2", r.text)
            if t2 != r.text:
                n += len(DEC.findall(r.text)); r.text = t2
    log["edits"]["decimal_point_to_comma"] = n
    # them doan han che vao 6.2
    anchor = [p for p in P[body_start:] if p.text.startswith("Tập test của Svanström chỉ có ảnh khả kiến ban ngày")]
    if len(anchor) != 1:
        raise SystemExit("khong tim thay doan neo o 6.2")
    np_ = copy.deepcopy(anchor[0]._p); anchor[0]._p.addnext(np_)
    set_text(docx.text.paragraph.Paragraph(np_, anchor[0]._parent), LIMIT_62)
    log["edits"]["limit_6_2_added"] = 1

    # ---- 4. bang viet tat
    g = next(t for t in d.tables if t.rows[0].cells[0].text.startswith("Từ viết tắt"))
    rows = {}
    for r in g.rows[1:]:
        rows.setdefault(r.cells[0].text.strip(), r.cells[1].text.strip())
    before = len(g.rows) - 1
    rows.update({k: v for k, v in GLOSSARY_ADD.items() if k not in rows})
    tmpl = copy.deepcopy(g.rows[1]._tr)
    for r in list(g.rows[1:]):
        g._tbl.remove(r._tr)
    for k in sorted(rows, key=lambda s: s.lower()):
        tr = copy.deepcopy(tmpl); g._tbl.append(tr)
        row = g.rows[-1]
        for c, v in zip(row.cells, (k, rows[k])):
            set_text(c.paragraphs[0], v)
            for extra in c.paragraphs[1:]:
                extra._p.getparent().remove(extra._p)
    log["edits"]["glossary_rows"] = {"before": before, "after": len(rows)}

    # ---- 5. phu luc D: dong W14
    ev14 = json.loads((ROOT / "Evidence/W14/test-results.json").read_text(encoding="utf-8"))
    n14 = sum(c["status"] == "PASS" for c in ev14["checks"])
    hit = 0
    for t in d.tables:
        for r in t.rows:
            if r.cells[0].text.strip() == "W14" and "Evidence/W14 (tuần này)" in r.cells[3].text:
                set_text(r.cells[3].paragraphs[0], f"{n14}/{len(ev14['checks'])} PASS"); hit += 1
    if hit != 1:
        raise SystemExit("khong cap nhat duoc dong W14 o Phu luc D")

    # ---- 6. dinh dang
    st = {s.name: s for s in d.styles if s.type == 1}
    h1 = st["Heading 1"]; h1.font.color.rgb = RGBColor(0, 0, 0)
    for p in d.paragraphs:
        if p.style.name == "Heading 1":
            for r in p.runs:
                r.font.color.rgb = RGBColor(0, 0, 0)
    st["Heading 2"].font.size = Pt(13); st["Heading 2"].font.name = "Times New Roman"
    st["Heading 3"].font.size = Pt(12); st["Heading 3"].font.italic = True; st["Heading 3"].font.name = "Times New Roman"
    n = 0
    P = d.paragraphs
    body_start = next(i for i, p in enumerate(P) if p.text == "MỞ ĐẦU" and p.style.name == "Heading 1")
    for p in P[body_start:]:
        if p.style.name in ("Normal", "List Bullet") and p.text.strip() and p.paragraph_format.alignment is None \
                and not any(r.font.name == "Consolas" for r in p.runs) and not p._p.xpath(".//w:drawing"):
            p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY; n += 1
    log["edits"]["paragraphs_justified"] = n
    els = list(body.iterchildren())
    n = 0
    for i, e in enumerate(els):
        if e.tag == qn("w:tbl") and i > 0 and pstyle(els[i - 1]) == "Caption" and ptext(els[i - 1]).startswith("Bảng"):
            for rr in e.iter(qn("w:r")):
                rpr = rr.find(qn("w:rPr"))
                if rpr is None:
                    rpr = rr.makeelement(qn("w:rPr"), {}); rr.insert(0, rpr)
                for tag in ("w:sz", "w:szCs"):
                    el = rpr.find(qn(tag))
                    if el is None:
                        el = rpr.makeelement(qn(tag), {}); rpr.append(el)
                    el.set(qn("w:val"), str(TABLE_PT * 2))
            n += 1
    log["edits"]["tables_font_9pt"] = n
    # danh so cong thuc (hai anh cong thuc o muc 2.1.3, khong co chu thich Hinh)
    els = list(body.iterchildren())
    eq = []
    for i, e in enumerate(els):
        if e.tag == qn("w:p") and e.xpath(".//w:drawing"):
            nb = [x for x in (els[i - 1], els[i + 1]) if x.tag == qn("w:p")]
            if not any(pstyle(x) == "Caption" and ptext(x).startswith("Hình") for x in nb):
                eq.append(e)
    if len(eq) != 2:
        raise SystemExit(f"{len(eq)} anh cong thuc, ky vong 2")
    sec = d.sections[0]; width = sec.page_width - sec.left_margin - sec.right_margin
    for k, e in enumerate(eq, 1):
        p = docx.text.paragraph.Paragraph(e, None)
        pf = p.paragraph_format; pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pf.tab_stops.add_tab_stop(int(width / 2), WD_TAB_ALIGNMENT.CENTER); pf.tab_stops.add_tab_stop(width, WD_TAB_ALIGNMENT.RIGHT)
        first = e.find(qn("w:r"))
        tr = first.makeelement(qn("w:r"), {}); tr.append(tr.makeelement(qn("w:tab"), {})); first.addprevious(tr)
        p.add_run("\t" + f"(2.{k})")
    log["edits"]["equations_numbered"] = len(eq)

    # ---- 6b. mau quyen cua Khoa (GVHD gui 08/12/2026): bia, gay, trang lot, de cuong, phan cong, section, kieu chu
    ptit_template.apply(d, log)

    a.out.parent.mkdir(parents=True, exist_ok=True)
    d.save(str(a.out))

    # ---- 7. kiem tra (doc lai)
    d2 = docx.Document(str(a.out))
    allt_body = [p.text for p in d2.paragraphs if p.style.name != "Table of Figures"] + [c.text for t in d2.tables for r in t.rows for c in r.cells]
    bad = [s for s in ("Nội dung nhóm viết", "[Khoảng 1 trang", "Hạn hoàn thành bản nháp", "CHECKLIST TRƯỚC KHI NỘP",
                       "KẾ HOẠCH VIẾT BÁO CÁO", "KHOA CÔNG NGHỆ THÔNG TIN 1", "chưa được giảng viên hướng dẫn xác nhận",
                       "Bản nháp của Lê Ngọc An", "của v0.8", "đợt tuần 14") if any(s in t for t in allt_body)]
    src = docx.Document(str(a.src))

    def content_tables(doc):
        out, els_ = [], list(doc.element.body.iterchildren())
        for i, e in enumerate(els_):
            if e.tag == qn("w:tbl") and i > 0 and pstyle(els_[i - 1]) == "Caption" and ptext(els_[i - 1]).startswith("Bảng"):
                out.append([[c.text for c in r.cells] for r in docx.table.Table(e, doc._body).rows])
        return out
    t_old, t_new = content_tables(src), content_tables(d2)
    changed = [i for i, (x, y) in enumerate(zip(t_old, t_new)) if x != y]
    log["check"] = {"template_residue": bad, "content_tables": [len(t_old), len(t_new)], "content_tables_changed": changed,
                    "headings_with_week_suffix": [p.text for p in d2.paragraphs if p.style.name.startswith("Heading") and re.search(r"\(tuần \d", p.text)]}
    if bad or len(t_old) != len(t_new) or changed != [len(t_old) - 2] or log["check"]["headings_with_week_suffix"]:
        raise SystemExit(f"kiem tra that bai: {log['check']}")
    a.check_out.parent.mkdir(parents=True, exist_ok=True)
    a.check_out.write_text(json.dumps(log, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("saved", a.out, json.dumps(log["check"], ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
