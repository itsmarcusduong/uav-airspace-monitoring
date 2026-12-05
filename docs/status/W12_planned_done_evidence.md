# W12 (đợt 06–07/12/2026, ADR-0017): Planned / Done / Evidence / Problems / Next

Milestone `Tuan12`. Luật viết trước và An approve trước mọi job: `docs/w12/W12_PLAN.md` (PR #210). Phân tích: `docs/w12/analysis_5.4.12_draft.md` (Lê Ngọc An, #208). Evidence: `Evidence/W12/`, tạo bằng `scripts/reporting/build_evidence.py` sau pytest. Commit cuối tuần ghi trong báo cáo W12. Tag không bắt buộc ở W12 (Đề cương mục 10).

W12 không thay đổi hệ thống đã khóa ở W11 và không dùng test Svanström. Ablation là bằng chứng cho các lựa chọn đã có.

| Issue | Planned | Done | Evidence | Trạng thái |
|---|---|---|---|---|
| #205 W12-01 (Quang) | Luật W12; ablation một yếu tố trên val (run 28) | Luật được An approve (#210). Job và script tính ngoài Kaggle (#212). Run 28 PASS: B0 qua cổng tái tạo so với run 17 (11.474/11.474 dòng track, 25/25 sự kiện R1); bootstrap ghép cặp 10.000 lần, seed 20261206 (#213) | `docs/w12/W12_PLAN.md`, `results/W12/kaggle_run_28/`, `results/W12/ablation/` | DONE |
| #206 W12-02 (Quang) | Ablation suy luận UAVDB (U0/U1/U2): chọn trên val, báo test một lần; sửa kiểm tra tệp vắng mặt trong `build_evidence` | Kiểm tra tệp vắng mặt (#211). Run 29a PASS; luật B.4 chọn **U0**, nên **không chạy test UAVDB** (#214) | `results/W12/kaggle_run_29a/`, `results/W12/uavdb/uavdb_selection.json` | DONE |
| #207 W12-03 (An) | Duyệt luật W12 trước khi chạy; kiểm chồng lấn nhóm camera val/test UAVDB | An approve #210 trên commit `0d3d383`. Val và test **không chung nhóm camera** (kiểm ở B.5) | PR #210; `uavdb_selection.json` | DONE |
| #208 W12-04 (An) | Phân tích ablation, nháp mục 5.4.12 | An báo đã cập nhật nháp gồm run 29a; chờ PR lên repo | `docs/w12/analysis_5.4.12_draft.md` | Chờ PR |
| #209 W12-05 (Quang) | Báo cáo W12, v0.12, Evidence/W12, README | Báo cáo công việc, v0.12 (thêm 5.3.13), Evidence/W12, README | `reports/w12/`, `Evidence/W12/` | Bản nộp |

## Kết quả chính

### Ablation trên val Svanström (run 28; 38 video; Δ = biến thể − B0, CI 95% ghép cặp theo video)
Nguồn: `results/W12/ablation/ablation_summary.json`. B0 trên val: mAP@0.5 0,757, mAP@0.5:0.95 0,310, AP@0.5 Drone 0,815, P/R Drone 0,867/0,872, ID switch 1,98 trên 1000 frame GT, event recall R1 1,0, cảnh báo sai R1 trên video không Drone 0/giờ.

| Biến thể (một yếu tố) | AP@0.5 Drone | Precision Drone | ID switch / 1000 frame GT | Cảnh báo sai R1 / giờ | Kết luận theo luật |
|---|---|---|---|---|---|
| P0: NMS cùng lớp 0,7 | −0,011 [−0,018; −0,002] | −0,115 [−0,146; −0,081] | +16,03 [+6,43; +28,68] | 0 | Kém hơn có ý nghĩa ở ba chỉ số. mAP@0.5:0.95 +0,009 là hòa (< 0,01). Xác nhận lựa chọn V2 |
| P1: NMS không xét lớp 0,5 | −0,003 [−0,008; +0,002] | +0,008 [0,000; +0,020] | −0,86 [−1,90; 0,00] | 0 | Không khác có ý nghĩa |
| T1: BoT-SORT-e1 | 0 (cùng detector) | 0 | −0,09 [−0,60; +0,36] | +16,4 [0; +49,4] | Không khác có ý nghĩa |
| A0: luật R0 (cùng track B0) | — | — | — | +114,6 [+32,5; +214,1] | R0 có nhiều cảnh báo sai hơn có ý nghĩa, event recall bằng R1 |

Lấy lại từ tuần trước, khác cách đánh giá nên không đặt chung cột với B0:
- 3 seed v1 và `-hn` (W10, `results/W10/hn/hn_decision.json`);
- runtime C0/C1/C2/CPU (W9);
- imgsz huấn luyện (W4).

### Ablation suy luận UAVDB val (run 29a; 2.720 ảnh, 4 nhóm camera)
Nguồn: `results/W12/uavdb/uavdb_selection.json`.

| Cấu hình | AP@0.5 Drone | Recall Drone @0,25 | Recall không xét lớp (chẩn đoán) | Ảnh/s | p95 (ms) | NFR1 |
|---|---|---|---|---|---|---|
| U0 imgsz 640 | 0,0001 | 0,0007 | 0,003 | 92,1 | 11,7 | đạt |
| U1 imgsz 1280 | 0,0088 | 0,032 | 0,151 | 49,4 | 28,1 | đạt |
| U2 chia ô 640 | 0,0325 | 0,117 | 0,566 | 7,07 | 252,9 | không đạt |

Luật B.4:
- U2 bị loại vì không đạt NFR1.
- U1 hơn U0 0,0087, dưới ngưỡng 0,01, nên hòa. Kết quả: **giữ U0**, không chạy test UAVDB.
- Val (d1c1, d2c3, d3c2, d4c4) và test (d1c3, d2c0, d3c4, d4c0, d4c6) không chung nhóm camera.

## Problems
1. **Ngưỡng hòa 0,01 thô khi AP gần 0.** Theo tỷ lệ, U1 cao hơn U0 khoảng 90 lần nhưng vẫn tính là hòa. Luật đặt trước nên không đổi; ghi vào hạn chế.
2. **Lỗi OOD có hai phần** (thăm dò sau khi xem số, không phải kết luận nhân quả):
   - Khi chia ô, recall không xét lớp tăng từ 0,003 lên 0,566, tức thiếu điểm ảnh giải thích phần lớn chuyện "không thấy".
   - Recall Drone chỉ 0,117, tức chuyện gọi sai lớp vẫn còn, giống Anti-UAV300 ở W11.
3. **U2 chạy từng ô một** (8 ô, batch 1) nên không đạt NFR1. Gộp ô thành một batch có thể đạt; đây là hướng phát triển, chưa thử.
4. **Cảnh báo sai mỗi giờ trên val có CI rộng**, vì tổng thời lượng video không Drone trên val ngắn.
5. **Run 29a phải chạy lại tay.** Bản do Actions đẩy bị QUEUED khoảng 48 phút (GPU đang chạy run 28) rồi bị huỷ. Lần chạy tay đầu không lưu Output; lần sau (Save & Run All) lấy được bằng job `fetch`.
6. **Nháp 5.4.12 của An chưa lên repo** lúc dựng bản này. v0.12 dùng bản tạm của Quang cho 5.4.12 và ghi rõ điều đó.

## Next (W13, 08/12: demo, quyển)
- Video demo với hệ thống cuối (B0: dashboard và cảnh báo R1), tập dượt.
- Hoàn thiện Chương V–VI, kết luận (gồm hạn chế độ bền, OOD, ngưỡng hòa, gộp ô), tài liệu tham khảo; đọc soát toàn bộ.
- Báo cáo W13, v0.13. W14 (09/12): release `v1.0`, tag `w14`.
