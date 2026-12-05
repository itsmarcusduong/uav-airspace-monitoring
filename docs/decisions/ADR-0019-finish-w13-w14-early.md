# ADR-0019: Hoàn thiện W13 và W14 trong ngày 05–06/12/2026

- Trạng thái: **Accepted** (Quang đề xuất 05/12/2026; Lê Ngọc An yêu cầu sửa rồi approve PR #223 ngày 05/12/2026).
- Liên quan: ADR-0017 (lịch rút gọn W10–W14), ADR-0010 (cấu trúc GitHub/evidence), Đề cương mục 10 (tag bắt buộc W14); `docs/w13/W13_W14_PLAN.md`.

## Bối cảnh
- [DOCUMENT] ADR-0017 xếp W12 vào 06–07/12, W13 vào 08/12 và W14 vào 09/12; hạn của GVHD là trước 10/12/2026.
- W12 đã chốt sớm ngày 05/12, ở PR #216 (commit `fc2cff3`).
- Ngày 05/12, Quang quyết định hoàn thiện W13 và W14 ngay trong 05–06/12, để giữ 07–09/12 làm dự phòng trước hạn.

## Quyết định [DECISION]
1. **Lịch mới.** Nội dung các milestone không đổi so với ADR-0017.

   | Milestone | Ngày | Mốc theo thang chấm GVHD |
   |---|---|---|
   | Tuan13 | 05/12–06/12 (sáng) | Demo rehearsal, hoàn thiện quyển |
   | Tuan14 | 06/12 | Release cuối `v1.0`, **tag `w14`**, nộp |

   07–09/12 là dự phòng: chỉ sửa lỗi quyển hoặc demo do GVHD hoặc An phát hiện, không thêm thí nghiệm.
2. **Hệ thống không đổi.** Demo và quyển dùng đúng hệ thống đã khóa ở W11 (`data/manifests/freeze_w11.json`). Không huấn luyện, không chọn lại, không mở thêm test.
3. **Video demo được chọn theo luật đặt trước**, ghi trong `docs/w13/W13_W14_PLAN.md` mục A trước khi chạy job demo.
4. **Mỗi milestone vẫn đủ thành phần:**
   - issue: mỗi sinh viên một kết quả;
   - PR có reviewer chéo;
   - `Evidence/W13/`, `Evidence/W14/`;
   - hai báo cáo Word → PDF: v0.13, và bản cuối v1.0 ở W14.
5. **Review của An** giữ nguyên ADR-0017 mục 5: PR có luật hoặc ADR chờ tối đa 6 giờ; PR khác merge được, An review sau merge.

## Hệ quả
- W13 và W14 rơi vào cuối tuần. Nếu An không kịp review hay viết phần được giao, Quang ghi rõ phần chưa duyệt trong báo cáo và hoàn thiện ở ngày dự phòng.
- Ngày nộp thực tế có thể sớm hơn mốc của thang chấm (08/12, 09/12). Báo cáo không ghi "nộp muộn" hay "nộp sớm"; chỉ ghi ngày thực.
