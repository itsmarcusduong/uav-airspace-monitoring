# W11 — so sánh ghép cặp độ bền (mục C, #187)

Sinh bằng `python scripts/experiments/w11_robust_metrics.py --run results/W11/kaggle_run_25/w11_robust --out results/W11/robustness` (khoảng 9 phút CPU).
- `gate_clean_vs_run24`: `clean` của run 25 so với `results/W10/kaggle_run_24/w10_test/metrics/test_metrics.json` (`point`, dung sai 1e-6).
- Mỗi biến đổi: chỉ số `point` của giao thức test; Δ = biến đổi − clean; CI 95% bootstrap theo video **ghép cặp** (cùng trọng số cho hai bên), 10.000 lần, phân tầng theo lớp video, seed 20261129.
- `significant_degradation`: cả CI của Δ nằm về phía xấu (luật đặt trước, W11_PLAN mục C). Không có ngưỡng đạt/không đạt.
- Cảnh báo sai trên phần test không Drone chỉ 3,66 phút: chỉ báo số đếm, không kết luận.
