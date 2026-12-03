# W10 (đợt 30/11–02/12/2026, ADR-0017) — Planned / Done / Evidence / Problems / Next

Milestone `Tuan10`. Kế hoạch: `docs/w10/W10_W14_PLAN.md` (ADR-0017, ADR-0018, An approve PR #163). Giao thức viết trước khi chạy: `docs/w10/hn_experiment.md` (hard negative), `docs/w10/neg_sources_v2_protocol.md` (Commons v2, AirBirds), `docs/w10/test_eval_protocol.md` (test, An viết, PR #168). Evidence: `Evidence/W10/`, tạo bằng `scripts/reporting/build_evidence.py` sau pytest. W10 không bắt buộc tag (Đề cương mục 10): ghi commit cuối đợt ở issue #162.

| Issue | Planned | Done | Evidence | Trạng thái |
|---|---|---|---|---|
| #157 W10-01 (Quang) | Tập âm tính v2: gộp Commons v1, lập và gộp Commons v2, AirBirds; đo cảnh báo sai/giờ theo nguồn | Commons v1 giữ 22/83 clip, v2 giữ 14/99 (hai người sàng lọc độc lập). AirBirds phần 0–4: 1.260 chuỗi sàng lọc hai người, giữ 1.235. Đo v1 trên Commons `neg_eval` (run 21, 21 clip, 18,78 phút) và AirBirds (run 23, 1.037 chuỗi, 91,97 phút). Phát hiện chữ OSD camera bị gọi là Drone (run 23b), chạy lại có xoá OSD (run 23c, sai lệch 6.3). Tổng `neg_eval` mọi nguồn **137,21 phút ≥ 120** | `data/manifests/neg_commons_v1.csv`, `neg_commons_v2.csv`, `data/manifests/airbirds/`, `results/W10/kaggle_run_21/`, `kaggle_run_23/`, `kaggle_run_23b/`, `kaggle_run_23c/`, `results/W10/neg_eval/` | DONE |
| #158 W10-02 (Quang) | Hard negative `e1-yolo-v1-hn` 3 seed, áp luật ADR-0011 mục 4 | Run 22: v1 + 2.413 frame `neg_train` (15 clip Commons), 3 seed. Áp luật: 3/4 điều kiện đạt, **recall Drone giảm 0,031 > 0,02 → giữ v1** (kết quả âm) | `results/W10/kaggle_run_22/`, `results/W10/hn/hn_decision.json` | DONE |
| #159 W10-03 (Quang) | Mở test: detection + tracking + cảnh báo với mô hình chọn trên val | Ghi mô hình trước khi mở test (`test_model_choice.json`), danh sách test 32/43 video theo luật run 03b. Run 24 mở test **một lần**; tái lập ngoài Kaggle khớp (sai số 1e-6) | `data/manifests/test_manifest_v1.csv`, `data/manifests/test_model_choice.json`, `results/W10/kaggle_run_24/` | DONE |
| #160 W10-04 (An) | Sàng lọc độc lập Commons v1, v2, AirBirds; review ADR-0017, ADR-0018 | Approve #163 (ADR-0017, ADR-0018). Tệp sàng lọc của An cho Commons v1, v2 và AirBirds v1 (phần 0–3), v2 (phần 4) | `data/manifests/neg_commons_screening/`, `data/manifests/airbirds/screening/` | DONE |
| #161 W10-05 (An) | Giao thức đánh giá test (viết trước) và phân tích lỗi trên test | Giao thức test (PR #168, merge trước run 24). Phân tích lỗi hậu nghiệm (PR #180): 31/63 FP Drone liên quan Airplane | `docs/w10/test_eval_protocol.md`, `docs/w10/test_error_analysis.md` | DONE |
| #162 W10-06 (Quang) | Báo cáo W10, v0.10, Evidence/W10, commit cuối đợt | Báo cáo công việc, v0.10 (mục 3.2.6, 5.3.10, 5.3.11, 5.4.9, 5.4.10), Evidence/W10 | `reports/w10/`, `Evidence/W10/` | Bản nộp |

## Kết quả chính

### Test (run 24, v1 `s20261030`, C0, 32 video, 10.027 frame)
Nguồn: `results/W10/kaggle_run_24/w10_test/metrics/test_metrics.json`. CI 95%: bootstrap 10.000 lần theo video, phân tầng theo lớp video, seed 20261129.

| Chỉ số | Giá trị [CI 95%] | Ngưỡng ADR-0005 |
|---|---|---|
| mAP@0,5 / mAP@0,5:0,95 | 0,843 [0,780; 0,912] / 0,363 [0,313; 0,432] | — |
| AP@0,5 Drone | 0,867 [0,789; 0,935] | ≥ 0,80: **đạt** |
| Precision Drone (conf 0,25) | 0,832 [0,752; 0,912] | ≥ 0,85: **không đạt** |
| Recall Drone (conf 0,25) | 0,923 [0,855; 0,977] | ≥ 0,85: **đạt** |
| Track recall gộp / ID switch mỗi 1.000 frame GT | 0,908 / 5,05 (Drone: 0 ID switch) | — |
| Event recall R0 / R1 | 11/11 / 11/11 | R1 giảm ≤ 5 điểm %: **đạt** |
| Cảnh báo sai trên 3,66 phút video test không Drone | R0 3, R1 3 | R1 giảm ≥ 30%: **không đạt** trên mẫu này |

AP@0,5 theo lớp: Airplane 0,822, Bird 0,738, Drone 0,867, Helicopter 0,946. Theo phân tích của An: 31/63 FP Drone liên quan Airplane (22 nhầm lớp, 9 hộp Drone trùng lên Airplane đã ghép), 14 lệch vị trí (IoU 0,39–0,48), 12 ở frame không có hộp GT.

### Cảnh báo sai theo nguồn âm tính (v1, C0, ROI `center_hex`)
Nguồn: `results/W10/neg_eval/neg_eval_summary.json`.

| Nguồn | Phút | R0 | R1 |
|---|---|---|---|
| FBD-SV-2024 (run 19b3) | 19,13 | 142 | 44 |
| Svanström val không Drone (run 17) | 3,67 | 7 | 0 |
| Svanström test không Drone (run 24) | 3,66 | 3 | 3 |
| Wikimedia Commons v1+v2 `neg_eval` (run 21) | 18,78 | 79 | 16 |
| AirBirds phần 0–4, chuỗi ≥ 10 ảnh, 5 fps (run 23, giao thức) | 91,97 | 360 | 65 |
| **Tổng có AirBirds** | **137,21** | **591 (258,4/giờ)** | **128 (56,0/giờ, cận trên 64,8)** |
| Tổng không AirBirds | 45,24 | 231 | 63 (83,6/giờ) |
| AirBirds xoá OSD (run 23c, sai lệch 6.3, báo kèm) | 91,97 | 353 | 71 |

Trên 137 phút, R1 giảm 78% cảnh báo sai so với R0, nhưng 56 cảnh báo sai/giờ còn quá cao để vận hành.

### Hard negative (run 22, val + `neg_eval` FBD-SV và Commons)
Nguồn: `results/W10/hn/hn_decision.json`. Seed đại diện `-hn` = 20261029 (mAP trung vị).

| Điều kiện ADR-0011 mục 4 | v1 | `-hn` | Kết quả |
|---|---|---|---|
| mAP@0,5:0,95 trung bình 3 seed giảm ≤ 0,01 | 0,34403 | 0,34347 | đạt |
| Recall Drone (val, conf 0,25) giảm ≤ 0,02 | 0,8718 | 0,8408 | **không đạt** |
| Event recall R1 không giảm | 23/23 | 23/23 | đạt |
| Frame có Drone trên `neg_eval` giảm ≥ 30% | 12.001 | 152 | đạt (−98,7%) |

## Problems
1. Precision Drone trên test 0,832 < 0,85. Một nửa FP Drone liên quan máy bay (nhầm lớp và hộp trùng khác lớp, NMS V2 chỉ lọc cùng lớp).
2. Cảnh báo sai trên chim vẫn cao: R1 56/giờ trên 137 phút âm tính. `-hn` giảm 98,7% frame Drone sai nhưng mất 0,031 recall Drone nên luật đặt trước giữ v1.
3. Tiêu chí "R1 giảm ≥ 30% cảnh báo sai" không đánh giá được trên phần test không Drone (3,66 phút, 3 cảnh báo mỗi luật); trên 137 phút âm tính đa nguồn thì R1 giảm 78%.
4. AirBirds ở 5 fps và chim rất nhỏ: tần suất cảnh báo sai không so trực tiếp với nguồn 30 fps; chữ OSD camera bị gọi là Drone ở 97,7% frame (run 23). Xoá OSD (run 23c) đổi R1 65 → 71, R0 360 → 353 (độ nhạy khoảng ±10%).
5. Kiểm tái lập trong `hn_experiment.md` mục 5 (so với số Kaggle in ra) không làm được vì run 22 không in số đó; thay bằng chạy lại toàn bộ bộ áp luật ngoài Kaggle (khớp `hn_decision.json`, Evidence/W10).
6. Quy trình: 10 PR của Quang merge khi An chưa review (ADR-0017 mục 5 cho phép với PR không có luật mới); `check_structure.py` còn 10 WARN, 0 FAIL. An cần review sau merge.
7. Kaggle hay để job ở QUEUED khi gọi qua Actions; Quang chạy tay, Actions chỉ tải Output (job `fetch`, PR #177, #181).

## Next (W11, 03–05/12: kiểm độ bền, feature freeze, benchmark cố định, tag `w11`)
- Viết trước luật W11 (độ bền: nhiễu, mờ, nén, độ sáng; benchmark cố định trên test với cấu hình C0 đã khóa) và cho An duyệt.
- Benchmark tốc độ cố định trên test và chạy ổn định với bộ đo ghi độ trễ xuống đĩa theo video.
- Feature freeze: khóa cấu hình, weights, ROI, luật cảnh báo; README và release `w11`.
- Ghi đề xuất ablation W12 (luật đặt trước, chỉ trên val): NMS khác lớp (agnostic) cho cặp Drone–Airplane; ngưỡng Drone riêng cho `-hn`; TensorRT 640×512.
