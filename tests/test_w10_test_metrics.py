"""W10-03: bo danh gia test (w10_test_metrics) tren bang chung tong hop, khong dung du lieu that."""
import csv
import gzip
import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts/experiments"))
import w10_test_metrics as tmx  # noqa: E402

W, H, N = 640, 512, 60


def gt_box(k, f):
    return (100.0 + 2 * f + 30 * k, 200.0, 20.0, 16.0) if k % 2 == 0 else (250.0, 200.0, 120.0, 100.0)  # nho / lon


def write(p: Path, rows, fields):
    p.parent.mkdir(parents=True, exist_ok=True)
    op = gzip.open if p.suffix == ".gz" else open
    with op(p, "wt", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields); w.writeheader(); w.writerows(rows)


def make_ev(tmp: Path, perturb=None) -> Path:
    """5 video: 2 Drone, 1 moi lop con lai. Du doan dung hoan toan (tru khi perturb sua)."""
    vids = [("V_DRONE_001", "Drone"), ("V_DRONE_002", "Drone"), ("V_BIRD_001", "Bird"), ("V_AIRPLANE_001", "Airplane"), ("V_HELICOPTER_001", "Helicopter")]
    meta, ap = [], []
    for k, (v, c) in enumerate(vids):
        cls = tmx.CLASSES.index(c)
        gts = {f: gt_box(k, f) for f in range(N) if not (c == "Bird" and f >= 50)}     # Bird: 10 frame cuoi khong co vat
        write(tmp / "gt" / f"{v}.csv", [{"frame": f, "x": b[0], "y": b[1], "w": b[2], "h": b[3]} for f, b in gts.items()], list("frame x y w h".split()))
        dets = [{"frame": f, "cls": cls, "conf": 0.9, "x": b[0], "y": b[1], "w": b[2], "h": b[3]} for f, b in gts.items()]
        tr = [{"frame": f, "id": 1, "cls": cls, "conf": 0.9, "x": b[0], "y": b[1], "w": b[2], "h": b[3]} for f, b in gts.items()]
        ap += [{"video_id": v, "frame": f, "cls": cls, "conf": 0.8, "x": b[0], "y": b[1], "w": b[2], "h": b[3]} for f, b in gts.items() if f % 10 == 0]
        if perturb:
            dets, tr, ap = perturb(v, cls, dets, tr, ap)
        write(tmp / "dets" / f"{v}.csv", dets, ["frame", "cls", "conf", "x", "y", "w", "h"])
        write(tmp / "tracks" / tmx.TRACKER / f"{v}.csv", tr, ["frame", "id", "cls", "conf", "x", "y", "w", "h"])
        meta.append({"video_id": v, "class_name": c, "frames": N, "gt_frames": len(gts), "fps": 30.0, "width": W, "height": H})
    write(tmp / "meta.csv", meta, ["video_id", "class_name", "frames", "gt_frames", "fps", "width", "height"])
    write(tmp / "ap_preds.csv.gz", ap, ["video_id", "frame", "cls", "conf", "x", "y", "w", "h"])
    return tmp


def test_compute_ap_matches_ultralytics_reference():
    assert tmx.compute_ap(np.array([1.0]), np.array([1.0])) == pytest.approx(0.995)     # hop hoan hao: 0,995 nhu Ultralytics
    assert tmx.compute_ap(np.array([0.5]), np.array([1.0])) == pytest.approx(0.495)       # sau recall cuoi precision = 0


def test_perfect_predictions(tmp_path):
    res, extra = tmx.evaluate(make_ev(tmp_path), n_boot=30)
    assert res["videos"] == 5 and res["images_stride10"] == 30
    assert res["point"]["mAP50"] == pytest.approx(0.995) and res["point"]["mAP50_95"] == pytest.approx(0.995)
    assert res["point"]["Drone_P"] == 1.0 and res["point"]["Drone_R"] == 1.0
    assert res["tracking"]["all"]["track_recall_pooled"] == 1.0 and res["tracking"]["all"]["id_switches"] == 0
    # Drone nho (video chan) -> lat cat small; Bird/Helicopter... lon
    assert res["detection"]["ap_by_size"]["small"]["per_class"]["Drone"]["AP50"] == pytest.approx(0.995)
    assert res["detection"]["ap_by_size"]["medium"]["mAP50"] is None
    assert len(extra["per_video"]) == 5 and all(r["AP50"] == pytest.approx(0.995) for r in extra["per_video"])
    b = res["bootstrap"]
    assert b["strata"] == {"Airplane": 1, "Bird": 1, "Drone": 2, "Helicopter": 1}
    assert b["metrics"]["mAP50"]["reps_defined"] == 30


def test_false_positive_lowers_ap_and_precision(tmp_path):
    def p(v, cls, dets, tr, ap):
        if v == "V_DRONE_001":
            ap.append({"video_id": v, "frame": 0, "cls": cls, "conf": 0.95, "x": 500, "y": 50, "w": 10, "h": 10})   # FP diem cao nhat
            dets.append({"frame": 0, "cls": cls, "conf": 0.95, "x": 500, "y": 50, "w": 10, "h": 10})
        return dets, tr, ap
    res, _ = tmx.evaluate(make_ev(tmp_path, p), n_boot=0)
    # Drone: 12 GT, FP dau tien roi 12 TP -> precision (0, 1/2, 2/3, ...)
    tp = np.arange(0, 13, dtype=float)[1:]; n = np.arange(2, 14, dtype=float)
    rec = np.concatenate(([0.0], tp / 12)); prec = np.concatenate(([0.0], tp / n))
    want = tmx.compute_ap(rec, prec)
    assert res["detection"]["ap"]["per_class"]["Drone"]["AP50"] == pytest.approx(want)
    d = res["detection"]["op"]["Drone"]["all"]
    assert (d["tp"], d["fp"], d["gt"]) == (12, 1, 12)


def test_size_slice_ignores_preds_matched_outside(tmp_path):
    """V_DRONE_001 co GT nho, V_DRONE_002 co GT lon. Du doan khop GT lon bi bo qua o lat cat nho (va nguoc lai);
    du doan khong khop GT nao la FP o moi lat cat."""
    apt = tmx.APTable(tmx.load(make_ev(tmp_path / "a")))
    assert apt.ap(size=0)[2][0] == pytest.approx(0.995) and apt.ap(size=2)[2][0] == pytest.approx(0.995)
    assert apt.ap(size=1)[2] is None

    def p(v, cls, dets, tr, ap):
        if v == "V_DRONE_002":
            ap.append({"video_id": v, "frame": 0, "cls": cls, "conf": 0.99, "x": 5, "y": 5, "w": 10, "h": 10})
        return dets, tr, ap
    apt = tmx.APTable(tmx.load(make_ev(tmp_path / "b", p)))
    assert apt.ap(size=0)[2][0] < 0.99 and apt.ap(size=2)[2][0] < 0.99


def test_bootstrap_weights_stratified():
    cls = ["Drone", "Drone", "Bird", "Airplane", "Drone"]
    for w in tmx.boot_weights(cls, n=50, seed=1):
        assert w[[0, 1, 4]].sum() == 3 and w[2] == 1 and w[3] == 1
    a = [w.tolist() for w in tmx.boot_weights(cls, n=5, seed=1)]
    assert a == [w.tolist() for w in tmx.boot_weights(cls, n=5, seed=1)]       # tat dinh


def test_compare_and_cli_check(tmp_path):
    ev = make_ev(tmp_path / "ev")
    assert tmx.main(["--evidence", str(ev), "--out", str(tmp_path / "k"), "--bootstrap", "20"]) == 0
    assert tmx.main(["--evidence", str(ev), "--out", str(tmp_path / "o"), "--bootstrap", "20", "--check", str(tmp_path / "k/test_metrics.json")]) == 0
    assert json.loads((tmp_path / "o/reproduce_check.json").read_text())["pass"]
    assert tmx.compare({"a": 1, "b": 0.5}, {"a": 1, "b": 0.5 + 2e-6}) == ["b: 0.5 != 0.500002"]
    assert tmx.compare({"a": 1}, {"a": 2}) == ["a: 1 != 2"]


def test_rejects_ap_preds_off_stride(tmp_path):
    def p(v, cls, dets, tr, ap):
        if v == "V_BIRD_001":
            ap.append({"video_id": v, "frame": 5, "cls": cls, "conf": 0.5, "x": 1, "y": 1, "w": 5, "h": 5})
        return dets, tr, ap
    with pytest.raises(ValueError):
        tmx.load(make_ev(tmp_path, p))


def test_ap_matches_ultralytics_ap_per_class(tmp_path):
    """Cung tp/conf, AP cua bo danh gia = ap_per_class cua Ultralytics 8.4.183 (giao thuc muc 2)."""
    um = pytest.importorskip("ultralytics.utils.metrics")
    rng = np.random.default_rng(0)

    def p(v, cls, dets, tr, ap):
        for f in range(0, N, 10):
            for _ in range(6):
                b = gt_box(0, f)
                ap.append({"video_id": v, "frame": f, "cls": int(rng.integers(0, 4)), "conf": round(float(rng.random()), 6),
                           "x": b[0] + float(rng.normal(0, 6)), "y": b[1] + float(rng.normal(0, 6)), "w": 20, "h": 16})
        return dets, tr, ap
    apt = tmx.APTable(tmx.load(make_ev(tmp_path, p)))
    mine = apt.ap()
    tp, conf, pcls = apt.pm.astype(float), apt.ps, apt.pc.astype(float)
    res = um.ap_per_class(tp, conf, pcls, apt.gc.astype(float))
    ap_u, classes = res[5], res[6]
    for k, c in enumerate(classes.astype(int)):
        assert mine[c] == pytest.approx(ap_u[k], abs=1e-9)


@pytest.mark.skipif(not __import__("shutil").which("ffmpeg"), reason="can ffmpeg")
def test_kaggle_job_end_to_end_fake_model(tmp_path, monkeypatch):
    """Chay ca main cua w10_test_eval (thu val va test) voi video tong hop, detector/YOLO/nhan gia, khong GPU."""
    import hashlib
    import shutil
    import subprocess
    monkeypatch.setattr(sys, "path", sys.path.copy())                  # main() chen duong dan tools tam vao sys.path
    for sub in ("scripts/pipeline", "scripts/alert", "scripts/kaggle"):
        sys.path.insert(0, str(ROOT / sub))
    import e1pipe
    import torch
    import ultralytics
    import w3_export_yolo
    import w10_test_eval as te
    tools = tmp_path / "tools"
    subprocess.run([sys.executable, str(ROOT / "scripts/kaggle/make_tools_bundle.py"), "--out", str(tools)], capture_output=True)
    data = tmp_path / "raw/Data/Video_V"; data.mkdir(parents=True)
    vids = [("V_DRONE_901", "Drone"), ("V_BIRD_902", "Bird"), ("V_AIRPLANE_903", "Airplane")]
    sums, audit = [], []
    for v, c in vids:
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=640x512:rate=30", "-frames:v", "40",
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", str(data / f"{v}.mp4")], check=True)
        (data / f"{v}_LABELS.mat").write_bytes(v.encode())
        for p in (data / f"{v}.mp4", data / f"{v}_LABELS.mat"):
            h = hashlib.sha256(p.read_bytes()).hexdigest()
            sums.append({"relative_path": f"Data/Video_V/{p.name}", "expected": h, "actual": h, "status": "OK"})
        audit.append({"video_id": v, "frames_decoded": 40})
    write(tools / "results/W02/kaggle_run_01/checksum_verification.csv", sums, ["relative_path", "expected", "actual", "status"])
    write(tools / "results/W02/kaggle_run_01/annotation_audit.csv", audit, ["video_id", "frames_decoded"])
    write(tools / "data/manifests/test_manifest_v1.csv", [{"video_id": v, "class_name": c, "include": "True"} for v, c in vids[:2]]
          + [{"video_id": vids[2][0], "class_name": "Airplane", "include": "False"}], ["video_id", "class_name", "include"])
    write(tools / "results/W08/kaggle_run_17/w8_run17/meta.csv", [{"video_id": v, "class_name": c} for v, c in vids], ["video_id", "class_name"])
    wt = tmp_path / "best.pt"; wt.write_bytes(b"fake")
    (tools / "data/manifests/test_model_choice.json").write_text(json.dumps({"model": "x", "weights_sha256": hashlib.sha256(b"fake").hexdigest()}))

    def box_at(f):
        x = 200 + 3 * f
        return x, 240.0, x + 20, 256.0

    class FakeDet:
        def __init__(self, *a, **k):
            self.f = 0

        def __call__(self, frame):
            x1, y1, x2, y2 = box_at(self.f); self.f += 1
            return np.array([[x1, y1, x2, y2, 0.8, 2]], dtype=np.float32)

    class FakeBoxes:
        def __init__(self, f, cls):
            x1, y1, x2, y2 = box_at(f)
            self.xyxy = np.array([[x1, y1, x2, y2]]); self.conf = np.array([0.7]); self.cls = np.array([float(cls)])

        def cpu(self):
            return self

        def numpy(self):
            return self

    class FakeYOLO:
        def __init__(self, w):
            self.f = {}

        def predict(self, frame, **kw):
            import types
            k = self.f.setdefault("n", 0); self.f["n"] += 10          # 4 anh Drone (theo thu tu manifest) roi 4 anh Bird
            return [types.SimpleNamespace(boxes=FakeBoxes(k % 40, 2 if k < 40 else 1))]

    monkeypatch.setattr(w3_export_yolo, "load_labels", lambda mat: [(box_at(i)[0], 240.0, 20.0, 16.0) for i in range(40)] + [None])
    monkeypatch.setattr(e1pipe, "UltralyticsDetector", FakeDet)
    monkeypatch.setattr(ultralytics, "YOLO", FakeYOLO)
    monkeypatch.setattr(torch.cuda, "is_available", lambda: True)
    monkeypatch.setattr(torch.cuda, "get_device_name", lambda i=0: "fake")
    out = tmp_path / "out"
    base = ["x", "--data-root", str(tmp_path / "raw"), "--tools", str(tools), "--weights", str(wt), "--out", str(out), "--commit", "t", "--bootstrap", "20"]
    monkeypatch.setattr(sys, "argv", base + ["--split", "test"])
    assert te.main() == 0
    ev = out / "w10_test"
    st = json.loads((ev / "stage_status.json").read_text())
    assert all(v["status"] == "OK" for v in st.values()), st
    inp = json.loads((ev / "inputs.json").read_text())
    assert inp["test_used"] is True and inp["videos"] == 2 and len(inp["data_sha256"]) == 4
    m = json.loads((ev / "metrics/test_metrics.json").read_text())
    assert m["videos"] == 2 and m["images_stride10"] == 8 and m["point"]["AP50_Drone"] == pytest.approx(0.995)
    assert m["point"]["AP50_Bird"] == pytest.approx(0.995) and m["point"]["AP50_Airplane"] is None
    assert m["tracking"]["Drone"]["track_recall_pooled"] == 1.0
    assert (out / "w10_test_evidence.zip").is_file() and (ev / "OUTPUT_SHA256.json").is_file()
    monkeypatch.setattr(sys, "argv", base + ["--split", "val", "--max-videos", "2"])       # thu logic tren val
    assert te.main() == 0
    vi = json.loads((out / "w10_test_smoke_val/inputs.json").read_text())
    assert vi["test_used"] is False and vi["smoke"] is True and vi["videos"] == 2
    monkeypatch.setattr(sys, "argv", base + ["--split", "test"])
    # chay lai cung tag -> tu choi; --max-videos voi test -> tu choi; video bi doi -> dung
    with pytest.raises(SystemExit, match="mot lan"):
        te.main()
    monkeypatch.setattr(sys, "argv", base + ["--split", "test", "--max-videos", "1", "--tag", "t2"])
    with pytest.raises(SystemExit, match="max-videos"):
        te.main()
    (data / "V_DRONE_901.mp4").write_bytes(b"hong")
    monkeypatch.setattr(sys, "argv", base + ["--split", "test", "--tag", "t3"])
    with pytest.raises(SystemExit, match="SHA-256"):
        te.main()
    shutil.rmtree(out / "t3")
