# Bản nộp cuối v1.1 (milestone BanNopCuoi, #231, #232)

Rà soát 06/12/2026 sau release v1.0 (tag `w14`). Không đổi số liệu: v1.1 dựng tất định từ `reports/w14/E1_DoAn_v1.0_W14.docx` bằng `scripts/reporting/build_final_v11.py`. Kết quả kiểm ở `docs/status/final_v11_check.json`:
- 65/65 bảng nội dung giữ nguyên; chỉ bảng Phụ lục D đổi ô W14 thành số PASS của Evidence/W14;
- không còn khung template;
- không còn tiêu đề có hậu tố "(tuần N)".

## Đã sửa
- **Bỏ khung template:**
  - trang "Kế hoạch viết báo cáo", "Checklist trước khi nộp";
  - 24 hộp "Hạn hoàn thành bản nháp";
  - 24 dòng "Nội dung nhóm viết ở dưới đây:";
  - tiêu đề "Mở đầu" lặp; ghi chú phiên bản; 5 ghi chú quá trình tích hợp bản nháp.
- **Nội dung:**
  - Lời cảm ơn; tên Khoa trên bìa: Khoa Trí tuệ Nhân tạo;
  - Bảng 1: GVHD đã xác nhận (ADR-0005 Accepted, #7);
  - sửa 18 câu lỗi thời sang trạng thái cuối;
  - thêm một đoạn ở mục 6.2: precision Drone, cảnh báo sai trên tập âm tính, nhãn train chưa sửa, kết quả hard negative. Chỉ dùng số đã có trong quyển.
- **Định dạng:**
  - thân bài căn đều hai bên; Heading 1 màu đen; Heading 2 cỡ 13; Heading 3 nghiêng;
  - chữ trong mọi bảng nội dung 9 pt; số thập phân dùng dấu phẩy ở các chỗ còn dấu chấm;
  - đánh số công thức (2.1), (2.2); bảng viết tắt từ 24 lên 49 mục, bỏ mục "API" lặp, sắp xếp theo chữ cái.

## Cần nhóm quyết định
- **Lời cảm ơn:** Claude viết nháp; An và Quang chỉnh lại cho đúng giọng của nhóm (#232).
- **Tên Khoa trên bìa:** đổi theo Quang ngày 06/12/2026 (Khoa Trí tuệ Nhân tạo). Tài liệu dự án cũ ghi "Khoa CNTT1".
- **Công cụ AI:** nếu quy định của Khoa hoặc Học viện yêu cầu khai báo việc dùng công cụ AI hỗ trợ (viết mã, soạn tài liệu), cần thêm một đoạn khai báo. Builder chưa thêm đoạn này.

## Cập nhật 08/12/2026: theo mẫu quyển của Khoa (GVHD gửi "Mau_quyen_DATN_Khoa_CNTT1")
Thực hiện trong `scripts/reporting/ptit_template.py`, gọi từ `build_final_v11.py`; không đổi số liệu, không đổi 65 bảng nội dung.
- **Thêm theo thứ tự của mẫu:** bìa có gáy (gáy: nhóm, họ tên, tên đề tài rút gọn), trang lót, đề cương đồ án tốt nghiệp theo nhóm (nội dung 6 chương, 6 tài liệu tham khảo chính, ngày giao 27/09/2026), Phụ lục 1 "Bảng phân công công việc" theo từng chương, mỗi dòng ghi Issue/PR (lấy từ Bảng 2 và Phụ lục D).
- **Đánh số trang:** bìa → Phụ lục 1 không đánh số; Lời cảm ơn → Danh sách bảng đánh i, ii…; từ Mở đầu đánh 1, 2….
- **Định dạng:** lề trái 30, phải 20, trên 25, dưới 25 mm; thân bài Times New Roman 13; tên chương in hoa đậm 16; mục 1.1 đậm 14; mục con 1.1.1 đậm 13 (bỏ nghiêng); mục nhỏ đậm nghiêng; cách sau tiêu đề 6 pt.
- **Header/footer:** header ghi tên chương (STYLEREF); footer "Đồ án tốt nghiệp Đại học – Lê Ngọc An, Dương Minh Quang" và số trang. Mẫu đặt "Đồ án tốt nghiệp Đại học" ở header trái, nhưng tên chương dài tới 53 ký tự in hoa không vừa cùng một dòng ở cỡ 12, nên dòng này chuyển xuống footer.
- **Thuật ngữ viết tắt:** 3 cột (viết tắt, viết đầy đủ, ý nghĩa), sắp xếp a, b, c; đổi tên mục thành "THUẬT NGỮ VIẾT TẮT"; "DANH MỤC TÀI LIỆU THAM KHẢO" thành "TÀI LIỆU THAM KHẢO".
- **Kết quả:** 124 trang (105 trang trước đó; tăng do cỡ chữ 13, lề mới và 5 trang mới).
- **Còn để trống, tô vàng "[cần điền]":** lớp của từng sinh viên, khoá, ngành đào tạo, bộ môn, ngày nộp quyển. Chữ ký trên đề cương và phân công ký tay.
- **Giữ nguyên, cần nhóm quyết:** hai trang "Nhận xét, đánh giá, cho điểm" (có trong mẫu E1 cũ, không có trong mẫu Khoa); tên Khoa trên bìa là "Khoa Trí tuệ Nhân tạo" trong khi mẫu in "Khoa Công nghệ Thông tin 1".
