# Kaggle run 29a: ablation suy luận trên UAVDB val (W12 mục B, #206)

Luật: `docs/w12/W12_PLAN.md` mục B (An approve PR #210). Giữ nguyên weights và ngưỡng, không huấn luyện. License #188: chỉ đánh giá nội bộ, repo không chứa ảnh, chỉ có CSV hộp và JSON.

| Mục | Giá trị |
|---|---|
| Commit | `4504ace` (merge PR #212) |
| Chạy | Actions 47490202501 đẩy notebook `minhquangdng/e1-w9-run29-uavdb-a`, nhưng notebook bị QUEUED khoảng 48 phút rồi bị huỷ. Quang chạy tay notebook đó (Save & Run All); Output lấy bằng job `fetch`, Actions 47504025038 |
| Trạng thái | `w12_uavdb_val/stage_status.json`: freeze OK; inputs OK (2.720 ảnh, 4 nhóm camera); U0, U1, U2 OK. Log ghi `PASS w12 uavdb val: U0 U1 U2, commit 4504acefe8f2` |
| Thử logic | `w12_uavdb_val_smoke/`: 20 ảnh |
| Đối chiếu tệp | 41/41 tệp khớp SHA-256; chỉ thiếu hai `*_evidence.zip` (trùng nội dung, được phép theo danh sách) |

**Áp luật chọn B.4 và kiểm B.5 ngoài Kaggle.** Script tính lại `ood_metrics.json` của từng cấu hình và kiểm khớp trước khi chọn:

`python scripts/experiments/w12_uavdb_select.py select --val results/W12/kaggle_run_29a/w12_uavdb_val --test-images results/W11/kaggle_run_27d/w11_ood/uavdb/images.csv --out results/W12/uavdb`

Kết quả nằm ở `results/W12/uavdb/uavdb_selection.json`: chọn **U0**, nên **không có run 29b**. README này không chép lại số.
