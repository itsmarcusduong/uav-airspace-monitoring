# W11 (đợt 03/12–05/12/2026, ADR-0017): độ bền, feature freeze, benchmark cố định, tag `w11`

Mốc:
- Thang chấm cột E1, W11: "robustness + feature freeze + benchmark cố định".
- Đề cương mục 10: tag bắt buộc ở W11.
- Thuyết minh mục 6.2, câu hỏi 3: "mô hình suy giảm ra sao khi thay đổi nguồn camera, nền cảnh và mức nén video?".
- ADR-0011 mục 5: OOD và biến đổi tổng hợp của test chỉ để đánh giá, báo trong bảng riêng, không dùng để chọn mô hình hay ngưỡng.
- `docs/w10/W10_W14_PLAN.md` mục Tuan11.

Viết 02/12/2026, sau khi chốt W10 (PR #184) và trước mọi job W11. **Luật ở mục A–D được merge trước khi chạy job tương ứng; không sửa luật sau khi có kết quả.** Sai lệch (nếu có) ghi ở mục G, không đổi số đã đo.

Test đã mở một lần ở W10 (run 24). W11 dùng lại test cho hai việc đã có trong kế hoạch, cả hai **chỉ để báo cáo**:
- đo tốc độ;
- đo độ bền dưới biến đổi tổng hợp.

Không chọn lại mô hình, ngưỡng, ROI hay tracker. Số độ chính xác của bản test gốc vẫn là số của run 24.

## Issue và phân công (milestone Tuan11)
| Issue | Việc | Phụ trách | Review |
|---|---|---|---|
| #185 W11-01 | Feature freeze (mục A) | Quang | An |
| #186 W11-02 | Benchmark cố định trên test, chạy ổn định 60 phút (mục B, Kaggle run 26) | Quang | An |
| #187 W11-03 | Độ bền: biến đổi tổng hợp trên test (mục C, run 25); OOD (mục D, run 27, có điều kiện) | Quang | An |
| #188 W11-04 | Duyệt luật W11 trước khi chạy; kiểm license Anti-UAV300 (RGB), UAVDB và nguồn gốc của UAVDB | An | Quang |
| #189 W11-05 | Phân tích kết quả độ bền/OOD; nháp mục 5.4.11 | An | Quang |
| #190 W11-06 | Báo cáo W11, v0.11, Evidence/W11, README, tag `w11` | Quang | An |

## A. Feature freeze
Hệ thống được khóa ở trạng thái đã đánh giá trên test (run 24).

- **Tệp khóa:** `data/manifests/freeze_w11.json`, sinh bằng `python scripts/experiments/w11_freeze.py --write`. Nội dung:
  - weights `yolo11n_640_s20261030`, SHA-256 `a3de1e01…`;
  - tham số detector C0: conf 0,1, NMS cùng lớp IoU 0,5, imgsz 640, batch 1, PyTorch fp32;
  - phiên bản Ultralytics 8.4.183;
  - SHA-256 của các cấu hình `configs/tracker_bytetrack_e1.yaml`, `configs/roi_w6.yaml`, `configs/alert_e1.yaml`, `configs/yolo11n_640.yaml`;
  - SHA-256 của mã chạy lúc vận hành: `scripts/pipeline/*.py`, `scripts/pipeline/static/*`, `scripts/alert/*.py`;
  - SHA-256 của danh sách dữ liệu: `data/splits/video_split_v1.csv`, `data/manifests/test_manifest_v1.csv`, `data/manifests/test_model_choice.json`.
- **Bộ kiểm:**
  - `python scripts/experiments/w11_freeze.py --check` báo FAIL nếu một tệp trong danh sách đổi so với tệp khóa;
  - pytest gọi cùng hàm, nên mọi PR sau W11 tự lộ ra nếu chạm vào phần đã khóa;
  - job Kaggle W11 (run 25, 26, 27) kiểm tệp khóa trong dataset tools trước khi chạy và dừng nếu lệch.
- **Sau freeze:**
  - không thêm tính năng vào phần đã khóa;
  - sửa lỗi hoặc thêm tùy chọn mặc định tắt cho ablation W12 phải có ADR, cập nhật tệp khóa trong cùng PR, và cho kết quả giống hệt trên đường mặc định.
  - Thí nghiệm W12 ưu tiên chạy offline trên detection đã lưu, như W7.

## B. Benchmark cố định trên test (Kaggle run 26)
Cấu hình: C0, cùng weights và tham số của tệp khóa, Tesla T4 của Kaggle, batch 1, 32 video test trong `test_manifest_v1.csv`. Mã đo là `scripts/kaggle/w9_e1pipe_bench.py`, cùng mã của W9, thêm hai tùy chọn mặc định tắt: `--split test` và `--latency-to-disk`.

1. **Ba lần đo** (rep 1–3). Lần 1 lưu đầu ra (`--save-outputs`).
2. **Cổng tái tạo**, chỉ để chứng minh hệ thống được đo tốc độ chính là hệ thống đã đánh giá ở run 24, không tính lại độ chính xác:
   - track log của rep 1 khớp `results/W10/kaggle_run_24/w10_test/tracks/` ở ≥ 99% dòng (cùng frame, ID, lớp; tọa độ lệch ≤ 0,05 px);
   - sự kiện R1 trùng sự kiện của run 24.
3. **NFR1 đạt** khi trung vị ba lần có FPS ≥ 15 và p95 độ trễ `total` ≤ 500 ms. Báo thêm min–max và p50 từng bước.
4. **Chạy ổn định 60 phút**: phát lặp 32 video test, `--latency-to-disk` ghi độ trễ xuống đĩa sau mỗi video thay vì giữ trong RAM (nguồn tăng RSS đã thấy ở W9).
   - Đạt khi RSS phút 60 ≤ 1,10 × RSS phút 10 và không có lỗi.
   - Báo thêm (thăm dò, không phải luật): độ dốc RSS MB/phút, so với 1,76 MB/phút của W9.
5. Áp luật bằng `scripts/experiments/w11_bench_select.py` ngoài Kaggle, ra `results/W11/benchmark/benchmark_summary.json`.

## C. Độ bền dưới biến đổi tổng hợp của test (Kaggle run 25)
Câu hỏi 3 của Thuyết minh, phần "mức nén video" và chất lượng ảnh.

**Cách chạy:**
- Mỗi biến đổi áp lên từng frame BGR 640×512 sau khi giải mã, trước detector, ở cả hai lượt của giao thức test:
  - (a) e1pipe C0 → P/R/F1, tracking, cảnh báo;
  - (b) predict conf 0,001 trên frame stride 10 → AP.
- Hộp GT không đổi vì kích thước ảnh không đổi.
- Mức biến đổi chọn trước, hai mức mỗi loại ("nhẹ", "mạnh"). Không thêm hay bớt mức sau khi xem kết quả.

| Mã | Biến đổi | Nhẹ | Mạnh |
|---|---|---|---|
| `res` | Giảm độ phân giải: thu nhỏ (INTER_AREA) rồi phóng lại 640×512 (INTER_LINEAR) | tỷ lệ 0,5 | tỷ lệ 0,25 |
| `dark` | Làm tối: nhân giá trị điểm ảnh, làm tròn, cắt 0–255 | × 0,5 | × 0,25 |
| `blur` | Làm mờ Gauss (`cv2.GaussianBlur`, kernel tự tính) | σ = 1 | σ = 2 |
| `noise` | Nhiễu Gauss cộng, cắt 0–255; seed tất định theo (video, frame) | σ = 5 | σ = 15 |
| `jpeg` | Nén JPEG (`cv2.imencode`) rồi giải nén | chất lượng 50 | chất lượng 20 |

- **Cổng:** biến đổi `clean` (không đổi ảnh) chạy trong cùng job phải cho `point` của `test_metrics.json` khớp run 24 (sai khác ≤ 10⁻⁶). Không đạt thì dừng và tìm nguyên nhân trước khi đọc số của các biến đổi.
- **Chỉ số:** đúng bộ chỉ số `point` của giao thức test (`scripts/experiments/w10_test_metrics.py`):
  - mAP@0.5, mAP@0.5:0.95, AP@0.5 từng lớp;
  - P/R/F1 lớp Drone tại conf 0,25;
  - track recall gộp, ID switch / 1.000 frame GT;
  - event recall R0/R1, cảnh báo sai trên video không Drone.
- **So sánh ghép cặp** với `clean`:
  - Δ = biến đổi − clean;
  - CI 95% bằng bootstrap theo video, cùng trọng số cho hai bên, 10.000 lần, phân tầng theo lớp video, seed 20261129;
  - script `scripts/experiments/w11_robust_metrics.py`.
- **Cách đọc (đặt trước):**
  - "suy giảm có ý nghĩa" khi cả CI 95% của Δ nằm về phía xấu (cận trên < 0 với chỉ số càng cao càng tốt, cận dưới > 0 với ID switch và cảnh báo sai);
  - chỉ số chính để xếp mức độ là AP@0.5 lớp Drone và recall Drone tại 0,25;
  - không có ngưỡng đạt/không đạt vì đề cương và ADR-0005 không đặt ngưỡng cho độ bền.
- Cảnh báo sai trên phần test không Drone chỉ có 3,66 phút, nên chỉ báo số đếm, không kết luận.

## D. Đánh giá ngoài phân phối (OOD, Kaggle run 27, có điều kiện)
- **Điều kiện chạy (ADR-0011 mục 6):** nguồn có trạng thái `usable`, hoặc `needs_review` đã được **cả hai** người ghi nhận là đủ cho đánh giá nghiên cứu nội bộ trong `license_matrix.csv` (#188).
  - **Hạn chót 04/12 12:00.** Quá hạn mà license chưa xong, hoặc tải dữ liệu từ Kaggle không được, thì OOD ghi là chưa làm ở W11, kèm lý do; không thay bằng nguồn khác chưa kiểm.
- **Nguồn dự kiến:**
  - Anti-UAV300, phần RGB của split test (theo README của repo gốc, link Google Drive chính thức);
  - UAVDB (Zenodo 10.5281/zenodo.14534940, CC BY 4.0; split test). Hộp của UAVDB sinh tự động từ quỹ đạo, nên chỉ báo AP@0.5, không báo AP@0.5:0.95.
- **Cách chạy:**
  - ảnh gốc đưa thẳng vào `predict` (imgsz 640, letterbox), cùng weights và conf như tệp khóa, không cắt;
  - Anti-UAV300 lấy frame stride 10 của mỗi video test.
  - Không lưu ảnh vào repo; repo chỉ giữ số tổng hợp, ID tệp và tọa độ hộp.
- **Chỉ số (một lớp mục tiêu UAV = Drone):**
  - AP@0.5 của dự đoán lớp Drone;
  - recall Drone tại conf 0,25 (IoU ≥ 0,5);
  - recall không xét lớp tại 0,25 (hộp bất kỳ lớp, IoU ≥ 0,5), để tách "không thấy" khỏi "thấy nhưng gọi sai lớp";
  - với Anti-UAV300: tỷ lệ frame không có mục tiêu (cờ `exist = 0`) có detection Drone ≥ 0,25.
- Báo trong bảng riêng, không gộp với test Svanström, không dùng để chọn gì.

## E. Không làm trong W11
- Không huấn luyện mô hình mới, không đổi ngưỡng, ROI, tracker hay luật cảnh báo.
- Không mở lại test cho câu hỏi chọn mô hình.
- Ablation (NMS không xét lớp, ngưỡng Drone riêng cho `-hn`, TensorRT 640×512, tracker) để W12, luật viết trước và chỉ chọn trên val.

## F. Sản phẩm và lịch
| Ngày | Việc |
|---|---|
| 02–03/12 | PR kế hoạch này (An duyệt ≤ 6 giờ); freeze; job run 25, 26; An kiểm license OOD |
| 03/12 | Quang chạy run 25 và run 26 song song trên Kaggle (hai notebook độc lập) |
| 04/12 | Áp luật B, so sánh ghép cặp C; run 27 nếu license đạt trước 12:00; An phân tích (#189) |
| 05/12 | Báo cáo W11, v0.11, Evidence/W11, README, tag `w11` |

## G. Sai lệch so với kế hoạch
- **G1 (03/12, trước run 27, chỉ là đính chính nguồn, không đổi luật):** mục D ghi UAVDB "CC BY 4.0" theo bản ghi Zenodo. An kiểm ở #188: dữ liệu nguồn của UAVDB (drone-tracking-datasets) là CC BY-NC-SA 4.0, nên điều kiện áp dụng là CC BY-NC-SA 4.0. Anti-UAV300: MIT chỉ cho mã, dữ liệu không ghi license. Cả hai giữ `needs_review`, An (02/12) và Quang (03/12) cùng ghi nhận đủ cho đánh giá nghiên cứu nội bộ không thương mại (ADR-0011 mục 6) → điều kiện chạy mục D đạt trước hạn 04/12 12:00. Ghi ở `license_matrix.csv`.
- **G2 (03/12, trước run 27):** cách tìm dữ liệu trong zip viết trước khi thấy cấu trúc thật (không tải được từ máy Quang và container): UAVDB tìm cặp `images/test` ↔ `labels/test` nhãn YOLO; Anti-UAV300 tìm thư mục test có một video và một json tên chứa `visible`/`rgb` với khóa `exist`, `gt_rect`. Không khớp thì job ghi FAILED kèm `inventory.json`, không đoán; nếu phải sửa cách đọc thì ghi là G3, chỉ sửa phần đọc, không đổi chỉ số hay ngưỡng.
- **G3 (03/12 22:10, khi run 27 đang chạy, trước khi có kết quả OOD):** An review #193: `parse_antiuav` âm thầm coi frame `exist = 1` có `gt_rect` rỗng/không hợp lệ là frame không có mục tiêu, vừa bớt GT vừa thêm mẫu `exist = 0`. Sửa: trường hợp này là lỗi kèm chuỗi/frame, nguồn Anti-UAV300 ghi FAILED. Run 27 đang chạy bằng mã cũ (commit `11f1400`): phần UAVDB không bị ảnh hưởng (không dùng hàm này) nên vẫn lấy từ run 27; **số Anti-UAV300 lấy từ run 27b** (chỉ nguồn `antiuav300`, mã đã sửa). Nếu run 27b báo lỗi `exist = 1` thì Anti-UAV300 ghi là chưa đánh giá được, không tự sửa nhãn. Số Anti-UAV300 của run 27 (nếu có) chỉ để đối chiếu.
- **G4 (03/12 22:40, trước khi có số Anti-UAV300):** run 27b không tải được Anti-UAV300 từ Kaggle: Google Drive trả "Cannot retrieve the public link… have had many accesses" cho gdown. Cùng nguồn chính thức (link Google Drive trong README của repo, hoặc Baidu, mật khẩu `sagx`), Quang tải bằng trình duyệt; `scripts/dataset/antiuav_subset.py` tách bản con test RGB bằng **đúng** hàm tìm chuỗi và đọc nhãn của run 27, ghi `ANTIUAV300_SUBSET_MANIFEST.json` (SHA-256 zip gốc và từng tệp); Quang đưa bản con lên dataset Kaggle **Private** `e1-antiuav300-test`; job `run27_ood_local` (run 27c) kiểm manifest rồi chạy, chỉ nguồn `antiuav300`. Chỉ số, ngưỡng, mô hình không đổi. Nếu tới 05/12 12:00 chưa có số thì Anti-UAV300 ghi là chưa làm ở W11. Thư mục `resources/datasets/anti_uav` trên máy Quang chỉ là repo mã (video demo không nhãn), không phải Anti-UAV300, nên không dùng.
- **G5 (03/12 22:55, trước khi có số UAVDB):** run 27 tải UAVDB đúng md5 nhưng FAILED ở bước tìm dữ liệu: `inventory.json` cho thấy zip Zenodo v1.0.0 xếp ảnh và nhãn cùng thư mục (`datasets/{train,val,test}/<bộ>c<camera>_<frame>.{jpg,txt}`; test 4.578 ảnh + 4.578 nhãn, khớp số ảnh test của bản ghi Zenodo), không có cặp `images/` ↔ `labels/`. Sửa phần đọc: nhận thêm cách xếp cùng thư mục; nhóm = tiền tố trước dấu `_` cuối (vd. `d4c6`). Nhãn vẫn phải là YOLO chuẩn hóa (5 số, 0–1), sai thì FAILED. Chạy lại chỉ UAVDB (run 27d). Chỉ số, ngưỡng, mô hình không đổi.
- **G6 (04/12 01:40, trước khi có bất kỳ số Anti-UAV300 nào; Quang chọn. PR #199 được merge lúc 07:49 ngày 04/12 theo ADR-0017 mục 5, trước khi An review. An đồng ý trong lần review sau merge ngày 04/12, nên đây là duyệt hậu kiểm, không phải duyệt trước khi chạy):** khi tách bản con trên máy, kiểm nhãn của G3 dừng đúng như thiết kế: 91 chuỗi test, 85.374 frame có nhãn, **25 frame `exist = 1` nhưng `gt_rect = [0, 0, 0, 0]`** (9 chuỗi; 2 frame trong số này nằm ở frame được chấm, chia hết cho 10). Theo G3, Anti-UAV300 phải ghi là chưa đánh giá được. Đề xuất đổi (chưa có chỉ số nào): liệt kê đúng 25 frame này trong `ANTIUAV300_SUBSET_MANIFEST.json` (`excluded_invalid_frames`) và **loại** khỏi đánh giá (không là GT, không là mẫu `exist = 0`); frame hỏng không có trong danh sách, hoặc frame trong danh sách mà không hỏng → vẫn FAILED. Báo số frame bị loại trong kết quả. Không sửa nhãn. Thăm dò, không dùng để quyết: quanh frame 442 của `20190925_111757_1_9`, hộp nhảy tỉ lệ giữa các frame liền nhau (15×11 → 7×5 → 0 → 29×26 → 58×53), dấu hiệu nhãn nhiễu; ghi vào hạn chế.
