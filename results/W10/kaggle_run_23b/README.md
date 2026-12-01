# Kaggle run 23b — chẩn đoán vị trí hộp Drone trên AirBirds (thăm dò, #157)

- Actions 46710608565, `scripts/kaggle/w10_airbirds_diag.py`: ảnh đầu, giữa, cuối của 60 chuỗi chính, detector C0; chỉ ghi toạ độ hộp (không ảnh).
- 274 hộp Drone conf ≥ 0,25, trong đó 251 (92%) ở góc trên-trái ảnh gốc (x 285–540, y 0–65). Đối chiếu một ảnh trên Hugging Face (chỉ xem): đó là chữ OSD camera "<ngày> <giờ> 摄像头2". Dẫn tới run 23c (giao thức `neg_sources_v2_protocol.md` mục 6.3).
