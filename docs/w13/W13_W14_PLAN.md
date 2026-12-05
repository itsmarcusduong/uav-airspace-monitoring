# W13–W14 (05–06/12/2026, ADR-0019): demo, hoàn thiện quyển, release v1.0

Mốc:
- Thang chấm cột E1: W13 "demo rehearsal + báo cáo", W14 "release cuối".
- Đề cương mục 10: tag bắt buộc ở W14.
- `docs/w10/W10_W14_PLAN.md` mục Tuan13, Tuan14.

Viết 05/12/2026, sau khi chốt W12 (PR #216). **Luật chọn video demo (mục A) được merge, và An duyệt, trước khi chạy job demo.** Hệ thống không đổi (`freeze_w11.json`).

## Issue và phân công
| Milestone | Việc | Phụ trách | Review |
|---|---|---|---|
| Tuan13 | #217 W13-01: job demo (Kaggle run 30), video demo có vẽ ROI và cảnh báo, media H.264 cho dashboard | Quang | An |
| Tuan13 | #218 W13-02: tập dượt demo trên dashboard với bundle cuối (chạy lại các ca E2E của W8), ghi biên bản | An | Quang |
| Tuan13 | #219 W13-03: nháp Chương VI (6.1 kết quả đạt được, 6.2 hạn chế, 6.3 hướng phát triển) và đọc soát Chương V | An | Quang |
| Tuan13 | #220 W13-04: báo cáo W13, v0.13 (ghép Chương VI, rà soát toàn quyển), Evidence/W13, README | Quang | An |
| Tuan14 | #221 W14-01: release `v1.0`, tag `w14`, README cuối, Evidence/W14, báo cáo W14, quyển v1.0 | Quang | An |
| Tuan14 | #222 W14-02: review cuối toàn quyển và release (đối chiếu số với Evidence, kiểm link), ghi biên bản | An | Quang |

## A. Video demo (Kaggle run 30)
**Nguồn.** Bằng chứng test run 24 trong repo (`results/W10/kaggle_run_24/w10_test`): track, detection, GT và meta của hệ thống cuối trên 32 video test. Job **không suy luận lại**. Cảnh báo được tính lại bằng `scripts/alert/alert_engine.py` với `configs/roi_w6.yaml` và `configs/alert_e1.yaml` (ROI `center_hex`, điểm tâm hộp). Vẽ hình bằng cùng hàm của job demo W6 (`scripts/kaggle/w6_alert_demo.py`, hàm `render`).

**Luật chọn video.** Luật dựa trên luật W6 (ADR-0009, run 15), áp lên run 24, mỗi luật chọn một video:
1. video Drone có cảnh báo R1 dài nhất, không phân biệt loại `vao_vung` hay `xuat_hien_trong_vung`;
2. video không phải Drone có tổng thời gian cảnh báo sai R0 dài nhất mà R1 không cảnh báo;
3. video Drone có track recall thấp nhất trong run 24 (`metrics/test_per_video.csv`). Đây là ca khó, đưa vào để demo trung thực;
4. video không phải Drone có cảnh báo sai R1 dài nhất (ca lỗi, để demo trung thực). Nếu không có video nào như vậy thì bỏ luật này.

Quy tắc chung:
- Hai video bằng nhau thì lấy `video_id` lớn hơn, như W6.
- Nếu một luật chọn trúng video đã chọn thì lấy video kế tiếp theo cùng tiêu chí.
- Không chọn tay thêm.

*Sai khác với luật W6, ghi trước khi chạy job:* lúc viết mã ngày 05/12, mình kiểm loại cảnh báo R1 trên bằng chứng run 24 và thấy không có cảnh báo loại `vao_vung`. Mọi cảnh báo đều là `xuat_hien_trong_vung`, vì UAV có mặt trong ROI ngay từ đầu video. Vì vậy luật 1 bỏ điều kiện về loại. Luật 3 của W6 (nhiều ID switch nhất) đổi sang track recall thấp nhất, vì tiêu chí cũ không phân biệt được video nào. Phạm vi cụ thể:
  - Test có 17 video Drone, nhưng 6 video bị loại khỏi `data/manifests/test_manifest_v1.csv` (`include=False`, nhãn sai: V_DRONE_021, 056, 098, 099, 102, 108).
  - Run 24 chỉ chấm 32 video, trong đó 11 video Drone. Cả 11 video này có 0 ID switch (`metrics/test_per_video.csv`).
  - (Sửa theo review của An ở PR #223; bản trước viết nhầm là "17 video Drone".)

Luật 4 được thêm để demo có cả ca cảnh báo sai của R1.

**Đầu ra.** Không có mp4 nào vào Git.
- `w13_demo/overlay/<video>_alert.mp4`: H.264, có vẽ ROI, hộp nhãn gốc, hộp track kèm ID, dải cảnh báo R1/R0. Đưa lên Drive.
- `w13_demo/media/<video>.mp4`: video gốc mã hóa lại H.264, giữ nguyên số frame, fps và kích thước, cho dashboard phát lại. Đưa lên Drive.
- `w13_demo/demo_index.json`, `demo_alerts.csv`, `stage_status.json`: SHA-256 và số frame của từng mp4. Các tệp này vào repo.

**Kiểm tra trong job:**
- `freeze_w11.json --check`;
- SHA-256 của video gốc khớp checksum W2;
- số frame đọc lại bằng ffprobe khớp meta;
- cảnh báo R1 tính lại khớp `events.sqlite` của run 24.

## B. Dashboard demo và tập dượt (An)
- Quang dựng bundle phát lại từ run 24 cùng media H.264 của run 30, bằng `scripts/demo/w13_replay_bundle.py --evidence results/W10/kaggle_run_24/w10_test --commit <sha> --out bundles/w13 --demo-index <run 30>/w13_demo/demo_index.json --media-dir <run 30>/w13_demo/media` (chạy ở máy Quang), rồi gửi An bản sao.
  - `build_bundle.py` và `evaluate_alerts.py` đã khóa (freeze_w11) và chỉ nhận bằng chứng val, nên **không sửa**. Script mới thay hàm nạp bằng chứng bằng bản chỉ nhận test **đã mở và đã chấm** (`split=test`, `test_used=True`, có stage `metrics`), rồi gọi `build_bundle.build` nguyên vẹn. Không chọn hay chỉnh gì trên test.
  - Danh sách video lấy từ `demo_index.json` của run 30, không nhập tay. Bắt buộc có luật 1–3 (và luật 4 nếu có).
  - Mỗi video phải có `media/<video>.mp4` với SHA-256 trùng `demo_index`. Thiếu hoặc lệch thì dừng **trước khi** dựng bundle (sửa theo review của An ở PR #223).
  - Sau khi dựng, kiểm ba điều: đủ nguồn, mỗi nguồn có media, và số sự kiện R1 từng video bằng `events.sqlite` của run 24 (V_DRONE_093: 1, V_AIRPLANE_020: 0, V_DRONE_054: 1, V_AIRPLANE_035: 2). Lệch thì mã thoát 1.
  - Test `test_w13_replay_bundle_test_evidence_matches_run24` và `test_w13_replay_bundle_refuses_incomplete_inputs`.
- An chạy lại các ca E2E của W8 (`docs/w8/e2e_test_cases.md`) trên bundle này và ghi kết quả từng ca (PASS/FAIL, ghi chú) vào issue. Ảnh chụp màn hình không phải minh chứng.
- Quang quay màn hình dashboard phát lại 2–3 phút, gồm một cảnh báo R1, thao tác xác nhận và bỏ qua cảnh báo, và lọc theo nguồn. Video quay đưa lên Drive; link ghi trong báo cáo W13.

## C. Quyển
- **Chương VI** dùng nháp của An (W13-03). Phần hạn chế gồm:
  - độ bền với ảnh tối, nhiễu, độ phân giải thấp (5.4.11);
  - lỗi ngoài phân phối gồm hai phần: vật thể nhỏ và nhầm lớp (5.4.11, 5.4.12);
  - ngưỡng hòa 0,01 thô khi AP gần 0;
  - chia ô chưa gộp batch nên không đạt NFR1;
  - test chỉ gồm video khả kiến, ban ngày, ba sân bay;
  - giấy phép nguồn OOD `needs_review`.
- Rà soát toàn quyển: số trong văn bản khớp Evidence; tài liệu tham khảo có link; mục lục và danh sách hình/bảng được cập nhật.

## D. Release v1.0 (W14)
- Tag `w14` tại commit merge PR chốt W14. Release `v1.0` (không phải pre-release, đặt làm Latest), đính hai PDF: báo cáo W14 và quyển v1.0.
- README cuối: cách chạy lại, ADR đang áp dụng, dữ liệu và giấy phép, link Drive của video demo.
- `check_structure.py --weeks 14`: không có FAIL.
