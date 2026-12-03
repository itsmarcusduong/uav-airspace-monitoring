# Kaggle run 25 — độ bền dưới biến đổi tổng hợp của test (W11-03 #187)

- Luật: `docs/w11/W11_PLAN.md` mục C (PR #191, An duyệt trước khi chạy). Chỉ báo cáo, không chọn gì. Mô hình v1 `s20261030` (weights `a3de1e01…`), cấu hình C0, 32 video test, 10.027 frame, 11 mức (`clean` + 5 loại × 2 mức, `scripts/kaggle/w11_perturb.py`).
- Notebook `minhquangdng/e1-w9-run25-robust`, commit tools `0dab677`. Bản Actions 47111535116 bị QUEUED rồi bị hủy; notebook (đã điền COMMIT, `RUNNER = github-actions`) được chạy lại trên Kaggle. Output tải bằng Actions `fetch` 47125179214; artifact `kaggle-fetch-47125179214` SHA-256 `cce56a7a…`; 1181/1182 tệp khớp `ACTIONS_OUTPUT_MANIFEST.json` (thiếu `.virtual_documents/__notebook_source__.ipynb`, thư mục ẩn không được giải nén trên Windows; không ảnh hưởng kết quả); 1135/1135 tệp khớp `w11_robust/OUTPUT_SHA256.json`.
- `w11_robust_smoke_val/`: thử logic trên 2 video val (không phải kết quả). `w11_robust/<mã>/`: cùng cấu trúc evidence với run 24 (gt, dets, tracks, `ap_preds.csv.gz`, `events.sqlite`, `metrics/test_metrics.json` không bootstrap). Không có ảnh/video.
- Cổng và so sánh ghép cặp ngoài Kaggle: `python scripts/experiments/w11_robust_metrics.py --run results/W11/kaggle_run_25/w11_robust --out results/W11/robustness` → `clean` khớp run 24 (0 khác biệt, dung sai 1e-6); kết quả ở `results/W11/robustness/`.

Số liệu: xem `results/W11/robustness/robustness_summary.json` và `robustness.csv` (không chép lại ở đây).
