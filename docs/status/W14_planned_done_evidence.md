# W14 (06/12/2026, ADR-0019): Planned / Done / Evidence / Problems / Next

Milestone `Tuan14`, release cuối. Tag `w14` bắt buộc (Đề cương mục 10); release `v1.0` (Latest) đính hai PDF. Evidence: `Evidence/W14/`. W14 không chạy Kaggle, không đổi hệ thống đã khóa ở W11.

| Issue | Planned | Done | Evidence | Trạng thái |
|---|---|---|---|---|
| #221 W14-01 (Quang) | Quyển v1.0, README cuối, Evidence/W14, báo cáo W14, release v1.0, tag w14 | Phụ lục A–E sinh từ tệp trong kho; quyển v1.0; README (video demo, lệnh chạy lại); Evidence/W14 | `reports/w14/`, `Evidence/W14/` | Bản nộp |
| #222 W14-02 (An) | Review cuối toàn quyển và release: đối chiếu số với Evidence, kiểm link | Chờ An | PR chốt W14 | Đang làm |

## Kiểm tra trong Evidence/W14
- Hệ thống vẫn khớp `freeze_w11.json`.
- Evidence W01–W13 còn nguyên: SHA-256 trong `manifest.json` khớp tệp, mọi kiểm tra PASS.
- Đủ hai báo cáo cho W2–W13; có quyển v1.0 với 5 phụ lục, không còn ô "Nhóm điền".
- README không dẫn tới đường dẫn không tồn tại; không có video hay weights trong kho.

## Problems
- Không có thí nghiệm mới; các hạn chế ở Chương VI giữ nguyên.
- Tag và release tạo bằng trình duyệt hoặc GitHub Desktop (proxy chặn API); hai PDF do Quang đính.

## Next
- Bảo vệ đồ án. Hướng phát triển ở mục 6.3 của quyển.
