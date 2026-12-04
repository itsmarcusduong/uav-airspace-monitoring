# W12 (đợt 06/12–07/12/2026, ADR-0017): ablation và kiểm định thống kê

Mốc:
- Thang chấm cột E1, W12: "hoàn thiện thực nghiệm/ablation".
- `docs/w10/W10_W14_PLAN.md` mục Tuan12: bảng ablation trên cùng dữ liệu; mô hình cuối ≥ 3 seed; kiểm định ghép cặp bootstrap theo video.
- ADR-0011 mục 5: OOD và biến đổi tổng hợp chỉ để đánh giá, không dùng để chọn mô hình hay ngưỡng.
- Feature freeze W11 (`data/manifests/freeze_w11.json`, `docs/w11/W11_PLAN.md` mục A).

Viết ngày 04/12/2026, sau khi chốt W11 (tag `w11`, merge `a40718b`) và trước mọi job W12. Hướng ablation UAVDB lấy từ đề xuất của Lê Ngọc An (tin nhắn 04/12). **Luật ở mục A–C được merge, và An duyệt, trước khi chạy job tương ứng; không sửa luật sau khi có kết quả.** Sai lệch (nếu có) ghi ở mục G, không đổi số đã đo.

## Nguyên tắc chung
1. **W12 không thay đổi hệ thống cuối.** Hệ thống đã khóa ở W11 và đã đánh giá trên test ở W10 (run 24). Ablation trả lời câu hỏi "mỗi thành phần đóng góp bao nhiêu":
   - kết quả dùng làm bằng chứng cho các lựa chọn đã có;
   - nếu một biến thể tốt hơn có ý nghĩa, ghi vào hạn chế và hướng phát triển;
   - không đổi cấu hình sau khi đã xem test.
   Thay đổi phần đã khóa vẫn cần ADR và phải cập nhật `freeze_w11.json` trong cùng PR.
2. **Chọn trên val, không nhìn test.** Test Svanström không được dùng trong W12. Phần UAVDB (mục B) chọn trên split val của UAVDB và chỉ chạy cấu hình được chọn trên split test của UAVDB **một lần**.
3. **Một yếu tố mỗi biến thể**, so với hệ thống cuối B0. Dùng cùng dữ liệu, cùng stride, cùng mã đánh giá với run 24 (`scripts/experiments/w10_test_metrics.py`).
4. **Thống kê.**
   - Đơn vị phân tích là video, hoặc nhóm camera với UAVDB.
   - So sánh ghép cặp bootstrap 10.000 lần, seed **20261206**.
   - "Khác có ý nghĩa": CI 95% của Δ không chứa 0.
   - Với mAP@0.5:0.95 một seed: |Δ| < 0,01 coi là hòa dù CI không chứa 0, theo project instructions mục 1b.
   - Báo mọi biến thể đã chạy, kể cả biến thể kém.
5. Không huấn luyện mô hình mới trong W12.

## Issue và phân công (milestone Tuan12)
| Issue | Việc | Phụ trách | Review |
|---|---|---|---|
| #205 W12-01 | Luật W12 (tệp này); ablation một yếu tố trên val Svanström (mục A, Kaggle run 28) | Quang | An |
| #206 W12-02 | Ablation suy luận trên UAVDB: chọn trên val, báo test một lần (mục B, run 29a/29b); sửa kiểm tra tệp bị bỏ qua trong `build_evidence` (góp ý của An ở #204) | Quang | An |
| #207 W12-03 | Duyệt luật W12 trước khi chạy; kiểm chồng lấn nhóm camera giữa val và test của UAVDB (mục B.5) | An | Quang |
| #208 W12-04 | Phân tích ablation và kiểm định; nháp mục 5.4.12 | An | Quang |
| #209 W12-05 | Báo cáo W12, v0.12, Evidence/W12, README | Quang | An |

## A. Ablation một yếu tố trên val Svanström (run 28)
**Mốc B0** là hệ thống cuối đã khóa:
- weights v1 s20261030 (`a3de1e01…`);
- C0: PyTorch fp32, conf 0,1, NMS cùng lớp IoU 0,5, imgsz 640;
- ByteTrack-e1, ROI `center_hex`, cảnh báo R1.

Run 28 chạy B0 và các biến thể bên dưới trên **38 video val**. Pipeline từng frame giống run 24; lượt AP dùng conf 0,001, stride 10.

| Mã | Yếu tố đổi | Giá trị | Ghi chú |
|---|---|---|---|
| B0 | — | hệ thống cuối | Mốc so sánh; qua cổng tái tạo (dưới) |
| P0 | Hậu xử lý detector | NMS cùng lớp IoU 0,7 (mặc định Ultralytics, V0 của ADR-0012) | Kiểm lại lựa chọn V2 trên hệ thống cuối |
| P1 | Hậu xử lý detector | NMS không xét lớp IoU 0,5 (V1 của ADR-0012) | Viết trong tệp job, không sửa `scripts/pipeline` (đã khóa) |
| T1 | Tracker | BoT-SORT-e1 (`configs/tracker_botsort_e1.yaml`) | W5 so trên weights cũ (hòa); W12 so lại trên hệ thống cuối |
| A0 | Luật cảnh báo | R0 (cảnh báo theo frame) | Tính từ cùng track của B0, không cần chạy lại detector |

Lấy lại từ tuần trước, không chạy lại (cùng val, cùng mã đánh giá; ghi nguồn trong bảng ablation):
- **seed:** 3 seed của v1 và 3 seed của `-hn` (W10, `results/W10/hn/hn_decision.json`);
- **runtime:** C0, C1, C2, CPU (W9, `results/W09/benchmark/benchmark_summary.json`);
- **imgsz huấn luyện** (W4, `results/W04/comparison_w4.csv`; mô hình khác B0, chỉ ghi là tham khảo).

**Chỉ số** (giống run 24): mAP@0.5, mAP@0.5:0.95, AP@0.5 theo lớp; P/R Drone tại conf 0,25; track recall gộp; ID switch / 1000 frame GT; event recall R1 (hoặc R0 với A0); số cảnh báo sai trên video không Drone của val. Δ so với B0 kèm CI 95% ghép cặp theo video.

**Cổng run 28:**
- `w11_freeze.py --check` PASS ở đầu job;
- B0 chạy hết 38 video;
- track của B0 qua cổng tái tạo W9 (`scripts/experiments/w9_bench_select.py`, `gate_b`) so với run 17 trên val: ≥ 99% dòng track khớp, sự kiện R1 trùng.

Nếu cổng không đạt, không báo biến thể nào và ghi vào mục G.

## B. Ablation suy luận trên UAVDB (run 29a: val; run 29b: test một lần)
Câu hỏi: lỗi trên UAVDB ở W11 (vật thể rất nhỏ, cạnh GT trung vị 22 px ở ảnh gốc, khoảng 7 px sau khi thu về 640) có giảm được bằng cách đưa nhiều điểm ảnh hơn vào detector không, khi **giữ nguyên weights và mọi ngưỡng**? Không huấn luyện trên UAVDB.

1. **Cấu hình** (chỉ đổi cách đưa ảnh vào detector; conf 0,1 cho phát hiện vận hành, conf 0,001 cho AP; NMS cùng lớp IoU 0,5):
   - **U0**: imgsz 640 (như W11, mốc);
   - **U1**: imgsz 1280;
   - **U2**: chia ô 640×640, chồng 64 px, số ô `ceil((W−64)/576) × ceil((H−64)/576)` đặt đều (ảnh 1920×1080: 4×2 ô). Hộp đưa về toạ độ ảnh gốc, gộp mọi ô rồi NMS cùng lớp IoU 0,5. Mỗi ô dùng imgsz 640.
2. **Chỉ số chính** (giống W11 mục D): AP@0.5 lớp Drone trên split val của UAVDB.
3. **Ràng buộc** đo trên T4, batch 1, tính cả tiền xử lý và gộp ô: thông lượng ≥ 15 ảnh/s và p95 ≤ 500 ms mỗi ảnh (NFR1). Cấu hình không đạt bị loại.
4. **Luật chọn:**
   - Trong các cấu hình đạt ràng buộc, chọn cấu hình có AP@0.5 Drone cao nhất trên val.
   - Nếu chênh với U0 < 0,01, giữ U0 (hòa).
   - Chạy cấu hình được chọn **một lần** trên test UAVDB (run 29b). So với run 27d bằng bootstrap ghép cặp theo nhóm camera (5 nhóm, nên CI rộng; báo kèm số nhóm).
   - Nếu chọn U0, không chạy 29b.
5. **Kiểm độc lập val–test:**
   - Run 29a ghi danh sách nhóm camera (`dXcY`) của val và test.
   - Nếu hai split có chung nhóm, kết quả test ghi rõ "val và test cùng nhóm camera, đánh giá lạc quan". Không đổi luật.
6. **Chỉ số phụ chẩn đoán**, không dùng để chọn: recall không xét lớp tại conf 0,25, IoU ≥ 0,5, báo riêng cho từng cấu hình.
7. **Phạm vi:** cấu hình U1/U2 là chế độ tùy chọn cho camera độ phân giải cao. **Không áp vào hệ thống chính:** ảnh Svanström 640×512, phóng lên sẽ đổi kết quả đã chốt. Đường mặc định C0 phải giữ nguyên (`w11_freeze.py --check` PASS).

## C. Anti-UAV300
Lỗi chính ở W11 là nhầm lớp, không phải vật thể nhỏ (cạnh GT trung vị 122 px). Vì vậy U1/U2 không phù hợp. W12 không chạy thêm Anti-UAV300, vì:
- cần tách thêm bản con từ split val;
- không đủ thời gian trong hai ngày.

Ghi là giới hạn. Hướng phát triển: NMS không xét lớp cho cặp Drone–Airplane, hoặc tinh chỉnh với dữ liệu UAV góc gần đã kiểm license. Nếu làm sau W12, phải đăng ký trước phạm vi tham số và luật chọn, chỉ chọn trên val Anti-UAV, và không dùng test hay bất kỳ kết quả OOD nào để điều chỉnh (An, 05/12).

## D. Đầu ra và bằng chứng
- `results/W12/kaggle_run_28/`, `kaggle_run_29a/` (và `29b/` nếu có): chỉ CSV/JSON, không ảnh hay video.
- `results/W12/ablation/ablation_summary.json` do `scripts/experiments/w12_ablation_metrics.py` tạo: mọi biến thể kèm Δ, CI, cờ hòa/khác có ý nghĩa.
- `results/W12/uavdb/uavdb_selection.json` do `scripts/experiments/w12_uavdb_select.py` tạo: luật B.4 áp ngoài Kaggle.
- Mọi số tính lại được ngoài Kaggle. `build_evidence.py --weeks W12` kiểm lại khi chốt tuần.

## G. Sai lệch
(trống)
