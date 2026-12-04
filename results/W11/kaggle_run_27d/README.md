# Kaggle run 27 / 27b / 27d — OOD (W11 mục D, #187)

Luật: `docs/w11/W11_PLAN.md` mục D và sai lệch G1–G5 (mọi sai lệch ghi trước khi có số). License: #188 (UAVDB CC BY-NC-SA 4.0 theo dữ liệu nguồn, Anti-UAV300 dữ liệu không ghi license; cả hai `needs_review`, hai người ghi nhận đủ cho đánh giá nội bộ không thương mại). Không có ảnh/video trong repo.

| Lần chạy | Commit | Nguồn | Trạng thái | Ghi chú |
|---|---|---|---|---|
| run 27 (`results/W11/kaggle_run_27/`) | `11f1400` | UAVDB, Anti-UAV300 | cả hai FAILED | UAVDB: tải đúng md5 nhưng zip xếp ảnh + nhãn cùng thư mục, khác cách tìm viết trước → `inventory.json` → G5. Anti-UAV300: Google Drive chặn gdown. |
| run 27b (`results/W11/kaggle_run_27b/`) | `396e30d` | Anti-UAV300 | FAILED | Google Drive chặn gdown ("Cannot retrieve the public link… many accesses"). **Không có số Anti-UAV300 nào từ run 27/27b**; không lỗi nhãn. → G4 (tải tay, run 27c). |
| run 27d (`results/W11/kaggle_run_27d/`) | `656c22b` | UAVDB | OK | Kết quả chính UAVDB. Actions 47143368653; notebook `minhquangdng/e1-w9-run27-ood-d`. 8/8 tệp khớp `ACTIONS_OUTPUT_MANIFEST.json` (không chép `w11_ood_evidence.zip` trùng nội dung). |
| run 27c (`results/W11/kaggle_run_27c/`) | `616c2ca` | Anti-UAV300 (bản con tải tay, G4 + G6) | OK | Kết quả chính Anti-UAV300. Actions 47238898542; notebook `minhquangdng/e1-w9-run27-ood-local-c`. Xem README riêng trong thư mục đó. |

Run 27d: zip `datasets.zip` Zenodo 10.5281/zenodo.14534940, md5 `bfffc3a8…`, SHA-256 `b6b5f52c…`; split test 4.578 ảnh (4.193 ảnh 1920×1080, 385 ảnh 1440×1080), mỗi ảnh một hộp UAV vuông (cạnh trung vị 22 px). Tính lại ngoài Kaggle: `python scripts/experiments/w11_ood_metrics.py --dir results/W11/kaggle_run_27d/w11_ood/uavdb --out <tmp>` → trùng `ood_metrics.json`.

Thăm dò (sau khi xem chỉ số, không đổi luật): `python scripts/experiments/w11_ood_explore.py --dir results/W11/kaggle_run_27d/w11_ood/uavdb --out results/W11/ood` → `results/W11/ood/ood_explore_uavdb.json`.

Số liệu: đọc trong `w11_ood/uavdb/ood_metrics.json` và `results/W11/ood/ood_explore_uavdb.json` (không chép lại ở đây).
