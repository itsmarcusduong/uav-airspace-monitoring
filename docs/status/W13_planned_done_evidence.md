# W13 (đợt 05–06/12/2026, ADR-0019): Planned / Done / Evidence / Problems / Next

Milestone `Tuan13`. Luật viết trước và An approve trước khi chạy: `docs/w13/W13_W14_PLAN.md` (PR #223). Evidence: `Evidence/W13/`, tạo bằng `scripts/reporting/build_evidence.py` sau pytest. Commit cuối tuần ghi trong báo cáo W13. Tag không bắt buộc ở W13 (Đề cương mục 10).

W13 không thay đổi hệ thống đã khóa ở W11 (`freeze_w11 --check` PASS) và không mở test thêm lần nào.

| Issue | Planned | Done | Evidence | Trạng thái |
|---|---|---|---|---|
| #217 W13-01 (Quang) | Luật chọn video demo, video demo hệ thống cuối, bundle dashboard | ADR-0019 và kế hoạch được An approve sau 1 lần yêu cầu sửa (#223). Job run 30 (#224). Run 30 PASS (#226). Bundle dựng bằng `w13_replay_bundle.py`. Video thao tác dashboard quay tự động | `results/W13/kaggle_run_30/`, `scripts/demo/`, Drive `demo/W13` | DONE |
| #218 W13-02 (An) | Tập dượt E2E trên dashboard; video thao tác tay và đối chiếu hai video | An chạy tay 13 ca W8 và biến thể E2E-13b: 9 PASS, 5 chưa kiểm được ở chế độ phát lại, 0 FAIL. Bộ fixture tự động chạy lại: 8/8 PASS. Đối chiếu hai video theo 5 tiêu chí: hòa 4–4, bản thao tác tay là demo chính (PR #229) | `results/W13/e2e/`, `docs/w13/demo_video_comparison.md` | DONE |
| #219 W13-03 (An) | Bản nháp Chương VI | Nháp 6.1–6.3, mỗi số kèm tệp nguồn (PR #228). Quang đối chiếu từng số và ghép vào v0.13 | `docs/w13/chuong6_nhap_An.md` | DONE |
| #220 W13-04 (Quang) | Báo cáo W13, v0.13, Evidence/W13, README | Báo cáo công việc, v0.13 (mục 5.2 thêm demo và E2E; Chương VI), Evidence/W13, README | `reports/w13/`, `Evidence/W13/` | Bản nộp |

## Kết quả chính
Nguồn: `results/W13/kaggle_run_30/w13_demo/` (Actions 47510432876, commit `8fe7a31`).

| Luật | Video | Tiêu chí |
|---|---|---|
| 1 | V_DRONE_093 | Drone có cảnh báo R1 dài nhất |
| 2 | V_AIRPLANE_020 | Không phải Drone; R0 cảnh báo sai dài nhất, R1 không cảnh báo |
| 3 | V_DRONE_054 | Drone có track recall thấp nhất trong 11 video Drone được chấm |
| 4 | V_AIRPLANE_035 | Không phải Drone; R1 cảnh báo sai dài nhất (ca lỗi nhầm lớp) |

- R1 tính lại từ track run 24 trùng `events.sqlite` của run 24 (14 sự kiện). Evidence/W13 kiểm lại điều này ngoài Kaggle, cùng với luật chọn video.
- Video overlay và video gốc mã hoá lại đều là H.264. Số frame đếm bằng `ffprobe` bằng số frame của video gốc.
- Bundle dashboard (4 nguồn) có số sự kiện R1 bằng run 24: V_DRONE_093 1, V_AIRPLANE_020 0, V_DRONE_054 1, V_AIRPLANE_035 2.
- E2E: xem `results/W13/e2e/e2e_w13_manual.json` (bằng chứng từng ca dẫn link comment #218) và `e2e_fixture_results.json`.

## Problems
1. **Demo chạy ở chế độ phát lại.** Video cho thấy chức năng (cảnh báo, xác nhận, báo sai, lọc nguồn), không chứng minh hiệu năng thời gian thực. Hiệu năng xem benchmark W11. Các ca E2E-08, 10, 11, 12 chưa kiểm được.
2. **Ca lỗi V_AIRPLANE_035.** Detector gán lớp Drone cho chính chiếc máy bay (track 8: 46/47 frame, track 9: 33/35 frame), nên R1 cảnh báo sai. Luật R1 không sửa được nhầm lớp kéo dài như vậy.
3. **Quy trình.**
   - Kế hoạch ban đầu ghi nhầm "17 video Drone"; thực tế chỉ 11 video được chấm, vì 6 video bị loại do nhãn sai. An phát hiện và Quang đã sửa trước khi chạy.
   - Một commit trên nhánh #223 sửa nhầm hai tệp đã khóa. Kiểm tra freeze phát hiện, commit sau trả lại trước khi An duyệt.
4. **Video thao tác dashboard.** Hai bản hòa 4–4 theo 5 tiêu chí: bản tự động dài 111 giây, ngắn hơn 2 phút; bản thao tác tay không có chú thích số liệu. Luật hòa được An thêm lúc 22:00, sau khi đã xem cả hai video nhưng trước khi chấm, nên kết quả chọn vẫn có thể thiên lệch; điều này đã ghi rõ trong `docs/w13/demo_video_comparison.md`.

## Next (W14, 06/12)
- Release `v1.0` (Latest), tag `w14`, quyển v1.0 (phụ lục, rà soát toàn quyển), README cuối.
- `check_structure.py --weeks 14` không có FAIL.
