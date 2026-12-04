# Evidence W11 — Robustness + feature freeze + benchmark cố định

Milestone **Tuan11** · Tạo bởi `scripts/reporting/build_evidence.py` tại commit `3016a7d` · 2026-12-04

**Phạm vi:** Đợt 03–05/12 (ADR-0017). Feature freeze bằng tệp khóa SHA-256 và bộ kiểm (mục A). Benchmark cố định C0 trên 32 video test ×3 lần và chạy ổn định 60 phút ghi độ trễ xuống đĩa (run 26, mục B). Độ bền dưới 10 biến đổi tổng hợp của test, so sánh ghép cặp bootstrap theo video (run 25, mục C). Đánh giá ngoài phân phối trên UAVDB (run 27d) và Anti-UAV300 RGB (run 27c) với sai lệch G1–G6 ghi trước khi có số (mục D). Chỉ báo cáo, không chọn lại mô hình hay ngưỡng.

**Liên kết:** Issue #185–#190; PR #191–#203 và PR chốt tuần. Báo cáo: reports/w11/ (báo cáo công việc, v0.11). Trạng thái: docs/status/W11_planned_done_evidence.md. Kế hoạch và luật: docs/w11/W11_PLAN.md (mục A–D, sai lệch G1–G6). Phân tích: docs/w11/analysis_5.4.11_draft.md (Lê Ngọc An). Kết quả: results/W11/ (benchmark/, robustness/, ood/, kaggle_run_25–27d). Tag: w11. Repo: https://github.com/itsmarcusduong/uav-airspace-monitoring

## Nội dung thư mục
| File | Mô tả |
|---|---|
| `metrics.csv` | 94 chỉ số; mỗi dòng có `source` (file gốc trong repo), `producer` (script), `run_commit` |
| `test-results.json` | 267 kiểm tra chạy lại lúc tạo Evidence: **267 PASS / 0 FAIL** |
| `figures/` | Hình dùng trong báo cáo tuần |
| `manifest.json` | SHA-256 của mọi tệp trong thư mục này và của tệp nguồn |

## Hình
| File | Nội dung |
|---|---|
| `figures/fig_w11_robust.png` | Δ AP@0,5 Drone (CI 95% ghép cặp theo video) và recall Drone tại conf 0,25 theo biến đổi (run 25) |
| `figures/fig_w11_bench.png` | Độ trễ p50 từng bước của C0 trên test và RSS trong 60 phút, so với W9 (run 26) |
| `figures/fig_w11_ood.png` | Chỉ số OOD đăng ký trước (UAVDB, Anti-UAV300) và lớp của dự đoán phủ tâm GT (thăm dò) |

## Artefact lớn (ngoài Git)
| Tên | Link | SHA-256 |
|---|---|---|
| — | — | — |

## Tái tạo
```
python scripts/reporting/build_evidence.py --weeks W11
```
Số liệu trên validation là lạc quan (val dùng để chọn checkpoint/ngưỡng); test chỉ mở một lần ở W10 (run 24) theo giao thức viết trước (ADR-0005, ADR-0017).
