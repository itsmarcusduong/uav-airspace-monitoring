# Kaggle run 22 — thí nghiệm hard negative `e1-yolo-v1-hn` (W10-02 #158)

- Actions 46511364525, notebook `minhquangdng/e1-w9-run22-hn`, commit `9bceaa7`, `--config v1+v2`. Artifact `kaggle-run22_hn-46511364525` SHA-256 `f22924bc…` (100.923.195 byte). `w10_run22_evidence.zip` SHA-256 `69fdb5d3…`, khớp `ACTIONS_OUTPUT_MANIFEST.json`.
- Dữ liệu (`w10_hn_data/dataset_card_hn.json`): `e1-yolo-v1` + 2.413 frame `neg_train` (15 clip Commons v1+v2, 13,38 phút, stride 10, nhãn rỗng); ảnh train 5.667 → 8.080; danh sách val không đổi.
- Thư mục: `train_*` (metrics val, cấu hình, `weights_manifest.json`), `analysis_*`, `w10_hn_s<seed>_val` (e1pipe C0 trên 38 video val), `w10_hn_s<seed>_fbdsv` và `_commons` (neg_eval).
- Không đưa vào Git: `runs/` (ảnh huấn luyện), ảnh `.jpg`, `__notebook__.ipynb`, weights. SHA-256 weights trong `w10_hn_weights.json`.
- Áp luật ngoài Kaggle: `python scripts/experiments/w10_hn_select.py --run22 results/W10/kaggle_run_22 --v1-commons results/W10/kaggle_run_21/w10_neg_commons --out results/W10/hn` → `results/W10/hn/hn_decision.json`.
