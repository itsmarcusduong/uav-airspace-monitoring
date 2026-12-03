# Kaggle run 26 — benchmark cố định trên test + chạy ổn định 60 phút (W11-02 #186)

- Luật: `docs/w11/W11_PLAN.md` mục B (PR #191, An duyệt trước khi chạy). Cấu hình C0, weights `a3de1e01…`, Tesla T4, batch 1, 32 video test (`test_manifest_v1.csv`).
- Notebook `minhquangdng/e1-w9-run26-bench`, commit tools `0dab677` (merge PR #191), Actions run 47112179343 (đẩy notebook, chạy trên Kaggle, tải Output). Artifact `kaggle-run26_bench-47112179343` SHA-256 `13af451a…`; 124/124 tệp khớp `ACTIONS_OUTPUT_MANIFEST.json`.
- `w11_C0_rep1` (lưu đầu ra cho cổng tái tạo), `w11_C0_rep2`, `w11_C0_rep3`; `w11_C0_rep1_stab` (60 phút, `--latency-to-disk`, độ trễ ghi xuống `latency.csv.gz` sau mỗi video).
- Áp luật ngoài Kaggle: `python scripts/experiments/w11_bench_select.py --run results/W11/kaggle_run_26 --out results/W11/benchmark` → `results/W11/benchmark/benchmark_summary.json` (cổng tái tạo so với run 24, NFR1, ổn định).

Số liệu: xem `results/W11/benchmark/benchmark_summary.json` (không chép lại ở đây).
