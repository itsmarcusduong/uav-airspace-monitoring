# Evidence W10 — Đánh giá detection + tracking trên test

Milestone **Tuan10** · Tạo bởi `scripts/reporting/build_evidence.py` tại commit `7c289d8` · 2026-12-01

**Phạm vi:** Đợt rút gọn 30/11–02/12 (ADR-0017). Tập âm tính v2: sàng lọc hai người Commons v1/v2 và AirBirds, đo cảnh báo sai theo nguồn (run 21, 23, 23c), tổng neg_eval 137,2 phút. Thí nghiệm hard negative e1-yolo-v1-hn 3 seed (run 22), áp luật ADR-0011 mục 4: giữ v1. Mở test một lần (run 24) với mô hình chọn trên val, giao thức viết trước (An), tái lập ngoài Kaggle; phân tích lỗi hậu nghiệm (An).

**Liên kết:** Issue #157–#162; PR #163–#183 và PR chốt đợt. Báo cáo: reports/w10/ (báo cáo công việc, v0.10). Trạng thái: docs/status/W10_planned_done_evidence.md. Kế hoạch: docs/w10/W10_W14_PLAN.md. ADR-0017, ADR-0018. Giao thức: docs/w10/test_eval_protocol.md, docs/w10/hn_experiment.md, docs/w10/neg_sources_v2_protocol.md. Kết quả: results/W10/ (kaggle_run_21–24, hn/, neg_eval/). Phân tích: docs/w10/test_error_analysis.md. Repo: https://github.com/itsmarcusduong/uav-airspace-monitoring

## Nội dung thư mục
| File | Mô tả |
|---|---|
| `metrics.csv` | 86 chỉ số; mỗi dòng có `source` (file gốc trong repo), `producer` (script), `run_commit` |
| `test-results.json` | 213 kiểm tra chạy lại lúc tạo Evidence: **213 PASS / 0 FAIL** |
| `figures/` | Hình dùng trong báo cáo tuần |
| `manifest.json` | SHA-256 của mọi tệp trong thư mục này và của tệp nguồn |

## Hình
| File | Nội dung |
|---|---|
| `figures/fig_w10_test.png` | AP@0.5 theo lớp và P/R/F1 Drone trên test, CI 95% bootstrap theo video (run 24) |
| `figures/fig_w10_neg.png` | Cảnh báo sai/giờ theo nguồn âm tính (neg_eval_summary.json) |
| `figures/fig_w10_hn.png` | Hard negative: recall Drone trên val và % frame Drone trên neg_eval, v1 so với 3 seed -hn |

## Artefact lớn (ngoài Git)
| Tên | Link | SHA-256 |
|---|---|---|
| — | — | — |

## Tái tạo
```
python scripts/reporting/build_evidence.py --weeks W10
```
Số liệu trên validation là lạc quan (val dùng để chọn checkpoint/ngưỡng); test chỉ mở một lần ở W10 (run 24) theo giao thức viết trước (ADR-0005, ADR-0017).
