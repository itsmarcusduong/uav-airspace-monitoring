# Kaggle run 23 — AirBirds `neg_eval` (W10-01 #157)

- Giao thức `docs/w10/neg_sources_v2_protocol.md` mục 3, 3b, 3c, 3d. Phần 0–4, chuỗi đã hai người giữ (`airbirds_keep_v1.csv`, `airbirds_keep_v2.csv`), revision Hugging Face `7317638…`. Mô hình v1 `s20261030` (C0).
- Bản Actions 46683282469 bị QUEUED; Quang hủy, chạy tay. Output tải bằng Actions `fetch` 46696184168; artifact SHA-256 `ad0519f5…`; hai tệp evidence khớp `ACTIONS_OUTPUT_MANIFEST.json`. Không có ảnh trong Output (đã kiểm).
- `w10_neg_airbirds/neg_summary.json`: khối chính 1.037 chuỗi, 27.591 frame, 91,97 phút; khối độ nhạy phần 0. `per_chain.csv`: từng chuỗi.
- **Lưu ý khi đọc:** 97,7% frame có detection Drone conf ≥ 0,25, trong khi chỉ 1/134.006 hộp chim bị gọi là Drone → detection Drone gần như không nằm trên chim. Chẩn đoán vị trí hộp (thăm dò, không đổi số đo): run 23b (`scripts/kaggle/w10_airbirds_diag.py`).
