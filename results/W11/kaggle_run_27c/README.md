# Kaggle run 27c — OOD Anti-UAV300 (W11 mục D, #187)

Luật: `docs/w11/W11_PLAN.md`, mục D và các sai lệch G1–G6. Mọi sai lệch được ghi trước khi có số Anti-UAV300. License: #188. Bản con chỉ dùng cho đánh giá nội bộ, không thương mại; dataset Kaggle `minhquangdng/e1-antiuav300-test` để Private. Repo không chứa ảnh hay video, chỉ có CSV hộp và JSON.

| Mục | Giá trị |
|---|---|
| Commit | `616c2ca` (merge #199, G6) |
| Actions | run 47238898542, job `run27_ood_local`, config `antiuav300`, tag `c` |
| Notebook | `minhquangdng/e1-w9-run27-ood-local-c` (Kaggle CLI 2.2.5, Tesla T4) |
| Trạng thái | `stage_status.json`: freeze OK, inputs OK, antiuav300 OK; log `PASS w11 ood: 1/1 nguon OK (antiuav300)` |
| Nguồn | `Anti-UAV-RGBT.zip`, 6.037.566.331 byte, SHA-256 `ed7d80bb…` (khớp bản Quang tải tay theo G4); manifest bản con SHA-256 `b1076e8c…` |
| Phạm vi | 91 chuỗi test RGB (`visible.mp4`), stride 10 → 8.545 frame được chấm, 7.986 hộp GT, 559 frame `exist = 0` |
| G6 | manifest liệt kê 25 frame `exist = 1` có hộp hỏng; 2 frame trong đó rơi vào frame được chấm và bị loại. Không sửa nhãn |
| Đối chiếu tệp | 8/8 tệp khớp SHA-256 trong `ACTIONS_OUTPUT_MANIFEST.json`. Không chép `w11_ood_evidence.zip` vì trùng nội dung |

Tính lại ngoài Kaggle: `python scripts/experiments/w11_ood_metrics.py --dir results/W11/kaggle_run_27c/w11_ood/antiuav300 --out <tmp>`. Kết quả trùng hoàn toàn `ood_metrics.json`, so bằng phép `==` trên toàn bộ JSON.

Thăm dò (làm sau khi đã xem chỉ số, không dùng để đổi luật): `python scripts/experiments/w11_ood_explore.py --dir results/W11/kaggle_run_27c/w11_ood/antiuav300 --out results/W11/ood` → `results/W11/ood/ood_explore_antiuav300.json`.

Số liệu: xem `w11_ood/antiuav300/ood_metrics.json` (khối `registered` là chỉ số đăng ký trước, khối `exploratory` là thăm dò) và `results/W11/ood/ood_explore_antiuav300.json`. README này không chép lại số.

Ghi chú: trường `actions_run_id` trong `w11_ood/inputs.json` để trống vì notebook không nhận biến này. ID run nằm trong `ACTIONS_OUTPUT_MANIFEST.json`.
