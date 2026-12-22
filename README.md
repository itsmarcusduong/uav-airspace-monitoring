# E1 UAV Airspace Monitoring

**Repository description:** Reproducible research, data governance and implementation evidence for the E1 graduation project, *Detection, classification and tracking of UAVs in airport airspace using deep learning*.

Đồ án tốt nghiệp nhóm **E1** (PTIT, Khoa CNTT1; GVHD TS. Nguyễn Tất Thắng; Lê Ngọc An, Dương Minh Quang), 27/09–31/12/2026.

Hệ thống nhận video từ camera mặt đất và chạy qua chuỗi: phát hiện, phân loại (Drone, Bird, Airplane, Helicopter), theo dõi, cảnh báo khi UAV vào vùng giám sát, lưu sự kiện, rồi hiển thị trên dashboard.

Repo này chỉ chứa mã, cấu hình, quyết định (ADR), kết quả nhỏ (CSV/JSON) và minh chứng theo tuần. **Không** chứa dữ liệu, weights hay video. Những thứ đó được lưu ngoài Git, kèm manifest và SHA-256.

> README này cập nhật khi chốt tuần, hoặc khi thay đổi cách chạy, cấu trúc thư mục hay kết quả chính. Số liệu chi tiết và nguồn của chúng nằm trong `docs/status/` và `Evidence/WNN/`.

## Trạng thái (cập nhật 22/12/2026: bản nộp cuối là quyển v1.2, release và tag `v1.2`; hệ thống không đổi từ feature freeze W11)

| Tuần | Mốc (thang chấm GVHD) | Kết quả chính | Tag / commit cuối tuần |
|---|---|---|---|
| W1–W2 | Lớp, metric, dataset, quy tắc nhãn; chuẩn hóa dataset | Svanström là dữ liệu chính (CC0-1.0); split theo video 454/98/98 (ADR-0003) | — |
| W3–W4 | Baseline; tuning, so sánh | Baseline A (YOLOv8n @640); so sánh 6 cấu hình (ADR-0007); split đóng băng | `w04` |
| W5 | Tích hợp tracker | YOLO11n chọn sau 3 seed (ADR-0007); ByteTrack-e1 (ADR-0008) | `w05` |
| W6 | Geofence, cảnh báo | Luật R1 theo track: cảnh báo sai trên video không Drone 7 → 0, event recall 23/23 trên val (ADR-0009) | `154a596` |
| W7 | Hard negative, phân tích nhầm lẫn | Hậu xử lý V2 (NMS cùng lớp IoU 0,5) chọn theo luật đặt trước, đo offline (ADR-0012) | `9c99539` |
| W8 | Pipeline E2E, dashboard, log | V2 xác nhận trên video thật: ID switch / 1000 frame GT 18,01 → 1,98. Pipeline phát lại (SQLite, FastAPI + WebSocket, dashboard). 13 ca E2E: 9 đạt, 0 trượt, 4 không kiểm được ở phát lại (ADR-0015) | `w08` |
| W9 | Tối ưu suy luận, FPS/độ trễ | `e1pipe` chạy từng frame qua cổng tái tạo so với run 17. Luật C chọn **C0** (PyTorch fp32): 89,3 FPS, p95 12,1 ms trên T4; C2 TensorRT nhanh hơn nhưng không đạt giới hạn độ chính xác. Chạy 60 phút đạt. FBD-SV-2024: R1 138 cảnh báo sai/giờ → hard negative ở W10 (ADR-0011) | commit cuối tuần ở issue #134 |
| W10 | Đánh giá detection + tracking trên test | Hard negative `-hn` 3 seed: recall Drone −0,031 > 0,02 → **giữ v1** (ADR-0011 mục 4). Test (32 video, mở một lần): mAP@0,5 0,843, AP@0,5 Drone 0,867, P/R Drone 0,832/0,923 (P không đạt 0,85). Tập âm tính 5 nguồn 137,2 phút: R1 giảm 78% so với R0 nhưng còn 56 cảnh báo sai/giờ | commit cuối đợt ở issue #162 |
| W11 | Độ bền, feature freeze, benchmark cố định | Feature freeze (`data/manifests/freeze_w11.json`, `w11_freeze.py --check`). Benchmark C0 trên test: 90,76 FPS, p95 12,02 ms; chạy 60 phút, RSS phút 60 / phút 10 = 1,0027. Độ bền: cả 10 biến đổi tổng hợp làm AP@0,5 Drone giảm có ý nghĩa (nặng nhất làm tối ×0,25: recall Drone 0,027). OOD: AP@0,5 Drone 0,0003 (UAVDB), 0,0052 (Anti-UAV300 RGB). Chỉ báo cáo, không chọn lại | `w11` |
| W12 | Ablation, thống kê | Luật `docs/w12/W12_PLAN.md` (An duyệt). Ablation một yếu tố trên val (run 28): NMS 0,7 kém hơn có ý nghĩa (ID switch +16,03, Drone P −0,115, AP Drone −0,011); NMS không xét lớp, BoT-SORT-e1 không khác có ý nghĩa; R0 thêm 114,6 cảnh báo sai/giờ so với R1. UAVDB val (run 29a): chia ô bị loại vì không đạt NFR1 (7,07 ảnh/s), imgsz 1280 hòa với 640 → giữ U0, không chạy test UAVDB. Hệ thống không đổi | commit cuối tuần ghi trong báo cáo W12 |
| W13 | Demo rehearsal, quyển | Luật `docs/w13/W13_W14_PLAN.md` (An duyệt PR #223). Video demo dựng từ bằng chứng test run 24, không suy luận lại (run 30): R1 tính lại trùng run 24, 4 video chọn theo luật, ở Google Drive `demo/W13`. E2E: fixture tự động 8/8 PASS; An chạy tay 9 PASS, 5 chưa kiểm được ở chế độ phát lại, 0 FAIL (`results/W13/e2e/`). Chương VI (An). Hệ thống không đổi | `46d293a` (issue #220) |
| W14 | Release cuối | Quyển v1.0 (`reports/w14/`) thêm Phụ lục A–E. Evidence/W14 kiểm Evidence W01–W13 còn nguyên, đủ báo cáo các tuần, README không dẫn tới tệp không tồn tại. Không chạy thêm thí nghiệm | `w14`, release v1.0 |
| Hoàn thiện quyển | Trình bày theo mẫu của Khoa | Quyển v1.1 (`reports/final/`) dựng tất định từ v1.0 bằng `scripts/reporting/build_final_v11.py`: bỏ khung hướng dẫn của template, Lời cảm ơn, bảng viết tắt đầy đủ, định dạng thống nhất; không đổi số liệu (kiểm trong `docs/status/final_v11_check.json`). GVHD xác nhận chỉ tiêu theo đề xuất của nhóm (ADR-0005 Accepted, #7) | `v1.1` |
| **Bản nộp cuối** | Quyển v1.2 | Điền đủ thông tin trang đề cương, chỉnh trình bày và diễn đạt so với v1.1; không đổi kết quả thí nghiệm. Tệp Word và PDF đính kèm [release v1.2](https://github.com/itsmarcusduong/uav-airspace-monitoring/releases/tag/v1.2), không lưu trong nhánh `main` | `v1.2` (`c283f8a`) |

Chi tiết từng tuần: `docs/status/WNN_planned_done_evidence.md`. Kế hoạch tuần: `docs/wN/WN_PLAN.md`. Số W1–W9 đo trên **val**. Test chỉ mở một lần ở W10 (run 24) theo giao thức viết trước `docs/w10/test_eval_protocol.md`; W11 dùng lại test chỉ để đo tốc độ và độ bền (báo cáo, không chọn). Các thí nghiệm sau chỉ chọn trên val.

## Quyết định đang áp dụng
Toàn bộ trong `docs/decisions/`. Những ADR ảnh hưởng trực tiếp tới cách chạy hiện tại:

| ADR | Nội dung |
|---|---|
| ADR-0003 | Chia train/val/test theo video, không chia theo frame |
| ADR-0007 | Detector YOLO11n `yolo11n_640_s20261030`, `best.pt` SHA-256 `a3de1e01…` |
| ADR-0008 | ByteTrack-e1 (`configs/tracker_bytetrack_e1.yaml`); đánh giá tracking bằng GT dẫn xuất, không báo HOTA/IDF1 |
| ADR-0009 | Cảnh báo R1 theo track, ROI `center_hex` (`configs/roi_w6.yaml`, `configs/alert_e1.yaml`) |
| ADR-0012 | NMS cùng lớp IoU 0,5 trong detector (V2), xác nhận ở W8 |
| ADR-0013, ADR-0014 | Tập âm tính từ nguồn công khai; FBD-SV-2024 chỉ dùng đánh giá, không phân phối lại |
| ADR-0015 | Kiến trúc MVP: kho sự kiện SQLite chỉ thêm, API FastAPI + WebSocket, dashboard phát lại |
| ADR-0016 | Job Kaggle có thể chạy qua GitHub Actions (chỉ khi bấm tay); kết quả vào repo qua PR. Kaggle để hàng đợi thì chạy tay notebook, job `fetch` tải Output |
| ADR-0017 | Lịch rút gọn W10–W14 trước 10/12/2026; PR không có luật mới được merge khi An chưa review, An review sau merge |
| ADR-0019 | Làm W13–W14 sớm (05–06/12); hệ thống không đổi; luật chọn video demo viết trước |
| ADR-0018 | Nguồn âm tính v2: Wikimedia Commons v2, AirBirds (chỉ `neg_eval`, không lưu ảnh); Pixabay chờ cho phép |
| W11_PLAN mục A | Feature freeze: weights, cấu hình C0, cấu hình tracker/ROI/cảnh báo và mã vận hành khóa bằng `data/manifests/freeze_w11.json`; sửa phần đã khóa cần ADR và cập nhật tệp khóa trong cùng PR |

## Cấu trúc repo

| Thư mục | Nội dung |
|---|---|
| `scripts/kaggle/` | Job chạy trên Kaggle (xuất dữ liệu, huấn luyện, tracking, benchmark, tập âm tính) và `notebooks/` |
| `scripts/pipeline/` | `e1pipe` (pipeline từng frame), kho sự kiện `e1store`, `build_bundle`, API `api.py`, dashboard `static/` |
| `scripts/alert/`, `scripts/tracking/` | Luật cảnh báo R0/R1, đánh giá sự kiện; tracker chạy offline |
| `scripts/experiments/` | Áp luật đặt trước lên kết quả Kaggle (W7–W12), đánh giá test và bootstrap (`w10_test_metrics.py`), freeze (`w11_freeze.py`), độ bền ghép cặp và OOD (`w11_robust_metrics.py`, `w11_ood_metrics.py`), ablation (`w12_ablation_metrics.py`, `w12_uavdb_select.py`) |
| `scripts/demo/` | Dựng bundle dashboard từ bằng chứng test đã chấm (`w13_replay_bundle.py`), script quay video dashboard |
| `scripts/reporting/` | Dựng hình, báo cáo Word/PDF, `Evidence/WNN` |
| `scripts/dataset/`, `scripts/github/` | Manifest dữ liệu; kiểm cấu trúc GitHub theo mẫu GVHD |
| `configs/` | Cấu hình detector/tracker/ROI/cảnh báo (có SHA-256 trong bằng chứng) |
| `data/manifests/` | Manifest, license matrix, bằng chứng license |
| `results/WNN/` | Kết quả nhỏ (CSV/JSON) từ Kaggle và phân tích |
| `Evidence/WNN/` | Minh chứng theo tuần: README, metrics.csv, test-results, figures, manifest.json |
| `reports/wN/` | Hai báo cáo nộp hằng tuần (Word và PDF), bất biến sau khi nộp |
| `reports/final/` | Quyển v1.1. Bản nộp cuối v1.2 nằm ở [release v1.2](https://github.com/itsmarcusduong/uav-airspace-monitoring/releases/tag/v1.2) |
| `docs/` | Kế hoạch tuần, ADR, giao thức, trạng thái, tham chiếu |
| `tests/` | pytest trên dữ liệu tổng hợp và kết quả đã lưu |

## Chạy lại

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q                                   # khoảng 1 phút; test dashboard cần Playwright + Chromium
python scripts/experiments/w11_freeze.py --check
python scripts/reporting/build_evidence.py --weeks W14
python scripts/github/check_structure.py --weeks 14
```

- **Dữ liệu thật** (giải mã video, huấn luyện, benchmark) chỉ chạy trên Kaggle, theo notebook trong `scripts/kaggle/notebooks/`. Dataset tools dựng bằng `python scripts/kaggle/make_tools_bundle.py --out <thư mục> --zip`; notebook kiểm commit và SHA-256 của tools trước khi chạy.
- **Áp luật lên kết quả**, ví dụ W9: `python scripts/experiments/w9_bench_select.py --runs results/W09/kaggle_run_18 results/W09/kaggle_run_18b --stability results/W09/kaggle_run_20/w9_C0_rep1_stab --out results/W09/benchmark`.
- **Tính lại test ngoài Kaggle** (W10): `python scripts/experiments/w10_test_metrics.py --evidence results/W10/kaggle_run_24/w10_test --out <thư mục> --check results/W10/kaggle_run_24/w10_test/metrics/test_metrics.json`.
- **Tính lại W11 ngoài Kaggle**: benchmark `python scripts/experiments/w11_bench_select.py --run results/W11/kaggle_run_26 --out <thư mục>`; độ bền `python scripts/experiments/w11_robust_metrics.py --run results/W11/kaggle_run_25/w11_robust --out <thư mục>` (khoảng 9 phút CPU); OOD `python scripts/experiments/w11_ood_metrics.py --dir results/W11/kaggle_run_27c/w11_ood/antiuav300 --out <thư mục>` (tương tự `kaggle_run_27d/w11_ood/uavdb`).
- **Tính lại W12 ngoài Kaggle**: ablation `python scripts/experiments/w12_ablation_metrics.py --run results/W12/kaggle_run_28/w12_ablation --out <thư mục>` (khoảng 2 phút CPU); luật chọn UAVDB `python scripts/experiments/w12_uavdb_select.py select --val results/W12/kaggle_run_29a/w12_uavdb_val --test-images results/W11/kaggle_run_27d/w11_ood/uavdb/images.csv --out <thư mục>`.
- **Video demo W13** (Kaggle run 30): `scripts/kaggle/w13_demo.py`, job Actions `run30_demo`. Bundle dashboard từ run 24: `python scripts/demo/w13_replay_bundle.py --evidence results/W10/kaggle_run_24/w10_test --commit <sha> --out <bundle> --demo-index <run 30>/w13_demo/demo_index.json --media-dir <run 30>/w13_demo/media`, rồi `python scripts/pipeline/api.py --bundle <bundle>` (http://127.0.0.1:8000/). Video ở Google Drive `demo/W13`.
- **Dashboard phát lại** (cần bundle, video không có trong repo): xem `scripts/pipeline/README.md`.

## Video demo
Google Drive, thư mục `demo/W13`: https://drive.google.com/drive/folders/171NhYkf0eJPcKczEuq2iaEfFq8Bi04z6
- Demo chính (thao tác tay, Lê Ngọc An): https://drive.google.com/file/d/1t11MB7hr_CfbIZdswp6yqutiIuOlakAZ/view
- Bản tự động dựng lại được (Playwright, `scripts/demo/record_dashboard_w13.js`): https://drive.google.com/file/d/1tHTCfA6-PRcaI_RfSSgD3Fj3srCj_oAS/view
- 4 video overlay chọn theo luật (`results/W13/kaggle_run_30/README.md`). Cách chọn bản chính: `docs/w13/demo_video_comparison.md`.

Hai video là chế độ phát lại kết quả đã tính (chức năng), không đo hiệu năng thời gian thực; hiệu năng xem `results/W11/benchmark/`.

## Dữ liệu và giấy phép
- Svanström Drone-detection-dataset: CC0-1.0 theo repository gốc. Dữ liệu chính cho train, val, test.
- FBD-SV-2024: chỉ dùng đánh giá, không thương mại, không phân phối lại (ADR-0014); dataset Kaggle để chế độ private.
- AirBirds (CC BY-NC-SA 4.0): chỉ `neg_eval`, ảnh đọc trực tiếp từ Hugging Face trong job, không lưu ảnh ở repo, Drive hay Kaggle Output (ADR-0018).
- UAVDB (CC BY-NC-SA 4.0 theo dữ liệu nguồn) và Anti-UAV300 (dữ liệu không ghi giấy phép): `needs_review`, hai thành viên ghi nhận đủ cho đánh giá nội bộ không thương mại (#188). Chỉ đánh giá ngoài phân phối ở W11, không huấn luyện; repo chỉ có hộp và số tổng hợp, không ảnh hay video; dataset Kaggle của bản con Anti-UAV300 để private.
- Wikimedia Commons: giấy phép ghi riêng từng tệp trong `data/manifests/neg_commons_v1.csv`, `neg_commons_v2.csv` (chỉ CC0, PD, CC BY, CC BY-SA).
- Trạng thái license từng nguồn: `data/manifests/license_matrix.csv`. Kiểm license trước khi tải hay phân phối bất kỳ dữ liệu nào.

## Quy trình
Mỗi tuần có milestone `TuanN`. Mỗi issue là một kết quả của một sinh viên. PR có reviewer là người còn lại. Luật chọn mô hình hay cấu hình được viết và merge **trước** khi chạy. Tag bắt buộc ở W4, W8, W11, W14 (ADR-0010; `CONTRIBUTING.md`).
