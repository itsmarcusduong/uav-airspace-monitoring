# Giao thức đánh giá tập test khả kiến (W10 #161)

- **Trạng thái:** tiền đăng ký; phải được merge trước khi mở nhãn/kết quả test. Nếu đã mở test, mọi thay đổi sau đó chỉ là phân tích thăm dò, không thay giao thức chính.
- **Chủ trì:** An; **review:** Quang.
- **Phạm vi:** split v1, modality khả kiến; test được dùng một lần để ước lượng kết quả cuối, không chọn mô hình hay ngưỡng.

## 1. Khóa dữ liệu và cấu hình trước khi chạy

1. Lấy các video `V_*` có `split=test` từ `data/splits/video_split_v1.csv` (43 video ban đầu). `results/W03/kaggle_run_03b/export_evidence/inclusion_decisions.csv` chỉ có quyết định cho train/val, không có test. Với 43 video này, áp dụng **đúng hàm quyết định** của `scripts/kaggle/w3_export_yolo.py` (`stage_decide`, run 03b):
   - review: ưu tiên `verdict` > `review_quang_v2` > `review_quang` trong `results/W03/review/review_assignment_w3.csv`, nối theo `video_id`. Cột `split` của tệp review là của **bản chia cũ (W2)**, không dùng. Loại `SAI_NHAN`; giữ `KHONG_RO` và video không có review.
   - `label_kind` (annotation audit W2): loại `minus`/`plusN`; giữ `plus1` với `offset0` khi nhóm modality|lớp|plus1 đạt độ nhạy IoU của run 03a (đóng băng từ W3) hoặc video `all_absent`.
   - Kết quả đã tính trước khi chạy mô hình (`scripts/experiments/w10_test_manifest.py` → `data/manifests/test_manifest_v1.csv` và `.json`): review 19 `OK`, 10 `SAI_NHAN`, 2 `KHONG_RO`, 12 chưa review; `label_kind` 17 `equal`, 23 `plus1`, 3 `minus`. **Giữ 32/43** (Airplane 9, Bird 4, Drone 11, Helicopter 8); loại 10 `SAI_NHAN` và 1 `minus` (`V_HELICOPTER_058`). Cùng hàm áp lên val tái tạo đúng 38/43 của run 03b; SHA-256 của split và audit khớp `inputs.json` của run 03b (sau khi đổi LF→CRLF).
   - Số liệu cũ "33 `OK`, 8 `SAI_NHAN`, 2 `KHONG_RO`, tối đa 35/43" ở bản trước của mục này là **sai**: được đếm theo cột `split` cũ của tệp review (xem mục 8).
   
   Không ép test có cùng số video với val; không loại video dựa trên dự đoán hoặc kết quả test. Chỉ áp dụng loại ảnh lỗi nếu đã có danh sách loại ảnh test-blind được đóng băng trước; không chuyển danh sách 40 ảnh bị loại của val sang test.
2. Dùng offset nhãn `offset0` theo ADR-0006 và chỉ các frame có nhãn hợp lệ theo chính sách ADR-0003/ADR-0004. Frame ngoài phạm vi nhãn không tự động được tính là âm tính.
3. Chọn duy nhất mô hình/weights theo luật validation ở ADR-0011 mục 4: `e1-yolo-v1` hoặc `e1-yolo-v1-hn`. Trước khi mở test, ghi tên mô hình, seed/checkpoint, SHA-256 weights và quyết định chọn. Không đổi mô hình, checkpoint hay luật chọn dựa trên test. Nếu báo cáo so sánh hai mô hình đã được chỉ định trước, chạy từng mô hình đúng một lần và không dùng test để chọn mô hình thắng.
4. Khóa inference/runtime: C0 (PyTorch fp32), cùng weights, `imgsz=640`, batch 1, tiền xử lý và NMS cùng lớp IoU 0,5 theo W8. Chạy đúng hai lượt inference trên mỗi video được giữ lại: (a) `e1pipe` C0 với detector `conf=0,1`, đúng pipeline đã benchmark, dùng đầu ra cho detection ở ngưỡng vận hành, tracking và cảnh báo; (b) `predict` với ngưỡng sàn `conf=0,001`, chỉ dùng đầu ra để tính AP. Không dùng đầu ra `predict` làm đầu vào tracker/cảnh báo hoặc thay cho đầu ra e1pipe; không chạy `model.val()` thay cho đường `predict`.
5. Khóa tracking/cảnh báo: ByteTrack-e1 (`configs/tracker_bytetrack_e1.yaml`), luật R0/R1 (`configs/alert_e1.yaml`), ROI `center_hex`, điểm đại diện `center`, cấu hình C0. Lưu SHA-256 của cấu hình, commit mã, phiên bản thư viện và thông tin GPU.
6. Mỗi đường inference đã khóa ở mục 1.4 chạy một lượt trên mỗi video. Nếu lỗi hạ tầng khiến một lượt không hợp lệ, chỉ được chạy lại nguyên cấu hình/đường inference sau khi lưu log và lý do; không chọn phần chạy có kết quả thuận lợi hơn. Không dò ngưỡng, ROI, NMS, weights hoặc tham số tracker trên test.

## 2. Detection

Tính AP từ predictions đã lưu của lượt `predict` `conf=0,001`; tính P/R/F1 và ma trận nhầm từ đầu ra lượt `e1pipe` C0 `conf=0,1`, lọc tới ngưỡng vận hành `conf=0,25`. Không lấy metric từ `model.val()`. Ghi rõ số video/ảnh/frame và số hộp GT trong mọi bảng.

- Báo mAP@0.5 và mAP@0.5:0.95 (các ngưỡng IoU 0,50–0,95 bước 0,05), AP theo lớp, cỡ hộp và video; báo P/R/F1 theo lớp, cỡ hộp GT và video. Ở mỗi IoU, ghép prediction với GT cùng lớp theo confidence giảm dần, mỗi prediction/GT tối đa một ghép; tính AP bằng precision envelope và nội suy 101 điểm theo evaluator Ultralytics 8.4.183. Với lát cắt cỡ hộp, GT ngoài lát cắt và prediction chỉ khớp với GT ngoài lát cắt được bỏ qua; với lát cắt video, AP tính cho lớp GT của video. Lưu predictions và phiên bản/script đánh giá để tái lập. Ngưỡng sàn 0,001 chỉ giữ đủ candidates cho đường cong AP, không phải ngưỡng vận hành.
- Báo P/R/F1 tại **conf=0,25**, không chọn lại ngưỡng. Lọc đầu ra e1pipe `conf=0,1` xuống `conf >= 0,25`, rồi ghép dự đoán theo confidence giảm dần, IoU ≥ 0,5, cùng lớp, mỗi GT và prediction được ghép tối đa một lần; dùng cùng cách tính với `scripts/experiments/w7_postproc.py::det_metrics`. Lượt `predict` `conf=0,001` chỉ dành cho AP.
- Báo P/R/F1 theo lớp, theo cỡ hộp GT và theo video; kèm ma trận nhầm có hàng/cột nền. Giữ cách ghép ma trận của W7: ghép hình học tại IoU ≥ 0,5 để phân biệt lỗi nhầm lớp, hộp GT không được ghép vào cột nền và prediction không được ghép vào hàng nền.
- Phân nhóm cỡ hộp theo diện tích GT trên ảnh gốc: nhỏ `<32² px²`, vừa `32²–<96² px²`, lớn `≥96² px²` (cùng quy ước `w3_analyze_baseline.py`). Với lát cắt không có GT, ghi `N/A`, không ghi 0.
- So với ADR-0005, ghi PASS/FAIL riêng cho Drone: AP@0.5 ≥ 0,80; precision ≥ 0,85 và recall ≥ 0,85 tại conf=0,25. Giữ nguyên các ngưỡng này dù kết quả không đạt.

## 3. Tracking

Dẫn xuất GT theo ADR-0008: mỗi video có một ID mục tiêu; frame chỉ tính là GT khi có hộp nhãn offset0. Mỗi frame GT được ghép với track có IoU lớn nhất, không xét lớp; khớp khi IoU ≥ 0,5.

Báo pooled track recall, ID switch trên 1.000 frame GT, fragment; kèm số frame GT, số frame ghép và bảng theo video/lớp. ID switch là lần đổi ID giữa hai frame GT được ghép liên tiếp, bỏ qua đoạn mất ghép; fragment là lần chuyển từ không ghép sang ghép sau lần ghép đầu. **Không báo HOTA hoặc IDF1** vì bộ dữ liệu không có ID ground truth độc lập (ADR-0008).

## 4. Cảnh báo R0/R1

Dùng đầu ra lượt e1pipe C0 `conf=0,1` đã khóa cho tracking và cảnh báo. R0 dùng detection Drone lọc `conf >= 0,25`; R1 dùng track ByteTrack-e1 và ngưỡng bằng chứng trong cấu hình ADR-0009. Không dùng lượt AP `predict` `conf=0,001` cho tracking/cảnh báo; không đổi ROI, điểm đại diện hay luật.

- GT sự kiện chỉ trên video Drone: tâm hộp GT ở trong `center_hex` liên tục ≥ 0,3 giây; gộp sự kiện cách nhau ≤ 1 giây. Cảnh báo khớp khi khoảng thời gian cảnh báo giao khoảng sự kiện mở rộng ±1 giây (ADR-0009).
- Báo event recall R0 và R1, số cảnh báo khớp/không khớp, cảnh báo sai trên video Drone riêng, và độ trễ theo sự kiện `alert_start - event_start` (trung vị, giây; giá trị âm là cảnh báo sớm). Kèm số sự kiện và số cảnh báo làm mẫu.
- Trên video test không Drone, mọi cảnh báo là cảnh báo sai. Báo số cảnh báo R0/R1, số giờ video và cảnh báo sai/giờ; ghi riêng nguồn `svanstrom_test` trong `neg_eval`, không gộp với nguồn Commons, AirBirds hay FBD-SV.
- Đối chiếu mục tiêu cảnh báo ADR-0005 tại `center_hex`/`center`: mức giảm cảnh báo sai R1 so với R0 ≥30% và event recall R1 không thấp hơn R0 quá 0,05. Nếu R0 có 0 cảnh báo sai, ghi `UNDETERMINED` cho tỷ lệ giảm theo ADR-0009; không diễn giải 0/0 thành đạt.

## 5. Đơn vị thống kê và khoảng tin cậy

- Đơn vị lấy mẫu là **video**, không phải frame, detection hay event. Báo point estimate và CI 95% cho các metric tổng hợp; đồng thời lưu metric và support từng video để phân tích.
- Dùng bootstrap phân tầng theo lớp video, lấy mẫu có hoàn lại trong từng lớp và giữ số video/lớp như tập được giữ lại; **10.000** lần, seed cố định **20261129**. CI percentile là phân vị 2,5% và 97,5%. Trong mỗi lần lấy mẫu, tính lại metric từ các video được chọn; với các tỷ lệ, cộng numerator/denominator rồi chia, không lấy trung bình không trọng số các tỷ lệ video.
- Với so sánh hai mô hình được khai báo trước, dùng cùng một mẫu video ở mỗi lần bootstrap (paired bootstrap) và báo CI của chênh lệch metric. Không đổi mô hình thắng theo CI hay point estimate trên test.
- Nếu một metric không xác định trong một lần bootstrap (mẫu không có mẫu số), loại lần đó khỏi CI và ghi số lần bị loại; nếu CI không tính được thì báo `N/A`, không thay bằng 0.

## 6. Kiểm tra trước khi tin kết quả

1. Trước khi mở test, lưu manifest gồm danh sách video giữ/loại, lý do, SHA-256 của split, quyết định bao gồm/loại, video/nhãn, weights, configs và commit mã; xác nhận lựa chọn mô hình chỉ dựa trên val.
2. Đọc video và ghi số frame đã giải mã. Số frame phải khớp metadata của video. Thiếu/lỗi frame hoặc lệch số frame làm lần chạy `INVALID`; dừng và ghi lỗi, không lặng lẽ bỏ video.
3. Tính metrics trong Kaggle và chạy evaluator offline trên cùng predictions/GT đã lưu. Số video, frame, detection, GT và confusion counts phải khớp chính xác; metric số thực phải lệch không quá `1e-6`. Nếu khác, dừng diễn giải cho tới khi tìm được nguyên nhân và tái lập được cùng kết quả.
4. Lưu summary CSV/JSON, per-video CSV, confusion matrix, log và SHA-256 đầu ra. Không đưa video, frame hay weights vào Git.

## 7. Giới hạn và báo cáo

- Ghi số video khả kiến thực sự được giữ sau áp dụng quyết định dữ liệu đóng băng; số này có thể khác 38 video val. Test là split theo video nhưng ADR-0003 không bảo đảm loại trừ cảnh/nền trùng giữa các split.
- Báo riêng kết quả trên test với kết quả val; không gộp hai split. Ghi PASS/FAIL theo chỉ tiêu ADR-0005 và các giới hạn dữ liệu/nhãn; không điều chỉnh luật sau khi xem test.
- Nếu phát hiện lỗi dữ liệu hoặc evaluator sau khi mở test, giữ nguyên kết quả và log đã có, ghi rõ lỗi; mọi lần chạy sửa lỗi là phân tích thăm dò cho tới khi có giao thức/ADR mới và một tập đánh giá độc lập.

## 8. Đính chính trước khi mở test (30/11/2026)

- Bản merge ở PR #168 ghi số video test qua review là 33 `OK`/8 `SAI_NHAN`/2 `KHONG_RO`, tối đa 35/43. Số này do Quang đưa trong review PR #168, đếm theo cột `split` của `review_assignment_w3.csv`; cột đó thuộc bản chia W2, không phải `video_split_v1.csv`. Đếm đúng theo `video_id` của split v1: 19/10/2/12 chưa review, giữ 32/43.
- Đính chính chỉ sửa **dữ kiện**, không đổi luật: luật vẫn là hàm `stage_decide` của exporter W3. Chưa có mô hình nào chạy trên test khi sửa.


## 9. Cách thực thi (bổ sung trước khi mở test, 29/11/2026)

Phần này ghi các chi tiết mà mục 1–6 chưa nói rõ; không đổi metric, ngưỡng hay luật nào ở trên.

- **Mô hình:** sau khi áp luật ADR-0011 mục 4 trên val, chạy `scripts/experiments/w10_test_model_choice.py` để ghi `data/manifests/test_model_choice.json` (tên mô hình, seed, SHA-256 weights, SHA-256 tệp quyết định) và **commit trước khi mở test**. Notebook run 24 chỉ nhận `best.pt` có đúng SHA-256 đó.
- **Dữ liệu:** 32 video `include=True` của `data/manifests/test_manifest_v1.csv`. SHA-256 của `.mp4` và `_LABELS.mat` phải khớp `results/W02/kaggle_run_01/checksum_verification.csv`; số frame giải mã phải bằng `frames_decoded` của annotation audit W2; nhãn offset0, số mục nhãn ≥ số frame.
- **Thử logic:** notebook chạy cùng script trên 2 video **val** trước (`--split val`). Lỗi thì dừng, test chưa mở. Script từ chối `--max-videos` với test và từ chối chạy lại khi thư mục `w10_test` đã có.
- **Ảnh detection:** frame 0, 10, 20, … giải mã từ `.mp4` (ADR-0004 mục 4, giống phần muc ảnh của W8–W9 trên val); không dùng ảnh JPEG. Vì vậy mAP test không so trực tiếp được với mAP val của run 13 (ảnh JPEG); so với val e1pipe của W9 thì cùng cách lấy ảnh.
- **Lượt (b):** `predict` conf 0,001, NMS IoU 0,5 cùng lớp, imgsz 640, `max_det` 300 (mặc định Ultralytics), chỉ trên frame stride 10.
- **Thứ tự khi hòa confidence:** sắp xếp ổn định theo thứ tự video (`video_id`), frame và thứ tự đầu ra của mô hình. Ultralytics dùng `argsort` không ổn định; trên dữ liệu tổng hợp không hòa, AP của bộ đánh giá bằng `ap_per_class` của Ultralytics 8.4.183 (test `tests/test_w10_test_metrics.py`).
- **Lát cắt cỡ hộp:** dự đoán không khớp GT nào là FP ở mọi lát cắt; dự đoán khớp GT ngoài lát cắt bị bỏ qua (mục 2).
- **Bootstrap:** 10.000 lần cho mAP@0.5, mAP@0.5:0.95, AP@0.5 từng lớp, P/R/F1 Drone tại 0,25, pooled track recall, ID switch/1.000 frame GT, event recall R0/R1, cảnh báo sai/giờ R0/R1 trên video không Drone, mức giảm cảnh báo sai R1 so với R0. Lát cắt theo cỡ hộp, theo video và độ trễ cảnh báo chỉ báo giá trị điểm.
- **Kiểm chéo trong bộ đánh giá:** số TP/FP/GT tại conf 0,25 phải bằng `w7_postproc.det_metrics` từng lớp, nếu khác thì dừng.
- **Tái lập:** Claude chạy lại `scripts/experiments/w10_test_metrics.py --check <test_metrics.json của Kaggle>` trên thư mục bằng chứng tải về; mọi giá trị phải khớp (số nguyên bằng nhau, số thực lệch ≤ 1e-6).
- **neg_eval:** 21 video test không Drone được giữ (Airplane 9, Helicopter 8, Bird 4) là nguồn `svanstrom_test`; thời lượng tính từ số frame và fps.
