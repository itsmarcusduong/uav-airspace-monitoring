# Evidence W13 — Demo rehearsal + báo cáo

Milestone **Tuan13** · Tạo bởi `scripts/reporting/build_evidence.py` tại commit `2534a72` · 2026-12-05

**Phạm vi:** Đợt 05–06/12 (ADR-0019), luật docs/w13/W13_W14_PLAN.md (An approve PR #223). Video demo hệ thống cuối dựng từ bằng chứng test run 24 (run 30): không suy luận lại, R1 tính lại trùng run 24, 4 video chọn theo luật đặt trước, H.264, video ở Drive demo/W13. Bundle dashboard phát lại; tập dượt E2E: fixture tự động và An chạy tay (#218). Chương VI (An, #219). Hệ thống đã khóa không đổi.

**Liên kết:** Issue #217–#220; PR #223, #224, #226, PR Chương VI của An và PR chốt tuần. Báo cáo: reports/w13/. Trạng thái: docs/status/W13_planned_done_evidence.md. Luật: docs/w13/W13_W14_PLAN.md, ADR-0019. Kết quả: results/W13/ (kaggle_run_30, e2e). Video: Google Drive demo/W13. Repo: https://github.com/itsmarcusduong/uav-airspace-monitoring

## Nội dung thư mục
| File | Mô tả |
|---|---|
| `metrics.csv` | 6 chỉ số; mỗi dòng có `source` (file gốc trong repo), `producer` (script), `run_commit` |
| `test-results.json` | 268 kiểm tra chạy lại lúc tạo Evidence: **268 PASS / 0 FAIL** |
| `figures/` | Hình dùng trong báo cáo tuần |
| `manifest.json` | SHA-256 của mọi tệp trong thư mục này và của tệp nguồn |

## Hình
| File | Nội dung |
|---|---|
| `figures/fig_w13_demo_frames.jpg` | Khung hình video demo: cảnh báo R1 đúng (V_DRONE_093) và ca lỗi nhầm lớp (V_AIRPLANE_035) |

## Artefact lớn (ngoài Git)
| Tên | Link | SHA-256 |
|---|---|---|
| — | — | — |

## Tái tạo
```
python scripts/reporting/build_evidence.py --weeks W13
```
Số liệu trên validation là lạc quan (val dùng để chọn checkpoint/ngưỡng); test chỉ mở một lần ở W10 (run 24) theo giao thức viết trước (ADR-0005, ADR-0017).
