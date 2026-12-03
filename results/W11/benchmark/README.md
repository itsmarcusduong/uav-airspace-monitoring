# W11 — áp luật benchmark cố định trên test (mục B, #186)

`benchmark_summary.json` do `scripts/experiments/w11_bench_select.py --run results/W11/kaggle_run_26 --out results/W11/benchmark` sinh ra:
- `gate`: track log rep 1 so với `results/W10/kaggle_run_24/w10_test/tracks` (cùng frame, ID, lớp; lệch ≤ 0,05 px) và sự kiện R1 — chứng minh hệ thống đo tốc độ là hệ thống đã đánh giá ở run 24;
- `timing`, `nfr1`: trung vị 3 lần (FPS ≥ 15, p95 `total` ≤ 500 ms);
- `stability`: RSS phút 60 ≤ 1,10 × RSS phút 10, không lỗi; `rss_slope_mb_per_min` là thăm dò (W9 trên val: 1,76 MB/phút khi độ trễ giữ trong RAM).
