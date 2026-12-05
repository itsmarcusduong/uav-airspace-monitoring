# Đối chiếu hai video demo dashboard (W13, #218)

Người đối chiếu: Lê Ngọc An. Ngày: 05/12/2026.

## Luật chọn (ghi trước khi chấm)

Áp dụng năm tiêu chí đã chốt từ 19:22 ngày 05/12/2026: (a) đủ bốn thao tác; (b) khớp số liệu; (c) dễ đọc ở 100% trên màn hình 1080p; (d) thời lượng 2–3 phút; (e) không vượt bằng chứng. Mỗi tiêu chí được chấm Đạt / Một phần / Không đạt và có bằng chứng kèm mốc thời gian.

Tiêu chí (a) và (e) là bắt buộc: bản nào Không đạt ở một trong hai tiêu chí thì không được làm demo chính. Trong các bản còn lại, bản có nhiều tiêu chí Đạt hơn được chọn; Một phần không tính là Đạt. Luật hòa được thêm lúc 22:00 ngày 05/12/2026, sau khi đã xem cả hai video nhưng trước khi chấm: nếu số tiêu chí Đạt bằng nhau, chọn bản thao tác tay làm demo chính và bản tự động làm bằng chứng tái lập được.

## Hai video

|  | Bản tự động (Quang, Playwright) | Bản thao tác tay (An) |
| --- | --- | --- |
| Link Drive | https://drive.google.com/file/d/1tHTCfA6-PRcaI_RfSSgD3Fj3srCj_oAS/view | Bản thao tác tay đã được An tải lên thư mục [demo/W13](https://drive.google.com/drive/folders/171NhYkf0eJPcKczEuq2iaEfFq8Bi04z6?usp=sharing); đây là link thư mục, không phải link trực tiếp tới tệp |
| SHA-256 | `bea8595681aa1899afdefe517e2b99937ea84c50fa0dbf8d32c6482eedffa7b2` | `b64ed506cc4dc572f62eb9aa625a893276d674deb5c700b0dcc555f471bf3e31` |
| Thời lượng, độ phân giải, codec | 110,8 giây; 1280×900; H.264 (`avc1`), 25 fps | 154,5 giây; 1280×720; H.264 (`avc1`), 30 fps |

Thông tin thời lượng, độ phân giải, codec và tốc độ khung hình lấy từ `ffprobe`; SHA-256 lấy từ tệp video. Video không đưa vào Git. Âm thanh không thuộc phạm vi đối chiếu.

Drive gốc của repo: [thư mục dự án](https://drive.google.com/drive/folders/1ccf3rkytd2IFg8R2QjGtja_UH78T6h4m?usp=sharing). An xác nhận các liên kết Drive được mở để mọi người có thể xem và bình luận.

## Chấm

| Tiêu chí | Bản tự động | Bằng chứng | Bản tay | Bằng chứng |
| --- | --- | --- | --- | --- |
| (a) Đủ bốn thao tác | Đạt | 00:20 mở nguồn và sự kiện R1 `V_DRONE_093`; 00:30 trạng thái đổi sang `confirmed`; 00:50 hai sự kiện `V_AIRPLANE_035` hiện `false_alarm`; 01:30 lọc theo nguồn và thấy lại trạng thái đã lưu. | Đạt | 00:10 phát `V_DRONE_093` với sự kiện R1; đến 00:20 trạng thái `confirmed`; 01:40 hai sự kiện `V_AIRPLANE_035` hiện `false_alarm`; 02:00 chuyển nguồn và thấy `confirmed`, 02:20 lọc lại `V_AIRPLANE_035` và thấy cả hai `false_alarm`. |
| (b) Khớp số liệu | Đạt | Các khẳng định trên phụ đề: 00:10 Run 24 đã khóa ở W11, YOLO11n + ByteTrack-e1, ROI `center_hex`, luật R1 trên test và chọn 4 video theo luật định trước — khớp `docs/w13/W13_W14_PLAN.md`, `results/W10/kaggle_run_24/README.md` và `results/W13/kaggle_run_30/w13_demo/demo_index.json`. 00:20 `V_DRONE_093` là video Drone có R1 dài nhất, track ID 1, lớp Drone — khớp `demo_index.json` và `demo_alerts.csv` (R1 từ frame 8 đến 328, 321 frame). 00:30 xác nhận được ghi là review cục bộ, chưa xác thực — đúng trạng thái hiển thị trong video. 00:40 detector gán lớp Drone cho máy bay ở track 8 và 9, tạo hai cảnh báo R1 — khớp `results/W10/kaggle_run_24/w10_test/tracks/tracker_bytetrack_e1/V_AIRPLANE_035.csv` (track 8: 46/47 frame lớp Drone; track 9: 33/35) và `demo_alerts.csv`. 00:50 hai review được hiển thị `false_alarm` — khớp thao tác trong video. 01:00 `V_AIRPLANE_020` có R0 false alert gần hết video nhưng không có R1 — khớp `demo_alerts.csv` (R0 frame 0–290/309; không có dòng R1). 01:10 `V_DRONE_054` có track recall thấp nhất trong 11 video Drone được chấm ở run 24 và vẫn có R1 — khớp `results/W10/kaggle_run_24/w10_test/metrics/test_per_video.csv`, `data/manifests/test_manifest_v1.csv` và `demo_index.json`. 01:30 lọc nguồn và thấy review `false_alarm` đã lưu; 01:40 xác nhận lại `V_DRONE_093`, tốc độ phát lại 2×; 01:50 nói overlay của 4 video ở Drive `demo/W13` — các trạng thái, tốc độ phát lại và số video đều khớp giao diện, `demo_index.json` và `results/W13/kaggle_run_30/README.md`. | Một phần | Không có lời nói hay phụ đề chứa số liệu để đối chiếu. Giao diện tại 00:20 hiển thị `V_DRONE_093`, sự kiện R1 frame 8–328 và `confirmed`; tại 01:40–02:20 hiển thị hai sự kiện của `V_AIRPLANE_035` ở frame 142–171 và 186–210 cùng trạng thái `false_alarm`. Các thông tin giao diện khớp `results/W13/kaggle_run_30/w13_demo/demo_index.json`, `demo_alerts.csv` và các tệp run 24 nêu ở cột bên trái. Theo luật, không có lời/phụ đề để chấm số liệu nên tiêu chí là Một phần. |
| (c) Dễ đọc | Đạt | 1280×900; ở 100%, chú thích, nút review, trạng thái và khung video đều đọc được; không thấy khung bị cắt. Khi chuyển nguồn, chú thích vẫn khớp nguồn đang chọn (00:40, 01:00, 01:10, 01:30). | Đạt | 1280×720; ở 100%, tên nguồn, sự kiện, trạng thái review và nút thao tác đọc được; khung video không bị cắt. Các lần đổi nguồn tại 00:10, 01:40, 02:00 và 02:20 hiển thị đúng nguồn; video không có phụ đề nên không có phụ đề bị lệch. |
| (d) Thời lượng | Một phần | 110,8 giây, thuộc khoảng 100–119 giây. | Đạt | 154,5 giây, thuộc khoảng 120–180 giây. |
| (e) Không vượt bằng chứng | Đạt | 00:00–01:50 giao diện ghi rõ đây là chế độ phát lại và không đo thời gian thực. Phụ đề 01:10 nêu track recall từ run 24; đây là số liệu run 24 có tệp nguồn, không nói video demo đo độ chính xác. 01:40, tốc độ 2× là tốc độ phát lại, không phải FPS hệ thống. Không thấy khẳng định hiệu năng thời gian thực. | Đạt | Trong toàn clip giao diện ghi rõ phát lại, không đo thời gian thực. Không có lời nói/phụ đề khẳng định hiệu năng, thời gian thực hay độ chính xác mô hình. |

## Kết luận theo luật

Demo chính: bản thao tác tay của An. Bằng chứng tái lập: bản tự động của Quang. Mỗi bản có 4 tiêu chí Đạt; cả hai đều Đạt ở hai tiêu chí bắt buộc (a) và (e). Theo luật hòa được chốt lúc 22:00 ngày 05/12/2026, chọn bản thao tác tay làm demo chính.

## Lỗi phát hiện (nếu có)

Không phát hiện câu sai trong phụ đề của bản tự động. Bản thao tác tay đã được tải lên thư mục Drive `demo/W13`; link ở bảng trỏ tới thư mục vì chưa có URL trực tiếp tới tệp. SHA-256 ở trên nhận diện tệp đã đối chiếu. Không đánh giá âm thanh.
