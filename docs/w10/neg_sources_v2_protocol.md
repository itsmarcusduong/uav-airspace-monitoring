# Nguồn âm tính bổ sung W10: Wikimedia Commons v2 và AirBirds (viết trước khi lập danh sách và trước khi tải)

ADR-0018. Viết 29/11/2026, trước khi có danh sách Commons v2, trước khi có link tải AirBirds và trước khi chạy detector trên hai nguồn này. Không sửa sau khi đã xem danh sách hay kết quả detector; sai lệch (nếu có) ghi ở mục 6.

## 1. Vì sao thêm nguồn
- Mục tiêu `neg_eval` ≥ 120 phút (ADR-0011 mục 2). Đã có: FBD-SV 19,13 phút, val Svanström không Drone 3,7 phút; test không Drone cộng ở W10; Commons v1 chờ gộp.
- Pixabay và Pexels: Terms of Service cấm thu thập tự động cho học máy và sao chép có hệ thống nếu chưa được phép (`data/manifests/license_evidence/pixabay_pexels_terms_2026-11-29.md`). Quang đã gửi email xin phép Pixabay ngày 29/11. **Không dùng** cho tới khi có văn bản cho phép; nếu có thì viết phụ lục riêng.

## 2. Wikimedia Commons v2
- Giao thức sàng lọc, khóa tác giả, gộp và chia split **giữ nguyên** `docs/w9/neg_screening_protocol.md` (mục 1–3).
- Khác v1:
  - category cha: `CATEGORIES_V2` trong `scripts/dataset/commons_manifest.py` (chim bay, đàn chim, chim, mòng biển, máy bay, máy bay cất/hạ cánh, máy bay dân dụng, trực thăng, mây, bầu trời);
  - thêm subcategory **một cấp**; bỏ subcategory có tên gợi ý drone, quay từ trên không, cảnh chỉnh sửa, mô hình/đồ chơi, trong nhà, sở thú (`SUBCAT_EXCLUDE`);
  - bỏ mọi tệp đã có trong `neg_commons_candidates.csv` (v1);
  - trần **330 phút** ứng viên, chọn tất định theo SHA-256 của tên tệp (khoảng 4–5 giờ sàng lọc mỗi người), không dùng nội dung hay kết quả detector.
- Lệnh (máy có Internet):
  ```
  python scripts/dataset/commons_manifest.py --v2 --exclude data/manifests/neg_commons_candidates.csv \
      --out data/manifests/neg_commons_v2_candidates.csv
  ```
- Gộp: `--finalize` như v1, ra `neg_commons_v2.csv`. Commons v1 và v2 báo chung nguồn `wikimedia_commons`, nhưng ghi rõ phiên bản. Một tác giả không được nằm ở hai split: nhóm tác giả v2 nào trùng (cùng khóa tác giả hoặc cùng người tải lên) với một nhóm đã chia ở `neg_commons_v1.csv` thì theo split của v1; các nhóm còn lại chia theo luật 25% thời lượng trên phần v2 (`--finalize ... --prior data/manifests/neg_commons_v1.csv`, cài ở W10 trước khi gộp v2).

## 3. AirBirds (Sun và cộng sự, ACCV 2022)
**Nguồn và giấy phép** [WEB SOURCE, truy cập 29/11/2026]:
- Trang dataset `airbirdsdata.github.io`: 118.312 ảnh 1920×1080 từ mạng camera đặt dọc đường băng một sân bay thật, chụp 9/2020–8/2021; 409.967 hộp chim có nhãn; chim trung bình nhỏ hơn 10 px.
- Bài báo (arXiv 2304.11662): video gốc 25 fps; nhóm tác giả chọn các đoạn có chim rồi lấy 1 frame trên 5 frame liên tiếp, giữ thứ tự thời gian trong mỗi chuỗi → chuỗi tương đương **5 fps**.
- Giấy phép theo trang dataset: chỉ dùng cho nghiên cứu và giáo dục phi thương mại, CC BY-NC-SA 4.0. Đồ án phi thương mại, không phân phối lại dữ liệu → dùng được. Đối chiếu tệp LICENSE của repo trước khi tải; nếu khác thì dừng và ghi lại.
- Tải: Quang điền form 29/11; form chỉ dẫn người dùng ngoài Trung Quốc tải từ Hugging Face `huggingface.co/datasets/auniquesun/AirBirds` (không cần đăng ký thêm). Dataset card ghi license `cc-by-nc-sa-4.0` và "for non-commercial research and educational use only" (truy cập 29/11/2026).
- Tệp trên Hugging Face: `images0.zip`…`images9.zip` (11,7–21,7 GB mỗi tệp; tổng khoảng 176 GB gồm cả test), `labels0.zip`…`labels9.zip` (nhãn YOLO, một tệp mỗi ảnh, lớp 0 = chim, tệp rỗng = không có chim), hai cặp tệp test `*_test_D02_*`. Ghi commit/revision của repo Hugging Face vào manifest khi tải.

**Dùng thế nào:**
- **Chỉ `neg_eval`**, không vào `neg_train`. Lý do: ảnh có chim được gán nhãn; dùng làm ảnh nền nhãn rỗng sẽ dạy detector coi chim là nền, mâu thuẫn với lớp Bird của Svanström.
- Phần dùng: các phần có nhãn (images0–9), **theo thứ tự chỉ số tăng dần** (images0, images1, …) cho tới khi tổng `neg_eval` mọi nguồn đạt 120 phút hoặc hết ngân sách GPU/dung lượng; không chọn theo nội dung. Job Kaggle đọc ảnh trực tiếp trong zip (không giải nén toàn bộ), xử lý từng phần rồi xóa. Ước lượng thô: khoảng 10 nghìn ảnh mỗi phần, tức khoảng 33 phút ở 5 fps [INFERENCE: 118.312 ảnh / 12 phần].
- Chuỗi: tách theo camera và thời gian trong tên tệp; khoảng cách giữa hai ảnh liên tiếp lớn hơn 1 giây thì bắt đầu chuỗi mới. Quy tắc đọc tên tệp được viết vào script sau khi xem **cấu trúc thư mục và tên tệp**, trước khi chạy detector.
- Chuẩn hóa: cắt giữa 5:4, resize 640×512, **giữ 5 fps** (không nội suy frame). Thời lượng = số frame / 5.
- Pipeline: e1pipe cấu hình đã chọn ở W9 (luật C), ROI `center_hex`, R0/R1, **không đổi tham số** (ByteTrack-e1 `track_buffer` tính theo frame nên ở 5 fps tương đương thời gian dài hơn 6 lần; ghi là giới hạn, không chỉnh).
- Sàng lọc hai người, độc lập, trên mẫu: với mỗi chuỗi, xem ảnh đầu, giữa, cuối; `reject` cả chuỗi nếu thấy drone hay vật nghi UAV, hoặc ảnh hỏng. Chỉ giữ chuỗi cả hai người cùng `keep`. Tệp: `neg_airbirds_screen_quang.csv`, `neg_airbirds_screen_an.csv`.
- Báo riêng nguồn `airbirds` (ADR-0011 mục 7): cảnh báo sai/giờ, cận trên Poisson 95%, tỷ lệ frame có detection Drone; thêm số hộp chim có nhãn bị detector gọi là Drone (IoU ≥ 0,3), là phép đo hard negative trực tiếp.

### 3b. Cấu trúc tên tệp và quy tắc chuỗi (viết 29/11 sau khi xem tên tệp của `labels0.zip`, trước khi tải ảnh và trước khi chạy detector)
Xem bằng trình duyệt: danh sách tệp trong `labels0.zip` (revision Hugging Face `731763887c6966e467f98d3e6426438ece52988b`), không xem ảnh.
- 10.000 tệp nhãn: 8.501 tên dạng `D01_<YYYYMMDDhhmmss>_<số frame>` (camera D01, 9 video gốc khác nhau, số frame tính theo video 25 fps) và 1.499 tên chỉ có số (`0004879`), không rõ camera hay thời điểm. 862/10.000 tệp nhãn rỗng (ảnh không có chim).
- Khoảng cách số frame giữa hai ảnh liên tiếp cùng video: phổ biến nhất là 5 (đúng mô tả "1 trên 5 frame"), nhưng có nhiều khoảng lớn hơn vì nhóm tác giả chỉ giữ các đoạn có chim.
- Nếu tách chuỗi khi khoảng cách > 25 frame (1 giây): 2.477 chuỗi, trung vị 2 ảnh; chỉ 3.386/8.501 ảnh nằm trong chuỗi ≥ 10 ảnh (≥ 2 giây ở 5 fps).
**Quy tắc** [DECISION, áp dụng cho mọi phần images0–9]:
1. Chỉ dùng tệp tên dạng `Dxx_<thời điểm>_<frame>`; bỏ tệp chỉ có số (không xác định được thời gian).
2. Chuỗi = các ảnh cùng `Dxx_<thời điểm>`, sắp theo số frame; khoảng cách > 25 frame (1 giây) thì bắt đầu chuỗi mới.
3. Chỉ giữ chuỗi **≥ 10 ảnh** (2 giây ở 5 fps) cho số đo chính. Sửa theo review của An (#165): R1 **vẫn có thể** cảnh báo trên chuỗi ngắn. Ở 5 fps, `dwell_s` 0,3 giây = 2 frame và xác nhận cần 3/5 frame, nên chuỗi chỉ cần khoảng 3 ảnh là có thể sinh cảnh báo. Lý do giữ ngưỡng 10 ảnh là **tính đại diện**, không phải khả năng cảnh báo:
   - chuỗi vài ảnh chủ yếu là đoạn khởi tạo track, không giống giám sát liên tục;
   - 10 ảnh đủ chứa xác nhận (3/5) và thời gian ở trong ROI (2 frame), nhưng **không đảm bảo** quan sát được lúc cảnh báo kết thúc. Sửa theo An (#165): ở 5 fps, `end_timeout_s` 1 giây = 5 frame và engine chỉ đóng khi `f − last_in > 5`, tức cần 6 frame sau bằng chứng cuối. Cảnh báo còn mở ở cuối chuỗi được chốt tại cuối chuỗi (EOF), giống cuối video. Việc này không đổi **số** cảnh báo sai (mỗi chuỗi là một nguồn riêng, không nối cảnh báo giữa hai chuỗi), chỉ làm thời điểm kết thúc của một số cảnh báo bị cắt; báo thêm số cảnh báo bị chốt tại EOF.
   - Báo thêm **phân tích độ nhạy** với ngưỡng ≥ 3 ảnh (ngưỡng tối thiểu để R1 có thể cảnh báo ở 5 fps), chỉ để báo cáo, không thay số đo chính.
4. Trong một chuỗi, ảnh được đưa vào pipeline liên tiếp như video 5 fps; khoảng 6–25 frame bị coi như 5 frame (giới hạn, ghi trong báo cáo).
5. Thời lượng tính = số ảnh giữ lại / 5. Đây là thời lượng các đoạn **có chim** do nhóm tác giả chọn, không phải giám sát liên tục, nên tần suất cảnh báo sai của AirBirds là trường hợp bất lợi (nhiều chim). Báo riêng nguồn (ADR-0011 mục 7); dòng tổng thời lượng `neg_eval` ghi **hai số**: không gồm AirBirds và gồm AirBirds, để người đọc thấy phần 120 phút đến từ đâu.
6. Ước lượng thô [INFERENCE]: khoảng 3.400 ảnh hợp lệ mỗi phần, tức khoảng 11 phút; tải theo thứ tự images0, images1, … tới khi đủ khoảng 60 phút hoặc hết ngân sách (khoảng 6 phần, mỗi phần 12–22 GB, xử lý rồi xóa từng phần).

### 3c. Thực thi (viết 29/11 sau khi đọc mục lục zip, trước khi sàng lọc và trước khi chạy detector)
Đọc mục lục `images0.zip`…`images9.zip` (chỉ tên tệp, kích thước, vị trí; không xem nội dung ảnh) bằng HTTP Range trong trình duyệt, revision `7317638…` [WEB SOURCE, 29/11/2026]. Áp quy tắc 3b:

| Phần | GB | Tệp có tên thời gian | Chuỗi | Chuỗi ≥ 10 ảnh | Ảnh trong chuỗi ≥ 10 | Phút ở 5 fps | Chuỗi 3–9 ảnh |
|---|---|---|---|---|---|---|---|
| 0 | 13,3 | 8.501/10.000 | 2.477 | 162 | 3.386 | 11,3 | 680 |
| 1 | 13,7 | 10.000 | 1.979 | 226 | 5.493 | 18,3 | 632 |
| 2 | 13,3 | 10.000 | 2.236 | 246 | 5.338 | 17,8 | 620 |
| 3 | 12,1 | 10.000 | 2.219 | 231 | 6.032 | 20,1 | 487 |

(Phần 4–8 còn 803 chuỗi ≥ 10 ảnh; phần 9 không có tên thời gian nên không dùng được theo quy tắc 3b.1.) Phần 0 khớp số đã đếm trên `labels0.zip` ở mục 3b.

**Quyết định** [DECISION]:
1. **Phần 0–3** (theo thứ tự): 865 chuỗi chính, 74,2 phút trước sàng lọc. Mục tiêu khoảng 60 phút (3b.6) sau sàng lọc. Nếu sau sàng lọc còn dưới 60 phút thì thêm phần 4, không chọn chuỗi theo nội dung.
2. **Phân tích độ nhạy ≥ 3 ảnh** chỉ trên **phần 0**, với 200 chuỗi 3–9 ảnh đầu tiên theo `chain_id` (thứ tự tên, không theo nội dung), để giới hạn công sàng lọc. So sánh: phần 0 chuỗi ≥ 10 ảnh với phần 0 mọi chuỗi đã sàng lọc ≥ 3 ảnh. Chuỗi 3–9 ảnh không nằm trong 200 chuỗi này chưa được sàng lọc nên không dùng.
3. **Chỉ mục** do `scripts/dataset/airbirds_index.py index` tạo (chạy trên máy có Internet); chỉ chứa tên tệp, vị trí trong zip, CRC-32 và chuỗi. Không có ảnh, không có nhãn. Số chuỗi phải khớp bảng trên; nếu khác thì dừng.
4. **Sàng lọc** bằng `docs/w10/screening/sang_loc_airbirds_v1.html` (sinh bằng `airbirds_index.py screen-html`): trang đọc ba ảnh mẫu (đầu, giữa, cuối) trực tiếp từ Hugging Face bằng HTTP Range, giải nén trong trình duyệt, không lưu ảnh. Hai người làm độc lập, xuất `neg_airbirds_screen_quang.csv` và `neg_airbirds_screen_an.csv`. Gộp bằng `airbirds_index.py finalize`: chuỗi chính phải có quyết định trong cả hai tệp; chỉ giữ chuỗi cả hai `keep`.
5. **Đo** bằng job Kaggle run 23 (`scripts/kaggle/w10_neg_airbirds.py`): đọc từng ảnh bằng HTTP Range, kiểm CRC-32 với mục lục zip, chỉ giữ trong bộ nhớ (không ghi đĩa, không có trong Output). Cắt giữa 5:4 (1350×1080, cùng phép cắt của `w9_neg_fbdsv.VF`), resize 640×512 bicubic, đưa vào e1pipe C0 như video 5 fps. Mô hình: v1 `s20261030` và mô hình chọn cho test nếu khác v1.
6. **Báo cáo**: khối chính (phần 0–3, chuỗi ≥ 10 ảnh) và hai khối độ nhạy của phần 0; mỗi khối có số chuỗi, phút, R0/R1, cận trên Poisson 95%, số chuỗi có cảnh báo sai, số cảnh báo R1 còn mở lúc hết chuỗi (chốt tại EOF: `last_in ≥ n − 1 − timeout`), tỷ lệ frame có Drone ở conf ≥ 0,25, số hộp chim có nhãn (trong vùng cắt) bị gọi là Drone ở IoU ≥ 0,3.

### 3d. Thêm phần 4 (viết 01/12 sau khi gộp Commons, trước khi chạy detector trên AirBirds; Quang đồng ý 01/12)
- [DOCUMENT, đếm từ các manifest] `neg_eval` ngoài AirBirds sau khi gộp Commons v1+v2: FBD-SV 19,13 + val Svanström không Drone 3,7 + Commons 18,81 + test Svanström không Drone (21 video giữ) 3,66 = **45,3 phút**. Phần 0–3 AirBirds dù giữ 100% chỉ thêm 74,2 phút, tổng tối đa **119,5 < 120**. Theo mục 3 (tải theo thứ tự tới khi tổng đạt 120 phút), cần phần tiếp theo.
- [DECISION] Thêm **phần 4** (195 chuỗi chính, 7.811 ảnh, 26,0 phút trước sàng lọc), cùng quy tắc 3b, không thêm chuỗi ngắn (độ nhạy giữ ở phần 0). Sàng lọc là đợt riêng: trang `sang_loc_airbirds_v2.html` (chỉ phần 4), tệp `neg_airbirds_screen_<người>_v2.csv`, gộp ra `airbirds_keep_v2.csv`. Job đọc mọi `airbirds_keep_v*.csv`.
- Phần 5 chỉ thêm nếu sau sàng lọc phần 0–4 tổng `neg_eval` vẫn dưới 120 phút (cần AirBirds giữ ≥ 75% thời lượng phần 0–4); quyết định đó chỉ dựa trên thời lượng sau sàng lọc, trước khi chạy detector.
- Lý do và giới hạn khi báo cáo khối chính: phần 0–4 (không còn "phần 0–3" như mục 3c.6).

## 4. DVIDS (dự phòng)
- Chỉ dùng nếu sau Commons v2 và AirBirds tổng `neg_eval` vẫn dưới 120 phút. Khi đó viết phụ lục riêng (xử lý gói B-roll ghép nhiều cảnh, phù hiệu, câu miễn trừ của Bộ Quốc phòng Mỹ).

## 5. Rủi ro đã biết trước
- `neg_train` (từ Commons) chứa clip có chim với nhãn rỗng. Luật ADR-0011 mục 4 giữ nguyên; báo thêm AP lớp Bird trên val của v1 và `-hn` (chỉ báo cáo, không phải điều kiện chọn).
- AirBirds 5 fps và chim rất nhỏ sau khi resize: cảnh báo sai/giờ của nguồn này không so trực tiếp được với nguồn 30 fps.

## 6. Sai lệch so với giao thức
1. **29/11, lần chạy Commons v2 đầu tiên (Quang):** trần 330 phút bị cài sai. Vòng lặp chỉ dừng **sau** tệp làm vượt trần, nên một tệp dài 436,5 phút làm danh sách thành 81 tệp, 712,4 phút (tổng trước trần 313 tệp, 3747,9 phút).
   - Sửa trước khi bất kỳ ai sàng lọc và trước khi chạy detector: trần cứng, tổng ≤ 330 phút; xét tệp theo thứ tự SHA-256 của tên tệp, tệp làm vượt trần thì bỏ qua và xét tệp tiếp theo. Quy tắc vẫn chỉ dùng tên tệp và thời lượng, không dùng nội dung.
   - Điều đã thấy trước khi sửa: chỉ số lượng, thời lượng, phân bố theo category và tên 5 tệp dài nhất; không xem video.
   - Danh sách trước trần được lưu thêm (`neg_commons_v2_candidates_uncapped.csv`) để truy vết. Danh sách 81 tệp của lần chạy lỗi bị bỏ; Quang xóa ba tệp đó và chạy lại.
2. **30/11, run 21 lần đầu (Actions):** `upload.wikimedia.org` trả HTTP 429 cho Kaggle ("Too many requests … use a less disruptive approach"), thử lại 5 lần vẫn bị chặn, job dừng ở bước tải trước khi chạy detector.
   - Cách xử lý (chỉ đổi đường tải, không đổi danh sách hay luật): Quang tải 36 tệp gốc của `neg_commons_v1.csv` và `neg_commons_v2.csv` trên máy mình bằng `scripts/dataset/commons_download.py`, tuần tự, đợi theo Retry-After. Script kiểm SHA-1 từng tệp với cột `sha1` của Commons.
   - Tệp được đưa lên dataset Kaggle **Private** `e1-commons-neg`, kèm `COMMONS_LOCAL_INDEX.csv` (giấy phép, tác giả từng tệp).
   - Job đọc tệp bằng `--local-dir` và kiểm lại SHA-1. Nội dung tệp vì vậy giống hệt tệp tải trực tiếp từ Commons.
3. **02/12, sau run 23 (AirBirds):** 97,7% frame có detection Drone conf ≥ 0,25, nhưng chỉ 1/134.006 hộp chim có nhãn bị gọi là Drone.
   - Chẩn đoán run 23b (thăm dò, 60 chuỗi, chỉ ghi toạ độ hộp): 251/274 hộp Drone conf ≥ 0,25 nằm ở góc trên-trái ảnh gốc (x 285–540, y 0–65). Mở một ảnh trên Hugging Face thì thấy đúng vị trí đó là **chữ OSD của camera** in chìm trên ảnh ("2021-02-01 09:05:57 摄像头2"). Detector gọi dòng chữ này là Drone.
   - Chữ OSD là phần do camera ghi thêm, không phải vật trong vùng trời. Vì tâm hộp nằm ngoài ROI `center_hex` (y < 0,10), nó không tạo cảnh báo, nhưng làm sai chỉ số "tỷ lệ frame có Drone".
   - Xử lý (sau khi đã xem kết quả, nên là **sai lệch**): chạy lại run 23 với `--mask-osd 0,0,620,80`. Vùng chữ trên ảnh gốc được tô bằng hàng pixel ngay dưới (bầu trời) trước khi cắt 5:4. Vùng này chiếm 2,4% ảnh gốc; chim có nhãn trong vùng vẫn được đếm trong mẫu số.
   - Báo cáo **cả hai** lần đo: run 23 (đúng giao thức) và run 23c (xoá OSD, sai lệch 6.3). Không đổi danh sách chuỗi, mô hình, ngưỡng hay luật cảnh báo. Thêm hai chỉ số thăm dò: tỷ lệ frame có Drone với tâm hộp trong ROI, và số hộp Drone chứa tâm một hộp chim có nhãn (vì chim < 10 px nên IoU với hộp detection thường < 0,3 dù là cùng một con chim).

