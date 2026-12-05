# Kaggle run 30: video demo hệ thống cuối từ bằng chứng test run 24 (W13 mục A, #217)

Luật chọn video: `docs/w13/W13_W14_PLAN.md` mục A (An approve PR #223). Run này không suy luận lại, không mở test lần nữa và không đổi hệ thống đã khóa ở W11.

| Mục | Giá trị |
|---|---|
| Commit | `8fe7a31` (merge PR #223) |
| Actions | run 47510432876, job `run30_demo`; notebook `minhquangdng/e1-w9-run30-demo` (Kaggle CLI 2.2.5, CPU) |
| Trạng thái | `w13_demo/stage_status.json`: freeze, inputs (32 video), alerts (R1 tính lại trùng `events.sqlite` run 24), select, render (4 video) đều OK. Log ghi `PASS w13 demo: 4 video, commit 8fe7a311e24d` |
| Đối chiếu tệp | 5/15 tệp trong `ACTIONS_OUTPUT_MANIFEST.json` được chép vào repo và khớp SHA-256. 10 tệp còn lại cố ý không chép: 8 tệp mp4 và 2 tệp zip (nội dung trùng tệp đã giải nén) |

Danh sách video, luật, số frame (đếm bằng `ffprobe`) và SHA-256 nằm trong `w13_demo/demo_index.json`. README này không chép lại số.

**Video (không vào Git).** Video overlay H.264 ở Drive `demo/W13`: https://drive.google.com/drive/folders/171NhYkf0eJPcKczEuq2iaEfFq8Bi04z6
- `V_DRONE_093_alert.mp4` (luật 1): https://drive.google.com/file/d/1My9FwUG4oRpxOTOSmPwhJfnMvct3hmoh/view
- `V_AIRPLANE_020_alert.mp4` (luật 2): https://drive.google.com/file/d/1ocRD-wFPpZEMm-1GBZgq0mTpK0I8UvVG/view
- `V_DRONE_054_alert.mp4` (luật 3): https://drive.google.com/file/d/1BIkSNSAFETw4-y_RQ3Rs4Ecsy8kXPU7F/view
- `V_AIRPLANE_035_alert.mp4` (luật 4, ca lỗi): https://drive.google.com/file/d/1L0k44mdm_3HfzXgWvbdcn60MXN6OBxTo/view

Kích thước tệp trên Drive trùng `overlay.bytes` trong `demo_index.json`. Video gốc mã hoá lại (`media/`) chỉ dùng trong bundle dashboard, không đưa lên Drive.

**Bundle dashboard (W13 mục B).** Lệnh dựng:

`python scripts/demo/w13_replay_bundle.py --evidence results/W10/kaggle_run_24/w10_test --commit 8fe7a31 --out bundles/w13 --demo-index <run 30>/w13_demo/demo_index.json --media-dir <run 30>/w13_demo/media`

Kết quả: `4 nguon, 4 su kien R1, khop events.sqlite run 24`. Bundle không vào Git.
