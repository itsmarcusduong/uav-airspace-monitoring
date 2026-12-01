# Kaggle run 23c — AirBirds `neg_eval`, xoá chữ OSD camera (sai lệch 6.3, #157)

- Notebook `minhquangdng/e1-w9-run23-airbirds-osd` (Actions 46713766641, commit `f1ec3ff`), cùng chuỗi/mô hình/luật như run 23; chỉ thêm `--mask-osd 0,0,620,80`. Artifact SHA-256 `39176798…`; hai tệp evidence khớp `ACTIONS_OUTPUT_MANIFEST.json`; không có ảnh.
- So với run 23 (`results/W10/kaggle_run_23`), khối chính 1.037 chuỗi, 91,97 phút:
  - tỷ lệ frame có Drone conf ≥ 0,25: 97,7% → 7,45% (trong ROI `center_hex`: 5,76%);
  - R1: 65 → 71 (+6, ở 5 chuỗi); R0: 360 → 353 (thay đổi ở 23 chuỗi, ròng −7).
- Hộp chữ OSD nằm ngoài ROI, nên thay đổi R0/R1 không do bản thân hộp OSD. Nguyên nhân là đầu ra detector ở vùng khác đổi nhẹ khi ảnh đổi (R0 đổi ở 23 chuỗi), kéo theo track/cảnh báo. Đây là độ nhạy cỡ ±10% của số cảnh báo AirBirds, không phải lỗi.
- Chỉ số thăm dò: 1.218/2.392 hộp Drone conf ≥ 0,25 (50,9%) chứa tâm một hộp chim có nhãn, nên chim là nguồn cảnh báo sai chính. Chỉ số IoU ≥ 0,3 đã đăng ký (0/134.006) không đo được điều này vì chim < 10 px.
- `w10_neg_airbirds/drone_dets.csv.gz`: toạ độ mọi hộp Drone (không ảnh), dùng để phân tích lại.
