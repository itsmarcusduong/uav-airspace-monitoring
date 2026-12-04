# W11 (đợt 03–05/12/2026, ADR-0017) — Planned / Done / Evidence / Problems / Next

Milestone `Tuan11`. Kế hoạch và luật viết trước: `docs/w11/W11_PLAN.md` mục A–D. PR #191 được An approve trước mọi job. Sai lệch G1–G6 đều được ghi trước khi có số của nguồn tương ứng. Phân tích: `docs/w11/analysis_5.4.11_draft.md` (Lê Ngọc An, PR #202). Evidence: `Evidence/W11/`, tạo bằng `scripts/reporting/build_evidence.py` sau pytest. Đề cương mục 10 bắt buộc tag ở W11: tag `w11`.

W11 chỉ báo cáo. Không chọn lại mô hình, ngưỡng, ROI hay tracker. Số độ chính xác trên test gốc vẫn là số của run 24 (W10).

| Issue | Planned | Done | Evidence | Trạng thái |
|---|---|---|---|---|
| #185 W11-01 (Quang) | Feature freeze: khóa weights, cấu hình, mã pipeline bằng SHA-256 và bộ kiểm | Tệp khóa `freeze_w11.json` gồm weights `a3de1e01…`, tham số C0, 4 cấu hình, mã `scripts/pipeline`, `scripts/alert`, danh sách test. `w11_freeze.py --check` chạy trong pytest và trong mọi job W11 | `data/manifests/freeze_w11.json`, `scripts/experiments/w11_freeze.py` | DONE |
| #186 W11-02 (Quang) | Benchmark cố định C0 trên test ×3; chạy ổn định 60 phút, ghi độ trễ xuống đĩa | Run 26 qua cổng tái tạo (10.469/10.469 dòng track, 14/14 sự kiện R1 trùng run 24). NFR1 đạt: **90,76 FPS**, p95 total **12,02 ms** (trung vị 3 lần). Chạy 60,04 phút: RSS phút 60 / phút 10 = **1,0027**, không lỗi; độ dốc RSS 0,087 MB/phút (W9: 1,76) | `results/W11/kaggle_run_26/`, `results/W11/benchmark/benchmark_summary.json` | DONE |
| #187 W11-03 (Quang) | Độ bền dưới biến đổi tổng hợp của test (run 25); OOD (run 27, có điều kiện) | Run 25: 10 biến đổi + `clean` (`clean` khớp run 24). So sánh ghép cặp bootstrap: **cả 10 biến đổi làm AP@0,5 Drone giảm có ý nghĩa**. OOD: UAVDB (run 27d) và Anti-UAV300 RGB (run 27c) đều có AP@0,5 Drone gần 0. Run 27/27b FAILED vì Google Drive chặn gdown và zip UAVDB xếp khác dự kiến; không số nào từ hai run này được dùng | `results/W11/kaggle_run_25/`, `results/W11/robustness/`, `results/W11/kaggle_run_27*/`, `results/W11/ood/` | DONE |
| #188 W11-04 (An) | Duyệt luật W11 trước khi chạy; kiểm license Anti-UAV300, UAVDB | An approve #191 trước job. License: UAVDB CC BY-NC-SA 4.0 (theo dữ liệu nguồn), Anti-UAV300 dữ liệu không ghi license; cả hai `needs_review`, hai người ghi nhận đủ cho đánh giá nội bộ (G1). An đồng ý G6 khi review sau merge | `data/manifests/license_matrix.csv`, `docs/w11/W11_PLAN.md` G1, G6 | DONE |
| #189 W11-05 (An) | Phân tích độ bền/OOD; nháp mục 5.4.11 | Bản nháp 5.4.11 (PR #202): tính lại số UAVDB và Anti-UAV300 ngoài Kaggle khớp; phân tích theo lớp, cỡ hộp, video; diễn giải thăm dò ghi là giả thuyết | `docs/w11/analysis_5.4.11_draft.md` | DONE |
| #190 W11-06 (Quang) | Báo cáo W11, v0.11, Evidence/W11, README, tag `w11` | Báo cáo công việc, v0.11 (thêm 5.3.12, 5.4.11), Evidence/W11, README | `reports/w11/`, `Evidence/W11/` | Bản nộp |

## Kết quả chính

### Benchmark cố định trên test (run 26, C0, Tesla T4, batch 1, 32 video)
Nguồn: `results/W11/benchmark/benchmark_summary.json`.

| Chỉ số | Giá trị | Luật (W11_PLAN mục B) |
|---|---|---|
| Cổng tái tạo so với run 24 | 10.469/10.469 dòng track; 14/14 sự kiện R1 | ≥ 99% dòng, sự kiện trùng: **đạt** |
| FPS (trung vị 3 lần; min–max) | 90,76 (89,29–91,69) | ≥ 15: **đạt** |
| p95 độ trễ total (trung vị; min–max) | 12,02 ms (11,81–12,17) | ≤ 500 ms: **đạt** |
| p50 từng bước (ms) | decode 0,39 · detect 9,74 · track 0,55 · alert 0,03 · persist 0,06 | báo cáo |
| Chạy ổn định 60 phút | 60,04 phút, RSS 1.457,5 → 1.461,4 MB (tỷ số 1,0027), không lỗi | ≤ 1,10: **đạt** |

### Độ bền (run 25, so sánh ghép cặp với `clean`, bootstrap 10.000 lần theo video, seed 20261129)
Nguồn: `results/W11/robustness/robustness_summary.json`. "Có ý nghĩa" là cả CI 95% của Δ nằm về phía xấu (luật đặt trước).

| Biến đổi | AP@0,5 Drone | Δ [CI 95%] | Recall Drone @0,25 | Track recall | Event recall R1 |
|---|---|---|---|---|---|
| clean | 0,867 | — | 0,923 | 0,908 | 11/11 |
| Độ phân giải ×0,5 / ×0,25 | 0,699 / 0,214 | −0,168 [−0,266; −0,061] / −0,652 [−0,787; −0,442] | 0,796 / 0,284 | 0,886 / 0,690 | 10/11 / 5/11 |
| Làm tối ×0,5 / ×0,25 | 0,472 / 0,121 | −0,394 [−0,601; −0,172] / −0,746 [−0,854; −0,618] | 0,453 / 0,027 | 0,903 / 0,772 | 8/11 / 1/11 |
| Blur σ=1 / σ=2 | 0,686 / 0,276 | −0,181 [−0,292; −0,069] / −0,591 [−0,718; −0,390] | 0,769 / 0,376 | 0,883 / 0,702 | 10/11 / 8/11 |
| Nhiễu σ=5 / σ=15 | 0,681 / 0,212 | −0,185 [−0,291; −0,082] / −0,655 [−0,775; −0,516] | 0,642 / 0,234 | 0,848 / 0,236 | 9/11 / 7/11 |
| JPEG q50 / q20 | 0,809 / 0,576 | −0,058 [−0,110; −0,004] / −0,291 [−0,416; −0,141] | 0,885 / 0,574 | 0,896 / 0,831 | 11/11 / 9/11 |

### Ngoài phân phối (W11_PLAN mục D; báo riêng, không gộp với test Svanström)
Nguồn: `results/W11/kaggle_run_27d/w11_ood/uavdb/ood_metrics.json`, `results/W11/kaggle_run_27c/w11_ood/antiuav300/ood_metrics.json`; thăm dò: `results/W11/ood/ood_explore_*.json`.

| Nguồn | Ảnh / GT | AP@0,5 Drone | Recall Drone @0,25 | Recall không xét lớp @0,25 | Thăm dò (sau khi xem chỉ số) |
|---|---|---|---|---|---|
| UAVDB test (run 27d) | 4.578 / 4.578 | 0,0003 | 0,0035 | 0,0118 | Cạnh GT trung vị 22 px (≈7 px sau khi về 640); IoU tốt nhất trung vị 0,14 |
| Anti-UAV300 RGB test (run 27c, G6 loại 2 frame) | 8.545 / 7.986 | 0,0052 | 0,0061 | 0,2179 | Cạnh GT trung vị 122 px; trong GT được khớp khi bỏ qua lớp: 1.303 Airplane, 389 Helicopter, 48 Drone; 79,6% frame `exist = 0` có Drone ≥ 0,25 |

## Problems
1. **Không bền với ảnh xấu.** Cả 10 biến đổi đều làm AP@0,5 Drone giảm có ý nghĩa. Nặng nhất là làm tối ×0,25 (recall Drone 0,027, event recall R1 1/11), nhiễu σ=15 và độ phân giải ×0,25. Theo luật W11 không huấn luyện hay đổi ngưỡng, nên đây là hạn chế được báo, chưa phải việc sửa trong tuần.
2. **Tổng quát hóa ra ngoài Svanström rất kém.** AP@0,5 Drone ≤ 0,005 trên cả hai nguồn OOD. Thăm dò cho hai cơ chế khác nhau (giả thuyết, chưa phân rã nhân quả):
   - UAVDB: vật thể rất nhỏ và quy ước hộp khác;
   - Anti-UAV300: định vị được một phần nhưng gọi Drone thành Airplane/Helicopter, và nhiều Drone sai trên nền.
3. **OOD phải chạy lại nhiều lần.** Run 27 và 27b FAILED (Google Drive chặn gdown; zip UAVDB xếp ảnh và nhãn cùng thư mục). Sửa theo G4, G5; G6 loại 25 frame nhãn hỏng của Anti-UAV300. PR #199 (G6) merge trước khi An review (ADR-0017 mục 5); An đồng ý khi review sau merge, nên G6 là duyệt hậu kiểm.
4. **License OOD vẫn `needs_review`.** UAVDB CC BY-NC-SA 4.0 theo dữ liệu nguồn; Anti-UAV300 không ghi license dữ liệu. Chỉ dùng đánh giá nội bộ, không huấn luyện. Repo, Drive và Kaggle Output không có ảnh hay video; dataset Kaggle `e1-antiuav300-test` để Private.
5. **Cảnh báo sai trên phần test không Drone** (3,66 phút) chỉ báo số đếm, không kết luận.
6. **Quy trình:** `check_structure.py` có 0 FAIL và 11 WARN. An nhận xét bằng comment, không bằng review chính thức, trên #192–#196, #199–#201 và #203; #197, #198 chưa có nhận xét. PR #202 của An dùng nhánh `ngocanmaster-w11-review`, không theo mẫu `issue-<n>-…`.

## Next (W12, 06–07/12: ablation, thống kê)
- Luật viết trước, **chỉ chọn trên val**; test vẫn khóa cho câu hỏi chọn mô hình:
  - NMS không xét lớp cho cặp Drone–Airplane;
  - ngưỡng Drone riêng cho `-hn`;
  - C0/C1/C2;
  - ByteTrack và BoT-SORT;
  - R0/R1.
- OOD (đăng ký trước, không huấn luyện trên UAVDB/Anti-UAV300):
  - chỉ số phụ không xét lớp cho cả hai nguồn;
  - thử suy luận theo ô hoặc tăng `imgsz` chỉ cho UAVDB, chọn cấu hình trên split val của UAVDB.
- Mô hình cuối ≥ 3 seed; kiểm định ghép cặp bootstrap theo video.
- Thay đổi chạm phần đã khóa phải có ADR và cập nhật `freeze_w11.json` trong cùng PR, đường mặc định cho kết quả giống hệt.
