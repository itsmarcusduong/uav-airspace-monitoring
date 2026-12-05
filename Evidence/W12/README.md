# Evidence W12 — Hoàn thiện thực nghiệm/ablation

Milestone **Tuan12** · Tạo bởi `scripts/reporting/build_evidence.py` tại commit `df0fddb` · 2026-12-05

**Phạm vi:** Đợt 06–07/12 (ADR-0017), luật docs/w12/W12_PLAN.md (An approve PR #210). Ablation một yếu tố so với hệ thống cuối B0 trên 38 video val (run 28): NMS cùng lớp 0,7, NMS không xét lớp, BoT-SORT-e1, luật R0; bootstrap ghép cặp theo video. Ablation suy luận trên UAVDB val (run 29a): imgsz 640/1280, chia ô 640; luật B.4 chọn U0 nên không chạy test UAVDB. Hệ thống đã khóa không đổi; không dùng test Svanström.

**Liên kết:** Issue #205–#209; PR #210–#214, PR nháp 5.4.12 của An và PR chốt tuần. Báo cáo: reports/w12/. Trạng thái: docs/status/W12_planned_done_evidence.md. Luật: docs/w12/W12_PLAN.md. Kết quả: results/W12/ (ablation/, uavdb/, kaggle_run_28, kaggle_run_29a). Repo: https://github.com/itsmarcusduong/uav-airspace-monitoring

## Nội dung thư mục
| File | Mô tả |
|---|---|
| `metrics.csv` | 57 chỉ số; mỗi dòng có `source` (file gốc trong repo), `producer` (script), `run_commit` |
| `test-results.json` | 266 kiểm tra chạy lại lúc tạo Evidence: **266 PASS / 0 FAIL** |
| `figures/` | Hình dùng trong báo cáo tuần |
| `manifest.json` | SHA-256 của mọi tệp trong thư mục này và của tệp nguồn |

## Hình
| File | Nội dung |
|---|---|
| `figures/fig_w12_ablation.png` | Δ so với B0 kèm CI 95% ghép cặp theo video trên val (run 28) |
| `figures/fig_w12_uavdb.png` | UAVDB val theo cấu hình U0/U1/U2 và thông lượng so với NFR1 (run 29a) |

## Artefact lớn (ngoài Git)
| Tên | Link | SHA-256 |
|---|---|---|
| — | — | — |

## Tái tạo
```
python scripts/reporting/build_evidence.py --weeks W12
```
Số liệu trên validation là lạc quan (val dùng để chọn checkpoint/ngưỡng); test chỉ mở một lần ở W10 (run 24) theo giao thức viết trước (ADR-0005, ADR-0017).
