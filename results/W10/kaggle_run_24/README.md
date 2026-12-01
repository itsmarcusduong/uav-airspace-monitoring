# Kaggle run 24 — đánh giá test khả kiến, mở một lần (W10-03 #159)

- Giao thức: `docs/w10/test_eval_protocol.md` (mục 1–9). Mô hình: v1 `yolo11n_640_s20261030`, weights `a3de1e01…` (`data/manifests/test_model_choice.json`, ghi trước khi mở test, PR #175).
- Notebook `minhquangdng/e1-w9-run24-test`, commit tools `ab87faa`. Bản Actions 46673560824 bị QUEUED; Quang hủy và chạy tay **một** bản trên Kaggle. Output tải bằng Actions `fetch` 46680434915. Artifact `kaggle-fetch-46680434915` SHA-256 `befd3019…`; hai tệp evidence khớp `ACTIONS_OUTPUT_MANIFEST.json`; 139/139 tệp khớp `w10_test/OUTPUT_SHA256.json`.
- `w10_test_smoke_val/`: thử logic trên 2 video val trước khi mở test (không phải kết quả).
- `w10_test/`: 32 video, 10.027 frame; dets/tracks (lượt a), `ap_preds.csv.gz` (lượt b), `metrics/test_metrics.json`, `test_per_video.csv`, `test_confusion.csv`.
- Kiểm tái lập ngoài Kaggle: `python scripts/experiments/w10_test_metrics.py --evidence results/W10/kaggle_run_24/w10_test --out <tmp> --check results/W10/kaggle_run_24/w10_test/metrics/test_metrics.json` → `reproduce_offline/reproduce_check.json`: **khớp từng giá trị** (dung sai 1e-6, gồm cả bootstrap 10.000 lần).

Số liệu: xem `w10_test/metrics/test_metrics.json` (không chép lại ở đây).
