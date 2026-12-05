# Evidence W14 — Release cuối

Milestone **Tuan14** · Tạo bởi `scripts/reporting/build_evidence.py` tại commit `393c0aa` · 2026-12-05

**Phạm vi:** 06/12 (ADR-0019). Release v1.0, tag w14; quyển v1.0 thêm Phụ lục A–E; README cuối. Không chạy Kaggle, hệ thống đã khóa không đổi. Evidence/W14 kiểm Evidence W01–W13 còn nguyên, đủ báo cáo các tuần, quyển v1.0 và README.

**Liên kết:** Issue #221–#222; PR chốt W14. Release v1.0, tag w14. Báo cáo: reports/w14/. Trạng thái: docs/status/W14_planned_done_evidence.md. Repo: https://github.com/itsmarcusduong/uav-airspace-monitoring

## Nội dung thư mục
| File | Mô tả |
|---|---|
| `metrics.csv` | 1 chỉ số; mỗi dòng có `source` (file gốc trong repo), `producer` (script), `run_commit` |
| `test-results.json` | 277 kiểm tra chạy lại lúc tạo Evidence: **277 PASS / 0 FAIL** |
| `figures/` | Hình dùng trong báo cáo tuần |
| `manifest.json` | SHA-256 của mọi tệp trong thư mục này và của tệp nguồn |

## Hình
| File | Nội dung |
|---|---|
| `figures/fig_w14_evidence_by_week.png` | Số kiểm tra PASS trong Evidence W01–W13 theo tuần |

## Artefact lớn (ngoài Git)
| Tên | Link | SHA-256 |
|---|---|---|
| — | — | — |

## Tái tạo
```
python scripts/reporting/build_evidence.py --weeks W14
```
Số liệu trên validation là lạc quan (val dùng để chọn checkpoint/ngưỡng); test chỉ mở một lần ở W10 (run 24) theo giao thức viết trước (ADR-0005, ADR-0017).
