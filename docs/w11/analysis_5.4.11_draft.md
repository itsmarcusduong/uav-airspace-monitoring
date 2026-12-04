# Phân tích độ bền và OOD — nháp mục 5.4.11

**Trạng thái:** Bản nháp dựa trên evidence run 25, 26, 27c (Anti-UAV300) và 27d (UAVDB). Cả hai nguồn OOD đã có kết quả; run 27 và 27b thất bại trước khi tạo số Anti-UAV300.

**Phạm vi diễn giải:** Run 25 đánh giá các biến đổi tổng hợp trên cùng 32 video test đã khóa. Đây là kết quả độ bền với các phép biến đổi đã định trước, không đại diện cho mọi điều kiện camera thực tế và không được dùng để chọn mô hình, ngưỡng, ROI, tracker hay luật cảnh báo.

## 1. Phân tích kết quả

### 1.1. Cổng tái lập và chỉ số tổng quát

Run 25 có 32 video, 10.027 frame và 1.018 ảnh stride-10 trong lượt tính AP. Bộ `clean` khớp `point` của run 24, không có khác biệt trong cổng đối chiếu. So sánh từng biến đổi với `clean` dùng bootstrap ghép cặp theo video, phân tầng theo lớp video, 10.000 lần, seed 20261129; Δ được tính bằng biến đổi trừ `clean`.

Ở `clean`, AP@0,5 Drone là 0,867 và recall Drone tại confidence 0,25 là 0,923. Cả 10 biến đổi đều làm giảm AP@0,5 Drone có ý nghĩa theo tiêu chí đã đăng ký trước (toàn bộ CI 95% của Δ nằm dưới 0). Bảng sau báo điểm AP, Δ và CI ghép cặp; recall Drone được báo để thể hiện mức thay đổi ở operating point, không phải một tiêu chí đạt/không đạt.

| Biến đổi | AP@0,5 Drone | Δ so với clean (CI 95%) | Recall Drone @0,25 |
|---|---:|---:|---:|
| Clean | 0,867 | — | 0,923 |
| Giảm độ phân giải ×0,5 | 0,699 | −0,168 [−0,266; −0,061] | 0,796 |
| Giảm độ phân giải ×0,25 | 0,214 | −0,652 [−0,787; −0,442] | 0,284 |
| Làm tối ×0,5 | 0,472 | −0,394 [−0,601; −0,172] | 0,453 |
| Làm tối ×0,25 | 0,121 | −0,746 [−0,854; −0,618] | 0,027 |
| Gaussian blur σ=1 | 0,686 | −0,181 [−0,292; −0,069] | 0,769 |
| Gaussian blur σ=2 | 0,276 | −0,591 [−0,718; −0,390] | 0,376 |
| Gaussian noise σ=5 | 0,681 | −0,185 [−0,291; −0,082] | 0,642 |
| Gaussian noise σ=15 | 0,212 | −0,655 [−0,775; −0,516] | 0,234 |
| JPEG quality 50 | 0,809 | −0,058 [−0,110; −0,004] | 0,885 |
| JPEG quality 20 | 0,576 | −0,291 [−0,416; −0,141] | 0,574 |

Mức giảm rõ nhất ở AP@0,5 Drone là làm tối ×0,25; giảm độ phân giải ×0,25 và nhiễu σ=15 cũng làm AP giảm mạnh. JPEG quality 50 có mức giảm nhỏ nhất, nhưng CI vẫn cho thấy suy giảm theo tiêu chí đặt trước. Do đó, không nên mô tả JPEG quality 50 là “không ảnh hưởng”.

### 1.2. Khác biệt giữa các lớp

AP@0,5 theo lớp cho thấy ảnh hưởng không chỉ giới hạn ở Drone. Bảng dưới chọn các mức mạnh để minh họa; các giá trị là điểm ước lượng, còn CI đầy đủ theo từng chỉ số nằm trong `results/W11/robustness/robustness.csv`.

| Lớp | Clean | Giảm độ phân giải ×0,25 | Làm tối ×0,25 | Blur σ=2 | Noise σ=15 | JPEG quality 20 |
|---|---:|---:|---:|---:|---:|---:|
| Airplane | 0,822 | 0,402 | 0,609 | 0,396 | 0,165 | 0,574 |
| Bird | 0,738 | 0,156 | 0,564 | 0,252 | 0,000 | 0,472 |
| Drone | 0,867 | 0,214 | 0,121 | 0,276 | 0,212 | 0,576 |
| Helicopter | 0,946 | 0,770 | 0,718 | 0,781 | 0,297 | 0,853 |

Nhiễu σ=15 làm giảm AP của cả bốn lớp; AP Bird gần 0 trong phép thử này. Với giảm độ phân giải ×0,25, Bird và Drone giảm nhiều hơn Helicopter. Tuy vậy, đây là so sánh trên tập test và các phép biến đổi cụ thể đã định trước; không suy ra nguyên nhân vật lý hoặc thứ tự độ bền tổng quát giữa các lớp.

### 1.3. Phân tích thăm dò theo kích thước hộp

Để mô tả thêm độ nhạy theo cỡ vật thể, AP@0,5 Drone được tính riêng theo các bin kích thước hộp GT của giao thức test (small: diện tích < 32² px; medium: 32² ≤ diện tích < 96² px; large: diện tích ≥ 96² px) trên ảnh stride-10. Đây là phân tích thăm dò, không có CI bootstrap riêng và không phải chỉ số đăng ký trước của mục C. Trong các ảnh được lấy mẫu có 190 hộp Drone small, 148 hộp medium và không có hộp Drone large.

| Điều kiện | Hộp small | Hộp medium | Hộp large |
|---|---:|---:|---:|
| Clean | 0,772 | 0,822 | N/A |
| Giảm độ phân giải ×0,5 | 0,512 | 0,698 | N/A |
| Giảm độ phân giải ×0,25 | 0,059 | 0,285 | N/A |
| Làm tối ×0,5 | 0,343 | 0,505 | N/A |
| Làm tối ×0,25 | 0,131 | 0,064 | N/A |
| Gaussian blur σ=1 | 0,494 | 0,709 | N/A |
| Gaussian blur σ=2 | 0,080 | 0,348 | N/A |
| Gaussian noise σ=5 | 0,628 | 0,586 | N/A |
| Gaussian noise σ=15 | 0,101 | 0,205 | N/A |
| JPEG quality 50 | 0,692 | 0,768 | N/A |
| JPEG quality 20 | 0,382 | 0,591 | N/A |

Hộp small có AP thấp hơn medium trong phần lớn điều kiện. Hai ngoại lệ là làm tối ×0,25 (AP medium 0,064 thấp hơn small 0,131) và noise σ=5 (AP small 0,628 cao hơn medium 0,586). Với blur σ=2, AP small là 0,080 (giá trị gốc 0,0805), thấp hơn medium 0,348. Không có GT Drone large trong các ảnh lấy mẫu, nên không thể kết luận về cỡ large. Các kết quả này chỉ mô tả phân nhóm theo GT, không chứng minh cỡ hộp là nguyên nhân độc lập của suy giảm.

### 1.4. Khác biệt giữa các video

Phân tích dưới đây chỉ xét 11 video lớp Drone, dùng AP@0,5 Drone theo từng video trong `metrics/test_per_video.csv`. Không có CI theo video cho bảng này; số video giảm và khoảng Δ chỉ mang tính mô tả.

| Biến đổi | Số video có AP thấp hơn clean | Trung vị Δ AP/video | Khoảng Δ AP/video |
|---|---:|---:|---:|
| Giảm độ phân giải ×0,5 | 6/11 | −0,006 | [−0,355; 0,044] |
| Giảm độ phân giải ×0,25 | 10/11 | −0,589 | [−0,920; 0,012] |
| Làm tối ×0,5 | 9/11 | −0,498 | [−0,937; 0,030] |
| Làm tối ×0,25 | 11/11 | −0,857 | [−0,991; −0,298] |
| Gaussian blur σ=1 | 6/11 | −0,006 | [−0,520; 0,041] |
| Gaussian blur σ=2 | 10/11 | −0,391 | [−0,882; 0,020] |
| Gaussian noise σ=5 | 9/11 | −0,101 | [−0,531; 0,005] |
| Gaussian noise σ=15 | 11/11 | −0,487 | [−0,880; −0,073] |
| JPEG quality 50 | 7/11 | −0,002 | [−0,182; 0,044] |
| JPEG quality 20 | 10/11 | −0,106 | [−0,482; 0,067] |

Làm tối ×0,25 và noise σ=15 làm AP giảm ở cả 11 video Drone; các biến đổi còn lại có độ phân tán lớn hơn và một số video có AP không giảm. Điều này cho thấy điểm tổng hợp không mô tả đầy đủ khác biệt giữa clip. Không xếp hạng video hay chọn phương án dựa trên các kết quả thăm dò này.

### 1.5. Tracking, sự kiện và giới hạn diễn giải

Một số chỉ số giảm đáng kể cùng với detection ở các mức mạnh: track recall giảm từ 0,908 ở clean xuống 0,236 với noise σ=15; với làm tối ×0,25, recall sự kiện R0/R1 lần lượt là 0,182/0,091, so với 1,000/1,000 ở clean. Đây là mô tả trên test của pipeline đã khóa, không phải căn cứ điều chỉnh tracker hoặc luật cảnh báo.

Phần test không Drone chỉ có 3,66 phút. Theo kế hoạch W11, các số cảnh báo sai trên phần này chỉ được báo cáo, không dùng để kết luận về xu hướng cảnh báo sai hoặc khả năng triển khai. Các biến đổi tổng hợp cũng không mô phỏng đầy đủ chuyển động camera, điều kiện môi trường hay nén thực tế; kết quả không thay thế đánh giá ngoài phân phối.

### 1.6. Kết quả OOD và benchmark

Hai bộ OOD được đánh giá riêng, không gộp với tập test Svanström. Run 27 và 27b không tạo số Anti-UAV300 vì Google Drive chặn `gdown`; riêng run 27 còn thất bại trên UAVDB do cách bố trí ảnh/nhãn trong zip không khớp bộ đọc ban đầu (xem README run 27d). Dữ liệu Anti-UAV300 tải thủ công theo G4 được dùng làm đầu vào của run 27c. Run 27c chạy mã đã sửa trên tập con có manifest SHA-256. Theo G6, đúng 25 frame nhãn hỏng đã được liệt kê và loại khỏi đánh giá mà không sửa nhãn; 2 frame trong số đó thuộc các frame lấy mẫu. Mọi frame hỏng không có trong danh sách vẫn làm nguồn dữ liệu thất bại. Kết quả Anti-UAV300 gồm 8.545 frame được chấm, 7.986 hộp GT và 91 chuỗi: AP@0,5 Drone = 0,00517; recall Drone tại confidence 0,25 = 0,006136; recall không xét lớp = 0,217881. Trên 559 frame `exist=0`, có 445 frame chứa ít nhất một dự đoán Drone confidence ≥ 0,25 (79,6%); đây là số mô tả theo giao thức, không khẳng định mọi dự đoán đó là mục tiêu thật.

Run 27d cho UAVDB có 4.578 ảnh test, mỗi ảnh một UAV; cạnh hộp GT trung vị 22 px ở ảnh nguồn 1920 px. Các chỉ số đăng ký trước là AP@0,5 Drone = 0,000313; recall Drone tại confidence 0,25 = 0,003495; recall không xét lớp = 0,011796. Tính lại ngoài Kaggle trùng các số trong `ood_metrics.json`. Kiểm tra tọa độ trên ảnh mẫu không cho thấy sai lệch tọa độ tổng quát; tuy nhiên, đây chỉ là kiểm tra mẫu.

Các phân tích UAVDB sau đây là thăm dò sau khi xem chỉ số, không thay đổi luật: tâm của 1.770/4.578 hộp GT (38,7%) nằm trong một dự đoán confidence ≥ 0,25, nhưng chỉ 2,25% có IoU tốt nhất ≥ 0,5; IoU tốt nhất trung vị là 0,138 và tỷ lệ cạnh hộp dự đoán/GT trung vị là 2,59. Dự đoán phủ tâm thuộc nhiều lớp (818 Drone, 364 Bird, 304 Airplane, 284 Helicopter). Kết quả khác đáng kể theo camera: tỷ lệ phủ tâm là 83,3% ở d1c3, 83,5% ở d2c0 và 13,3% ở d4c0, nơi có 51% ảnh. Những quan sát này gợi ý đồng thời khác biệt quy ước hộp, phân loại nhầm và kích thước vật thể nhỏ sau khi thu ảnh về 640 px (cạnh trung vị xấp xỉ 7 px); chúng không định lượng riêng tác động nhân quả của từng yếu tố. Không dùng UAVDB để huấn luyện do điều kiện giấy phép CC BY-NC-SA 4.0.

Các phân tích Anti-UAV300 dưới đây cũng là thăm dò sau khi xem chỉ số, không thay đổi luật. Cạnh hộp GT trung vị là 122 px, khác đáng kể với UAVDB (22 px), nên không phù hợp giải thích kết quả Anti-UAV300 bằng vật thể rất nhỏ. IoU tốt nhất trung vị là 0,421 và 37,9% hộp GT đạt IoU ≥ 0,5. Ở confidence 0,25, 1.740/7.986 GT được khớp khi bỏ qua lớp; các lớp dự đoán tương ứng là Airplane 1.303, Helicopter 389 và Drone 48. Theo phép phủ tâm, 3.493/7.986 GT (43,7%) nằm trong ít nhất một dự đoán; lớp dự đoán có confidence cao nhất trong các hộp phủ tâm là Airplane 2.329, Helicopter 661 và Drone 503. Drone P@0,25 chỉ là 0,003428 trên 14.294 dự đoán Drone; cùng với 79,6% frame `exist=0` có dự đoán Drone, điều này gợi ý nhiều dự đoán Drone trên nền. Các quan sát này gợi ý rằng trên Anti-UAV300 mô hình định vị được một phần đối tượng nhưng thường gán nhầm Drone thành Airplane/Helicopter, đồng thời phát ra nhiều dự đoán Drone sai trên nền. Đây là giả thuyết diễn giải từ số thăm dò, không phải phân rã nhân quả; không so sánh trực tiếp các trị số giữa hai bộ dữ liệu có quy ước nhãn khác nhau.

Run 26 đạt cổng tái lập benchmark: 10.469/10.469 dòng track khớp run 24 và 14/14 sự kiện R1 trùng. FPS trung vị là 90,763 (min–max 89,288–91,689), p95 `total` trung vị 12,018 ms. Chạy ổn định 60,04 phút đạt với RSS ratio 1,0027 và không có lỗi. Đây là kết quả hiệu năng riêng của C0 trên test, không phải bằng chứng về độ bền hình ảnh hay OOD.

## 2. Bản nháp đề xuất cho luận văn

### 5.4.11. Độ bền của hệ thống trước suy giảm chất lượng hình ảnh

Để khảo sát ảnh hưởng của chất lượng hình ảnh đến hệ thống, nghiên cứu áp dụng các biến đổi tổng hợp đã xác định trước lên từng frame của 32 video trong tập test: giảm độ phân giải, làm tối, làm mờ Gaussian, thêm nhiễu Gaussian và nén JPEG; mỗi loại gồm hai mức. Mô hình, ngưỡng và cấu hình pipeline được giữ cố định theo feature freeze. Các biến đổi chỉ phục vụ đánh giá, không dùng để lựa chọn mô hình hoặc điều chỉnh tham số.

Trước khi so sánh, kết quả ở điều kiện `clean` được đối chiếu với run 24 và khớp hoàn toàn theo cổng đã đặt trước. Với mỗi biến đổi, độ chênh Δ được tính so với `clean`; khoảng tin cậy 95% được ước lượng bằng bootstrap ghép cặp theo video, phân tầng theo lớp video, 10.000 lần lặp. Kết quả cho thấy cả 10 biến đổi đều làm giảm AP@0,5 của lớp Drone có ý nghĩa theo tiêu chí đã đăng ký trước. AP@0,5 Drone giảm từ 0,867 ở `clean` xuống 0,809 với JPEG quality 50, 0,576 với JPEG quality 20, 0,276 với blur σ=2, 0,214 với giảm độ phân giải ×0,25 và 0,121 với làm tối ×0,25. Nhiễu Gaussian σ=15 cho AP@0,5 Drone 0,212. Với làm tối ×0,25, recall Drone tại confidence 0,25 giảm từ 0,923 xuống 0,027; với nhiễu σ=15, recall còn 0,234.

Suy giảm cũng xuất hiện ở các lớp khác. Đặc biệt, nhiễu σ=15 làm AP@0,5 của Bird gần 0; giảm độ phân giải ×0,25 làm AP của Bird và Drone giảm mạnh. Phân tích thăm dò theo kích thước hộp cho thấy các hộp Drone small thường có AP thấp hơn nhóm medium sau biến đổi, nhưng kết quả không đồng nhất giữa mọi phép biến đổi và không có hộp large để đánh giá. Theo từng video Drone, làm tối ×0,25 và nhiễu σ=15 làm AP giảm ở cả 11 video; những biến đổi khác có mức dao động giữa các video.

Các kết quả trên cho thấy chất lượng ảnh suy giảm có thể làm giảm đáng kể khả năng phát hiện và kéo theo suy giảm của một số chỉ số tracking/sự kiện. Tuy nhiên, đây là phép thử biến đổi tổng hợp trên tập test cố định, không đại diện toàn bộ điều kiện camera triển khai và không chứng minh quan hệ nhân quả cho từng đặc tính hình ảnh. Đánh giá OOD trên Anti-UAV300 và UAVDB đều cho thấy AP@0,5 Drone thấp, nhưng các phân tích thăm dò gợi ý những hạn chế khác nhau. Trên Anti-UAV300, cạnh GT trung vị 122 px, IoU tốt nhất trung vị 0,421 và 37,9% GT có IoU ≥ 0,5; 1.740/7.986 GT được khớp khi bỏ qua lớp, trong đó 1.303 bị gán Airplane, 389 Helicopter và 48 Drone. Chỉ 43,7% tâm GT được phủ bởi dự đoán; Drone P@0,25 là 0,0034 trên 14.294 dự đoán Drone, đồng thời 79,6% frame `exist=0` có dự đoán Drone. Những số thăm dò này gợi ý nhầm lớp và dự đoán Drone sai trên nền, không chứng minh quan hệ nhân quả. Trên UAVDB, các giả thuyết cần khảo sát là quy ước hộp và kích thước vật thể nhỏ. Hai nguồn dùng quy ước dữ liệu khác nhau nên không so sánh trực tiếp trị số. Trong W12 có thể đăng ký trước thử nghiệm suy luận theo ô hoặc tăng `imgsz` chỉ cho UAVDB, lựa chọn cấu hình trên validation của UAVDB; chỉ số phụ không xét lớp có thể đăng ký trước cho cả hai nguồn. Không dùng UAVDB để huấn luyện.

**Nguồn đối chiếu:** `results/W11/robustness/robustness_summary.json`, `results/W11/robustness/robustness.csv`, `results/W11/kaggle_run_25/w11_robust/`, `results/W11/benchmark/benchmark_summary.json`, `results/W11/kaggle_run_27c/w11_ood/antiuav300/ood_metrics.json`, `results/W11/ood/ood_explore_antiuav300.json`, `results/W11/kaggle_run_27d/w11_ood/uavdb/ood_metrics.json`, và `results/W11/ood/ood_explore_uavdb.json`. Các số cảnh báo sai trên phần test không Drone không được diễn giải do thời lượng chỉ 3,66 phút.
