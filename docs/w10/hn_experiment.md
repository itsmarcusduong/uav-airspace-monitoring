# Thí nghiệm hard negative `e1-yolo-v1-hn` (W10-02 #158) — cách áp ADR-0011 mục 4, viết trước khi chạy

Viết 29/11/2026, trước khi có `neg_train` và trước khi train. Luật chọn **giữ nguyên** ADR-0011 mục 4 (Accepted 03/11, sửa theo An). Tài liệu này chỉ ghi các chi tiết cài đặt mà ADR để mở, để không phải quyết sau khi xem kết quả. Sai lệch (nếu có) ghi ở mục 6.

## 1. Dữ liệu
- `e1-yolo-v1-hn` = `e1-yolo-v1` (zip SHA-256 `34ddb212…`, output Kaggle `e1-w3-run03b`) **cộng** khung hình `neg_train` với **nhãn rỗng**, chỉ thêm vào split `train`. Val và test giữ nguyên.
- `neg_train` = các clip `split = neg_train` trong `neg_commons_v1.csv` (và `neg_commons_v2.csv` nếu đã gộp trước khi chạy run 22). FBD-SV không được dùng (ADR-0014, chỉ đánh giá); AirBirds không dùng (ADR-0018, chỉ `neg_eval`).
- Khung hình: video chuẩn hóa như `neg_eval` (cắt giữa 5:4, 640×512, 30 fps), lấy frame 0, 10, 20, … (stride 10, ADR-0011 mục 4), lưu JPEG chất lượng 95. Tên `neg_<khóa clip>_<frame>.jpg`.
- Ghi `dataset_card_hn.json`: số clip, số frame thêm, phút, SHA-256 từng clip nguồn, SHA-256 zip gốc.

## 2. Huấn luyện
- Cấu hình `configs/yolo11n_640.yaml` **không đổi** (50 epoch, patience 15, batch 32, imgsz 640, deterministic), cùng Ultralytics 8.4.183, cùng GPU T4.
- 3 seed như v1: 20261013, 20261029, 20261030. Tên: `yolo11n_640_hn_s<seed>`.
- Đánh giá val bằng `w3_analyze_baseline.py` như run 13 (mAP@0.5:0.95 trên val, conf 0,001).

## 3. Phép đo cho luật (mỗi seed `-hn`)
| Điều kiện ADR-0011 mục 4 | Cách đo | Mốc v1 |
|---|---|---|
| mAP@0.5:0.95 trung bình 3 seed không thấp hơn v1 quá 0,01 | `*_val_metrics.json` của 3 seed | trung bình 3 seed v1: 0,34403 (`results/W05/seed_comparison.csv`, yolo11n_640) |
| Recall Drone ở conf 0,25 không giảm quá 0,02 | mức ảnh, tính từ **đầu ra predict** của e1pipe trên 38 video val, bỏ 40 ảnh lỗi nhãn (luật C W8; `w9_bench_select.accuracy`) | v1 `s20261030`: 0,8718 (run 18 C0) |
| Event recall R1 không giảm (`center_hex`, điểm tâm) | cùng lần chạy e1pipe trên 38 video val | v1: 23/23 |
| Số frame có detection Drone (conf ≥ 0,25) trên `neg_eval` giảm ≥ 30% | e1pipe C0 trên `neg_eval` = FBD-SV-2024 (483 clip) + Commons `neg_eval` đã gộp tại thời điểm chạy; tổng frame có Drone / tổng frame | v1 `s20261030` trên **cùng** tập clip (run 19b3 cho FBD-SV, run 21 cho Commons) |

- **Seed đại diện** (ADR-0011 mục 4, "seed trung vị, chọn như ADR-0007"): seed `-hn` có mAP@0.5:0.95 val trung vị trong 3 seed. Ba điều kiện sau (recall, event recall, neg_eval) so seed đại diện `-hn` với v1 `s20261030` (seed trung vị của v1).
- Detector khi đo: conf 0,1, NMS cùng lớp IoU 0,5 (V2), imgsz 640, PyTorch fp32 (C0 theo luật C W9). ADR-0011 mục 4 ghi NMS 0,7 vì viết trước ADR-0012; từ W8 pipeline đã khóa NMS 0,5 nên đo cả v1 và `-hn` với 0,5 (cùng một pipeline cho hai bên, đúng ý "cùng pipeline đã khóa").
- AirBirds và test Svanström **không** tham gia luật (ADR-0011 mục 3; ADR-0018).

## 4. Quyết định
- Chọn `-hn` khi **đủ cả** bốn điều kiện; ngược lại giữ v1 và báo là kết quả âm (ADR-0011 mục 4).
- Nếu chọn `-hn`: mô hình vận hành từ W10 là seed đại diện `-hn`; chạy lại benchmark ổn định ở W11 với weights mới.
- Báo thêm, không phải điều kiện: AP lớp Bird trên val (rủi ro chim trong `neg_train` có nhãn rỗng, `neg_sources_v2_protocol.md` mục 5), cảnh báo sai R1/giờ theo nguồn, mAP từng lớp.

## 5. Kiểm tra trước khi tin
- Số ảnh train của `e1-yolo-v1-hn` = số ảnh train của v1 + số frame `neg_train` (job dừng nếu lệch).
- Val không đổi: danh sách ảnh val của hai bộ trùng nhau (so SHA-256 tệp danh sách).
- Không frame `neg_train` nào thuộc clip `neg_eval` (job kiểm theo tên tệp Commons, dừng nếu trùng).
- Đánh giá lại ngoài Kaggle bằng cùng script (`w9_bench_select.accuracy`) phải khớp số Kaggle in ra.

## 6. Sai lệch so với tài liệu này
(chưa có)
