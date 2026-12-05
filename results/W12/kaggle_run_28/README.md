# Kaggle run 28: ablation một yếu tố trên val Svanström (W12 mục A, #205)

Luật: `docs/w12/W12_PLAN.md` mục A (An approve PR #210). Run này chỉ báo cáo, không đổi hệ thống đã khóa và không dùng test.

| Mục | Giá trị |
|---|---|
| Commit | `4504ace` (merge PR #212) |
| Actions | run 47489915734, job `run28_ablation`; notebook `minhquangdng/e1-w9-run28-ablation` (Kaggle CLI 2.2.5, Tesla T4) |
| Trạng thái | `w12_ablation/stage_status.json`: freeze OK; inputs OK (38 video val, kiểm 76 SHA-256); B0, P0, P1, T1 OK. Log ghi `PASS w12 ablation: 4 ma, commit 4504acefe8f2` |
| Thử logic | `w12_ablation_smoke/`: 2 video val, chạy B0 và T1 |
| Đối chiếu tệp | 523/523 tệp khớp SHA-256 trong `ACTIONS_OUTPUT_MANIFEST.json`. Không chép hai tệp `*_evidence.zip`, vì nội dung trùng với các tệp đã giải nén |

Bốn mã đã chạy:
- **B0**: hệ thống cuối;
- **P0**: NMS cùng lớp với IoU 0,7;
- **P1**: NMS không xét lớp với IoU 0,5;
- **T1**: tracker BoT-SORT-e1. Track của T1 vẫn nằm trong `tracks/tracker_bytetrack_e1/`, vì Sink (đã khóa) đặt tên thư mục cố định; tracker thực dùng được ghi trong `inputs.json`.

**Tính lại ngoài Kaggle.** Lệnh sau áp cổng B0 so với run 17 và chạy bootstrap ghép cặp:

`python scripts/experiments/w12_ablation_metrics.py --run results/W12/kaggle_run_28/w12_ablation --out results/W12/ablation`

Kết quả ghi vào `results/W12/ablation/ablation_summary.json` và `ablation.csv`. README này không chép lại số.
