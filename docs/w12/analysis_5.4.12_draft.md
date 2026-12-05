# Phân tích ablation W12 — nháp mục 5.4.12

**Trạng thái:** Bản nháp tạm thời sau run 28 (validation Svanström) và run 29a (validation UAVDB). Theo luật B.4, U0 được giữ và run 29b trên test UAVDB không được chạy; kết luận này không thay đổi cấu hình hệ thống cuối.

## 1. Phân tích kết quả run 28

### 1.1. Phạm vi và cổng tái lập

Run 28 so sánh hệ thống cuối B0 với từng biến thể một yếu tố trên 38 video validation Svanström: 17 Drone, 9 Airplane, 9 Helicopter và 3 Bird. B0 dùng weights v1 s20261030, C0 (PyTorch fp32, conf 0,1, NMS cùng lớp IoU 0,5, imgsz 640), ByteTrack-e1, ROI `center_hex` và luật R1. P0 đổi NMS cùng lớp sang IoU 0,7; P1 dùng NMS không xét lớp IoU 0,5; T1 đổi tracker sang BoT-SORT-e1; A0 so sánh R0 với R1 trên cùng track của B0.

Cổng B0 khớp run 17: 11.474/11.474 dòng track và 25/25 sự kiện R1 trùng. Toàn bộ bốn nhánh B0/P0/P1/T1 hoàn thành. Chênh lệch được tính theo biến thể trừ B0; khoảng tin cậy 95% dùng bootstrap ghép cặp theo video, phân tầng theo lớp video, 10.000 lần lặp, seed 20261206. Theo luật đăng ký trước, CI không chứa 0 được xem là khác có ý nghĩa; riêng mAP@0,5:0,95 một seed có |Δ| < 0,01 vẫn được xếp hòa.

| Cấu hình | AP@0,5 Drone | P Drone @0,25 | R Drone @0,25 | Track recall | ID switch / 1.000 frame GT |
|---|---:|---:|---:|---:|---:|
| B0 | 0,815 | 0,867 | 0,872 | 0,838 | 1,98 |
| P0 — NMS cùng lớp IoU 0,7 | 0,804 | 0,752 | 0,872 | 0,842 | 18,01 |
| P1 — NMS không xét lớp IoU 0,5 | 0,812 | 0,875 | 0,872 | 0,838 | 1,12 |
| T1 — BoT-SORT-e1 | 0,815 | 0,867 | 0,872 | 0,836 | 1,90 |

### 1.2. Hậu xử lý detector và tracker

P0 làm AP@0,5 Drone giảm 0,011 (CI 95% [−0,018; −0,002]), precision Drone giảm 0,115 [−0,146; −0,081], và ID switch tăng 16,03 [6,43; 28,68] trên 1.000 frame GT; cả ba thay đổi đều có ý nghĩa theo luật đã đăng ký. Recall Drone không đổi (0,872). AP@0,5 Airplane cũng giảm 0,035 [−0,077; −0,002]. mAP@0,5 tổng thể không khác có ý nghĩa. mAP@0,5:0,95 tăng 0,0094 [0,0035; 0,0162], nhưng theo ngưỡng hòa 0,01 đặt trước, kết quả này được xếp hòa chứ không xem là cải thiện thực tiễn. Tổng thể, run này ủng hộ lựa chọn NMS IoU 0,5 thay vì 0,7 trong cấu hình đã khóa; không dùng kết quả để thay đổi hệ thống sau đánh giá.

Với P1, không chỉ số nào được xác định là khác có ý nghĩa so với B0. Ví dụ, ID switch có điểm ước lượng thấp hơn 0,86/1.000 frame, nhưng CI [−1,90; 0,00] không xác nhận khác biệt; AP@0,5 Drone giảm 0,0029, CI [−0,0075; 0,0024]. Do đó không kết luận NMS không xét lớp cải thiện hay làm giảm chất lượng. T1 cũng không cho thấy khác biệt có ý nghĩa: ID switch giảm 0,09/1.000 frame, CI [−0,60; 0,36], và track recall giảm 0,0021, CI [−0,0051; 0,0005]. Sự không có ý nghĩa thống kê trong mẫu này không chứng minh hai cấu hình tương đương trên mọi dữ liệu.

### 1.3. Luật cảnh báo R0 và R1

Trên cùng track B0, event recall của R0 và R1 đều là 1,00. R0 có 114,6 cảnh báo sai/giờ trên video không Drone, còn R1 có 0 trong phần validation này. Bootstrap ước lượng số cảnh báo sai tăng thêm khi dùng R0 là 114,6/giờ (CI 95% [32,5; 214,1]), khác có ý nghĩa theo tiêu chí đặt trước. Kết quả cho thấy R1 giảm cảnh báo sai trên mẫu validation được đo mà không giảm event recall trong mẫu đó; không nên hiểu điểm 0 cảnh báo/giờ là bảo đảm cho điều kiện triển khai khác.

Các phép đo cảnh báo sai tính theo giờ có CI rộng. Vì vậy, báo cáo cả ước lượng và khoảng tin cậy, không chỉ nêu phần trăm giảm hay khái quát thành mức cảnh báo sai kỳ vọng ngoài tập này. Số seed/-hn W10 dùng cách đánh giá khác run 28 nên chỉ dẫn nguồn riêng, không đặt chung cột với B0. Runtime W9 và imgsz huấn luyện W4 cũng được ghi riêng theo kế hoạch; W4 dùng mô hình khác nên không so sánh trực tiếp với B0.

### 1.4. Chọn cấu hình suy luận trên UAVDB

Run 29a so sánh U0 (imgsz 640), U1 (imgsz 1280) và U2 (chia ô 640×640) trên 2.720 ảnh thuộc bốn nhóm camera của split val UAVDB. U0 đạt AP@0,5 Drone 0,000096, thông lượng 92,07 ảnh/s và p95 11,69 ms. U1 đạt AP 0,00878, thông lượng 49,42 ảnh/s và p95 28,11 ms; mức tăng AP so với U0 là 0,008684, nhỏ hơn ngưỡng 0,01 nên được xếp hòa theo luật B.4 và giữ U0. U2 đạt AP 0,03252 và recall không xét lớp tại conf 0,25 là 0,566, nhưng thông lượng chỉ 7,07 ảnh/s, thấp hơn ngưỡng NFR1 15 ảnh/s; vì vậy U2 bị loại dù p95 252,92 ms đạt ngưỡng 500 ms. Chỉ số recall không xét lớp là chỉ số phụ chẩn đoán, không dùng để chọn cấu hình.

Để thăm dò chênh lệch giữa phát hiện vật thể và phân lớp, U2 có recall Drone 0,117 trong khi recall không xét lớp là 0,566 tại conf 0,25. Đây chỉ là đối chiếu mô tả giữa hai chỉ số; không phải kết luận về cơ chế gây lỗi phân lớp hay bằng chứng nhân quả.

Do luật chọn giữ U0, không chạy run 29b và không dùng split test UAVDB để đánh giá hay điều chỉnh. Bốn nhóm camera val (`d1c1`, `d2c3`, `d3c2`, `d4c4`) không trùng năm nhóm camera test (`d1c3`, `d2c0`, `d3c4`, `d4c0`, `d4c6`). Vì không có đánh giá test W12 trên UAVDB, kết quả này chỉ mô tả chọn cấu hình trên val; nó không phải ước lượng hiệu năng test hay bằng chứng U1/U2 cải thiện hệ thống chính. U0/C0 vẫn là đường mặc định đã khóa.

## 2. Bản nháp đề xuất cho luận văn

### 5.4.12. Phân tích ablation các thành phần của hệ thống

Để khảo sát mức đóng góp của một số thành phần, nghiên cứu thực hiện ablation một yếu tố trên 38 video validation Svanström. Mốc B0 là cấu hình cuối đã khóa. Các biến thể lần lượt thay đổi ngưỡng IoU của NMS cùng lớp (P0), dùng NMS không xét lớp (P1), hoặc thay ByteTrack-e1 bằng BoT-SORT-e1 (T1). Biến thể A0 so sánh hai luật cảnh báo R0 và R1 trên cùng kết quả tracking. Các so sánh dùng bootstrap ghép cặp theo video, phân tầng theo lớp, với 10.000 lần lặp và seed 20261206.

Trước khi phân tích biến thể, B0 vượt cổng tái lập khi khớp 11.474/11.474 dòng track và 25/25 sự kiện R1 với run 17. Với P0 (NMS IoU 0,7), AP@0,5 Drone giảm 0,011, precision Drone giảm 0,115 và ID switch tăng 16,03 trên 1.000 frame GT; các CI 95% tương ứng đều không chứa 0. Recall Drone không thay đổi. mAP@0,5 tổng thể không khác có ý nghĩa; mAP@0,5:0,95 tăng 0,0094 nhưng vẫn nằm trong ngưỡng hòa 0,01 đã định trước. Kết quả này phù hợp với lựa chọn NMS IoU 0,5 của cấu hình cuối trong phạm vi validation được khảo sát.

P1 và T1 không cho thấy khác biệt có ý nghĩa theo các chỉ số đã đăng ký. Các điểm ước lượng về AP, recall tracking và ID switch có dao động, nhưng CI không xác nhận cải thiện hoặc suy giảm; vì vậy không xem đây là bằng chứng hai phương án tương đương. Với luật cảnh báo, R0 và R1 đều đạt event recall 1,00 trên mẫu này; số cảnh báo sai ước lượng là 114,6/giờ với R0 và 0 với R1. Mức tăng khi dùng R0 có CI 95% [32,5; 214,1] cảnh báo/giờ. Khoảng tin cậy rộng và phạm vi video không Drone của validation giới hạn khả năng khái quát hóa chỉ số này.

Đối với UAVDB, run 29a trên 2.720 ảnh validation cho thấy U1 (imgsz 1280) tăng AP@0,5 Drone 0,008684 so với U0 (imgsz 640), thấp hơn ngưỡng 0,01 nên được xếp hòa và giữ U0 theo luật đăng ký trước. U2 (chia ô 640×640) đạt AP 0,03252, recall Drone 0,117 và recall không xét lớp 0,566 tại conf 0,25, nhưng chỉ đạt 7,07 ảnh/s, không đáp ứng NFR1 tối thiểu 15 ảnh/s nên bị loại. Chênh lệch giữa hai chỉ số recall của U2 chỉ là quan sát thăm dò, không đủ để kết luận về cơ chế gây lỗi phân lớp. Vì U0 được chọn, không chạy đánh giá test UAVDB; các số này chỉ là kết quả chọn trên validation, không phải kết quả test. Danh sách nhóm camera val và test không giao nhau. U1/U2 không được áp dụng vào hệ thống chính.

**Nguồn đối chiếu:** `docs/w12/W12_PLAN.md` mục A và B; `results/W12/kaggle_run_28/README.md`; `results/W12/ablation/ablation_summary.json`; `results/W12/ablation/ablation.csv`; `results/W12/kaggle_run_29a/README.md`; `results/W12/uavdb/uavdb_selection.json`; các `ood_metrics.json` của U0/U1/U2 trong `results/W12/kaggle_run_29a/w12_uavdb_val/`.
