# Phân tích lỗi hậu nghiệm trên test W10 (#161)

**Phạm vi:** phân tích thăm dò sau khi test đã được mở; không đổi mô hình, ngưỡng, ROI, tracker hay luật cảnh báo theo các kết quả này. Các cải tiến ở cuối là giả thuyết cho W11–W12, phải được đánh giá theo giao thức mới trên train/validation độc lập; không dùng test để chọn phương án.

**Bằng chứng chính:** `results/W10/kaggle_run_24/w10_test/` (run 24, 32 video, 10.027 frame, 1.018 ảnh stride-10, 993 hộp GT), đặc biệt `metrics/test_metrics.json`, `metrics/test_per_video.csv`, `metrics/test_confusion.csv`, `dets/`, `tracks/`, `gt/` và `events.sqlite`. Phân rã theo video/cỡ hộp/confidence được tái lập bằng `scripts/experiments/w10_test_error_analysis.py`; phép ghép ma trận nhầm dùng cùng quy tắc `scripts/experiments/w7_postproc.py::det_metrics`, còn chỉ số tổng hợp dùng `scripts/experiments/w10_test_metrics.py`. Lệnh:

```text
python scripts/experiments/w10_test_error_analysis.py --out <thu_muc_tam>/w10_test_error_analysis.json
```

Tất cả ngưỡng vẫn theo giao thức đã merge: C0, `conf=0,25`, IoU `0,5`, ảnh stride-10, ByteTrack-e1, R0/R1 và ROI `center_hex`. Script kiểm tra các số phân rã nhầm lớp của Drone/Bird khớp với confusion W7 trong `test_metrics.json`. Không đọc hoặc sửa video nguồn.

## 1. Tóm tắt detection

| Chỉ số | Test (CI 95% nếu có) | ADR-0005 |
|---|---:|---|
| mAP@0,5 / mAP@0,5:0,95 | 0,843 [0,780; 0,912] / 0,363 [0,313; 0,432] | — |
| AP@0,5 Drone | 0,867 [0,789; 0,935] | ≥ 0,80: **PASS** |
| Precision Drone tại 0,25 | 0,832 [0,752; 0,912] | ≥ 0,85: **FAIL** |
| Recall Drone tại 0,25 | 0,923 [0,855; 0,977] | ≥ 0,85: **PASS** |

AP và P/R là hai đường inference riêng theo giao thức: AP từ `ap_preds.csv.gz`; P/R/F1 và confusion từ `dets/` của e1pipe C0. Không thay ngưỡng để cải thiện kết quả.

### 1.1 Vì sao precision Drone là 0,832

Ở ngưỡng vận hành có 312 TP và 63 FP Drone, tức `312 / (312 + 63) = 0,832`. Trong confusion W7, `nen→Drone` nghĩa là dự đoán **không ghép được với GT nào ở IoU ≥ 0,5**; không có nghĩa frame không có hộp GT. Script tính thêm IoU lớn nhất của mỗi dự đoán với mọi GT trong frame, kể cả GT đã được dự đoán trước đó:

| Nguồn trong confusion W7 | Số FP Drone | Video tập trung | Cỡ hộp dự đoán | Confidence dự đoán |
|---|---:|---|---|---|
| `Airplane→Drone` | 22 | `V_AIRPLANE_020`: 12; `V_AIRPLANE_035`: 6; `V_AIRPLANE_040`: 4 | 21 medium, 1 small | 21 ở `[0,25; 0,50)`, 1 ở `[0,50; 0,75)` |
| `nen→Drone` (không ghép GT ở IoU ≥0,5) | 41 | `V_DRONE_054`: 7; `V_DRONE_035`: 6; `V_DRONE_050`: 6; `V_AIRPLANE_035`: 5; `V_AIRPLANE_020`: 4; các video còn lại: 13 | 22 small, 19 medium | 26 ở `[0,25; 0,50)`, 12 ở `[0,50; 0,75)`, 3 ở `[0,75; 1,00]` |

Phân rã IoU lớn nhất của 41 dự đoán `nen→Drone`:

| Trường hợp | Số |
|---|---:|
| Frame thật sự không có hộp GT | 12 |
| GT Drone gần nhất có IoU 0,39–0,48 (lỗi định vị/kích thước, dưới ngưỡng ghép 0,5) | 14 |
| GT Drone gần nhất có IoU < 0,3 | 6 |
| GT Airplane có IoU 0,76–0,89 nhưng đã được một dự đoán Airplane ghép trước (hộp trùng khác lớp) | 9 |

Vì vậy, có **31/63** FP Drone liên quan đến Airplane: 22 `Airplane→Drone` trong confusion cộng 9 hộp Drone trùng lên một GT Airplane đã được ghép. 9 hộp này phù hợp với việc NMS V2 chỉ lọc trong cùng lớp. 14 trường hợp IoU 0,39–0,48 là lỗi định vị gần ngưỡng, không phải 14 vật thể không phải Drone bị nhận nhầm. Chỉ 12/63 là ở frame không có hộp GT. Các nhóm và IoU từng dòng được xuất trong `confusion_errors_test.unmatched_drone_reasons` và `confusion_errors_test.records` của JSON do script sinh.

Các lỗi tại frame không có hộp GT không đồng nghĩa chắc chắn là nền trống: dữ liệu chỉ lưu nhãn/hộp, không xác định vật thể chưa gán nhãn hay thành phần cảnh. Tỷ lệ Drone không ghép GT và các nhóm cỡ hộp ở bảng tính theo **hộp dự đoán**, không phải diện tích hộp GT.

### 1.2 Bird và cỡ vật thể

Precision Bird là 0,579 theo matching cùng lớp (99 TP, 72 FP). Ma trận confusion W7 ghép hình học độc lập cho 63 `nen→Bird`, 8 `Airplane→Bird` và 2 `Drone→Bird`; không cộng ba số này để thay cho 72 FP class-aware vì hai phép ghép độc lập có thể chọn các hộp khác nhau. Trong 63 trường hợp `nen→Bird`, các video nhiều nhất là `V_BIRD_040` (24), `V_AIRPLANE_040` (20), `V_AIRPLANE_035` (10) và `V_AIRPLANE_004` (4). 52/63 hộp Bird dự đoán thuộc cỡ small; 58/63 có confidence `[0,25; 0,50)`. Nhãn/hộp đã lưu không cho biết chính xác đó là vật gì hay chi tiết nền trong cảnh; cần xem ảnh/video gốc để kết luận trực quan.

| Cỡ hộp GT | mAP@0,5 | Lớp AP@0,5 thấp nhất |
|---|---:|---|
| Small | 0,685 | Helicopter: 0,513 (AP@0,5:0,95: 0,113) |
| Medium | 0,722 | Bird: 0,429 (AP@0,5:0,95: 0,184) |
| Large | 0,890 | Bird/Drone: N/A, không có GT ở cỡ này; trung bình chỉ gồm Airplane và Helicopter |

## 2. Tracking theo video

| Split | Frame GT / khớp | Track recall pooled | ID switch | IDSW / 1.000 frame GT | Fragment |
|---|---:|---:|---:|---:|---:|
| Val W9 C0 | 11.604 / 9.723 | 0,838 | 23 | 1,98 | 321 |
| Test W10 | 9.910 / 9.000 | 0,908 | 50 | 5,05 | 130 |

Các video có ID switch (video: số lần): `V_AIRPLANE_035`: 13; `V_BIRD_050`: 11; `V_HELICOPTER_037`: 11; `V_AIRPLANE_020`: 8; `V_AIRPLANE_040`: 4; `V_HELICOPTER_038`: 2; `V_HELICOPTER_008`: 1.

Các video có fragment (video: số lần): `V_DRONE_054`: 20; `V_AIRPLANE_010`: 19; `V_BIRD_050`: 10; `V_DRONE_093`: 9; `V_DRONE_089`: 8; `V_DRONE_050`, `V_DRONE_070`, `V_DRONE_091`: 7 mỗi video; `V_AIRPLANE_035`, `V_BIRD_040`, `V_HELICOPTER_034`: 6 mỗi video; `V_DRONE_035`: 5; `V_AIRPLANE_040`: 4; `V_HELICOPTER_008`: 3; `V_AIRPLANE_020`, `V_HELICOPTER_024`, `V_HELICOPTER_037`, `V_HELICOPTER_038`: 2 mỗi video; `V_AIRPLANE_004`, `V_AIRPLANE_050`, `V_DRONE_026`, `V_DRONE_063`, `V_HELICOPTER_020`: 1 mỗi video. Bảng đầy đủ theo video và lớp có trong JSON do script sinh.

So với val, test có recall theo track cao hơn nhưng IDSW/1.000 frame cao hơn. Số fragment tuyệt đối thấp hơn một phần vì test có ít frame GT hơn; đây là mô tả của hai split khác nhau, không phải bằng chứng rằng chất lượng tracking đã cải thiện.

## 3. So sánh điểm vận hành val/test

So sánh dùng C0 cùng weights SHA-256 `a3de1e0195e4380aac497612296ed57f67e41ceb5ae3314e82a5ad66b125ef8a`, cùng `conf=0,25`, IoU 0,5, stride-10 và cùng metric implementation. W9 không lưu GT trong bundle rep1; script dùng GT W8 cho đúng 38 video val. Đã xác nhận danh sách video, lớp, số frame, FPS, chiều rộng và chiều cao khớp hoàn toàn với `results/W09/kaggle_run_18/w9_C0_rep1/meta.csv`. Đây là P/R/F1 ở operating point; không so AP vì W9 C0 chỉ lưu detection `conf=0,1`, không lưu tập candidate `conf=0,001` để tái lập AP.

Precision Drone 0,867 trong phép tính hiện tại **không loại 40 ảnh val lỗi nhãn**. Số W9 C0 chính thức là 0,8962 (`results/W09/benchmark/benchmark_summary.json`), tính sau khi bỏ 40 ảnh trong `results/W06/val_negative_frames/manual_review_classification.csv`. Recall Drone không đổi (0,8718) vì các ảnh bị loại không có GT Drone. Do đó precision test 0,832 giảm **3,5 điểm phần trăm** so với phép tính val hiện tại, hoặc **6,4 điểm phần trăm** nếu so với số precision W9 đã báo chính thức.

| Lớp | Precision val → test (Δ điểm %) | Recall val → test (Δ điểm %) | F1 val → test (Δ điểm %) |
|---|---:|---:|---:|
| Airplane | 0,809 → 0,821 (+1,3) | 0,702 → 0,801 (+9,9) | 0,752 → 0,811 (+5,9) |
| Bird | 0,437 → 0,579 (+14,2) | 0,712 → 0,884 (+17,2) | 0,542 → 0,700 (+15,8) |
| Drone | 0,867 → 0,832 (−3,5) | 0,872 → 0,923 (+5,1) | 0,869 → 0,875 (+0,6) |
| Helicopter | 0,872 → 0,927 (+5,5) | 0,814 → 0,844 (+3,0) | 0,842 → 0,883 (+4,1) |

AP theo lớp/cỡ hộp/video có trong `metrics/test_metrics.json`; các số theo video val/test và các chi tiết lỗi theo confidence/cỡ hộp được sinh lại từ script. Không diễn giải các chênh lệch này như một phép chọn mô hình; mô hình và mọi luật đã khóa trước khi mở test.

## 4. Cảnh báo sai trên video không Drone

Tập không Drone trong test chỉ có 3,66 phút (0,0611 giờ). Cả hai luật có event recall 11/11; R0 và R1 đều sinh 3 cảnh báo sai, tương đương 49,13 cảnh báo/giờ, nên mức giảm R1 so với R0 là 0% (**FAIL** mục tiêu ≥30%). Val W9 C0 có 7 cảnh báo sai R0 và 0 R1 trong thời lượng không Drone gần tương đương 3,66 phút; mẫu rất nhỏ và chênh lệch cảnh báo theo split đáng lưu ý, nhưng không đủ căn cứ suy rộng.

| Luật | Video | Khoảng frame cảnh báo (đầu-cuối) | Đối tượng khớp GT tại đầu cảnh báo |
|---|---|---|---|
| R0 | `V_AIRPLANE_020` | 0–290 | Airplane, IoU 0,845 |
| R0 | `V_AIRPLANE_035` | 124–222 | Airplane, IoU 0,881 |
| R0 | `V_AIRPLANE_040` | 64–116 | Airplane, IoU 0,748 |
| R1 | `V_AIRPLANE_035` | 142–171 | Airplane, IoU 0,884; track 8 |
| R1 | `V_AIRPLANE_035` | 186–210 | Airplane, IoU 0,890; track 9 |
| R1 | `V_AIRPLANE_040` | 80–116 | Airplane, IoU 0,833; track 19 |

Ở cả sáu đầu cảnh báo, detection/track Drone khớp với hộp GT Airplane ở IoU ≥0,5. Vì vậy có thể quy lỗi ở mức **nhầm nhãn Airplane thành Drone**, không phải xác định vật thể/đặc điểm nền thực tế trong video. Không có media test trong bundle để kiểm tra trực quan.

## 5. Hướng đánh giá tiếp theo (không tối ưu trên test)

Hard negative đã được thử trong W10 (#175): số frame Drone sai trên `neg_eval` giảm từ 12.001 xuống 152 (98,7%), nhưng recall Drone val giảm từ 0,8718 xuống 0,8408 (−0,031), vượt mức giảm tối đa 0,02 của ADR-0011 mục 4. Biến thể `-hn` vì vậy bị loại; mô hình được giữ là v1. Không lặp lại thí nghiệm này như một đề xuất mới.

1. **W12 (a) NMS không xét lớp:** so sánh V1 với NMS cùng lớp hiện tại trên validation đã khóa; báo confusion Airplane→Drone, các chỉ số P/R/F1 từng lớp và R0/R1. Đặt trước ngưỡng và tiêu chí trước khi chạy; không chọn theo test. Giả thuyết là giảm các hộp chồng khác lớp đã thấy trong phân tích hậu nghiệm.
2. **W12 (b) ngưỡng Drone riêng cho `-hn`:** chỉ như một thí nghiệm, không thay đổi quyết định giữ v1. Chọn ngưỡng riêng trên val để recall Drone đạt ít nhất `recall_v1 − 0,02`; đóng băng ngưỡng rồi mới đo false Drone frames và cảnh báo sai trên `neg_eval`. Không chọn ngưỡng theo test.
3. **Kiểm tra lỗi Bird:** lập danh sách frame có FP Bird từ validation, phân loại thủ công bằng giao thức đóng băng (vật đã nhãn, vật chưa nhãn, nền/artefact, nhầm lớp); nếu thiếu nhãn thì sửa dữ liệu train/val theo quy trình độc lập rồi đánh giá lại validation. Không dùng 63 frame test để bổ sung train.
4. **Giảm phân mảnh tracking:** benchmark cấu hình tracker hiện tại và tối đa một phương án đã định nghĩa trước trên validation; tiêu chí chọn là giảm IDSW/1.000 frame GT ≥20% mà track recall không giảm quá 0,02. Chỉ đưa kết quả sang W11/W12 nếu đạt, không dùng các video test có fragment cao để dò tham số.

Các đề xuất trên là giả thuyết, không phải kết luận nhân quả. Test giữ nguyên kết quả và chỉ phục vụ báo cáo cuối.
