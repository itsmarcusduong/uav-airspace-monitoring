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
