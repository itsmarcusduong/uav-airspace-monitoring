"""W11 run 27 (OOD): cau truc zip tong hop kieu UAVDB (YOLO) va Anti-UAV300 (visible.mp4 + visible.json), model gia; chi so tay."""
import csv
import gzip
import json
import shutil
import subprocess
import sys
import types
import zipfile
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts/experiments"))
sys.path.insert(0, str(ROOT / "scripts/kaggle"))
import w11_ood as ood  # noqa: E402
import w11_ood_metrics as om  # noqa: E402


def wr(p, fields, rows, gz=False):
    p.parent.mkdir(parents=True, exist_ok=True)
    op = gzip.open if gz else open
    with op(p, "wt", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(fields); w.writerows(rows)


def test_metrics_by_hand(tmp_path):
    d = tmp_path / "s"
    wr(d / "images.csv", ["image_id", "source", "group", "frame", "width", "height", "exist"],
       [["0", "a", "g1", 0, 1280, 720, 1], ["1", "a", "g1", 10, 1280, 720, 1], ["2", "b", "g2", 0, 1280, 720, 0]])
    wr(d / "gt.csv.gz", ["image_id", "x", "y", "w", "h"], [["0", 100, 100, 20, 20], ["1", 300, 300, 20, 20]], gz=True)
    wr(d / "preds.csv.gz", ["image_id", "cls", "conf", "x", "y", "w", "h"],
       [["0", 2, 0.9, 100, 100, 20, 20],          # Drone dung
        ["1", 1, 0.8, 300, 300, 20, 20],          # Bird dung vi tri: chi recall khong xet lop
        ["1", 2, 0.1, 300, 300, 20, 20],          # Drone conf thap: dung cho AP, khong cho R@0.25
        ["2", 2, 0.5, 10, 10, 20, 20]], gz=True)  # Drone tren frame exist=0
    m = om.evaluate(d)
    r = m["registered"]
    assert m["gt_boxes"] == 2 and r["Drone_R_at_0.25"] == 0.5 and r["any_class_R_at_0.25"] == 1.0
    assert r["exist0_frames"] == 1 and r["exist0_frames_with_drone_ge_0.25"] == 1
    # Drone theo conf: 0.9 TP, 0.5 FP, 0.1 TP -> AP noi suy 101 diem: 0.5 * 1 + 0.5 * (2/3) xap xi
    assert 0.80 < r["AP50_Drone"] < 0.85
    assert m["exploratory"]["matched_class_at_0.25"] == {"Bird": 1, "Drone": 1}
    assert m["exploratory"]["Drone_P_at_0.25"] == 0.5


def test_parsers():
    assert ood.parse_yolo("0 0.5 0.5 0.1 0.2\n", 1000, 500) == [(450.0, 200.0, 100.0, 100.0)]
    with pytest.raises(ValueError):
        ood.parse_yolo("0 50 50 10 10", 1000, 500)
    lab = ood.parse_antiuav({"exist": [1, 0, 0], "gt_rect": [[1, 2, 3, 4], [], [5, 5, 5, 5]]})
    assert lab == [(1, (1.0, 2.0, 3.0, 4.0)), (0, None), (0, None)]
    # An review #193: exist = 1 ma hop rong / w,h = 0 / thieu so -> loi kem chuoi va frame, khong coi la frame am tinh
    for bad in ([], [0, 0, 0, 0], [1, 2, 3], None):
        with pytest.raises(ValueError, match=r"seq_07.*frame \[1\]"):
            ood.parse_antiuav({"exist": [1, 1], "gt_rect": [[1, 2, 3, 4], bad]}, "seq_07")
    with pytest.raises(ValueError, match="exist"):
        ood.parse_antiuav({"exist": [2], "gt_rect": [[1, 2, 3, 4]]}, "seq_08")


class FakeBoxes:
    def __init__(self, img):
        h, w = img.shape[:2]
        self.xyxy = np.array([[w * 0.45, h * 0.45, w * 0.55, h * 0.55]]); self.conf = np.array([0.9]); self.cls = np.array([2.0])

    def cpu(self):
        return self

    def numpy(self):
        return self


class FakeYOLO:
    def __init__(self, w):
        pass

    def predict(self, img, **kw):
        assert kw["imgsz"] == 640 and kw["conf"] == 0.001
        return [types.SimpleNamespace(boxes=FakeBoxes(img))]


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="can ffmpeg")
def test_job_end_to_end(tmp_path, monkeypatch):
    import cv2
    import ultralytics
    tools = tmp_path / "tools"
    subprocess.run([sys.executable, str(ROOT / "scripts/kaggle/make_tools_bundle.py"), "--out", str(tools)], capture_output=True)
    assert (tools / "scripts/kaggle/w11_ood.py").is_file() and (tools / "scripts/experiments/w11_ood_metrics.py").is_file()
    # UAVDB gia: 3 anh test (1 khong nhan), 1 anh train (phai bi bo qua)
    uz = tmp_path / "uavdb.zip"
    with zipfile.ZipFile(uz, "w") as z:
        img = np.zeros((360, 640, 3), np.uint8)
        for i, lab in enumerate(["0 0.5 0.5 0.1 0.1\n", "0 0.2 0.2 0.05 0.05\n", ""]):
            z.writestr(f"datasets/images/test/cam1_{i:03d}.jpg", cv2.imencode(".jpg", img)[1].tobytes())
            z.writestr(f"datasets/labels/test/cam1_{i:03d}.txt", lab)
        z.writestr("datasets/images/train/x.jpg", cv2.imencode(".jpg", img)[1].tobytes())
        z.writestr("datasets/labels/train/x.txt", "0 0.5 0.5 0.1 0.1\n")
    # Anti-UAV gia: 1 chuoi test, 25 frame -> frame 0, 10, 20
    vid = tmp_path / "visible.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=320x240:rate=25", "-frames:v", "25",
                    "-pix_fmt", "yuv420p", str(vid)], check=True)
    az = tmp_path / "anti.zip"
    lab = {"exist": [1] * 10 + [0] * 10 + [1] * 5, "gt_rect": [[144, 108, 32, 24]] * 10 + [[]] * 10 + [[0, 0, 30, 30]] * 5}
    with zipfile.ZipFile(az, "w") as z:
        z.write(vid, "Anti-UAV-RGBT/test/seq_01/visible.mp4")
        z.writestr("Anti-UAV-RGBT/test/seq_01/visible.json", json.dumps(lab))
        z.writestr("Anti-UAV-RGBT/test/seq_01/infrared.json", json.dumps(lab))
        z.write(vid, "Anti-UAV-RGBT/train/seq_09/visible.mp4")
        z.writestr("Anti-UAV-RGBT/train/seq_09/visible.json", json.dumps(lab))
    w = tmp_path / "best.pt"; w.write_bytes(b"w")
    choice = json.loads((tools / "data/manifests/test_model_choice.json").read_text(encoding="utf-8"))
    real = ood.digest
    monkeypatch.setattr(ood, "digest", lambda p, algo="sha256": choice["weights_sha256"] if Path(p).name == "best.pt" else real(p, algo))
    monkeypatch.setattr(ultralytics, "YOLO", FakeYOLO)
    out = tmp_path / "out"
    monkeypatch.setattr(sys, "argv", ["w11_ood.py", "--tools", str(tools), "--weights", str(w), "--out", str(out), "--work", str(tmp_path / "work"),
                                      "--uavdb-zip", str(uz), "--antiuav-zip", str(az), "--device", "cpu"])
    monkeypatch.setattr(sys, "path", sys.path.copy())
    assert ood.main() == 0
    st = json.loads((out / "w11_ood/stage_status.json").read_text(encoding="utf-8"))
    assert st["uavdb"]["status"] == "OK" and st["uavdb"]["images"] == 3
    # anh 0: GT tam anh, du doan tam anh -> trung; anh 1: GT goc tren trai -> truot
    assert st["uavdb"]["Drone_R_at_0.25"] == 0.5
    assert st["antiuav300"]["status"] == "OK" and st["antiuav300"]["images"] == 3
    assert st["antiuav300"]["exist0_frames"] == 1 and st["antiuav300"]["exist0_frames_with_drone_ge_0.25"] == 1
    assert st["antiuav300"]["Drone_R_at_0.25"] == 0.5         # frame 0: GT tam anh, trung; frame 20: hop [0,0,30,30], truot
    names = zipfile.ZipFile(out / "w11_ood_evidence.zip").namelist()
    assert not [n for n in names if n.endswith((".jpg", ".mp4"))] and "w11_ood/uavdb/inventory.json" in names


def test_run27b_sources_filled():
    """W11_PLAN G3: run 27b chi chay nguon antiuav300 (Actions --config)."""
    import actions_kaggle_run as ak
    nb = json.loads((ROOT / "scripts/kaggle/notebooks/w11_run27_ood.ipynb").read_text(encoding="utf-8"))
    out = ak.fill_notebook(nb, {"COMMIT": "a" * 40, "RUNNER": "github-actions", "SOURCES": "antiuav300"})
    src = "".join("".join(c["source"]) for c in out["cells"])
    assert 'SOURCES = "antiuav300"' in src and "*SOURCES.split()" in src


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="can ffmpeg")
def test_antiuav_subset_and_dir_input(tmp_path, monkeypatch):
    """G4: tach ban con test RGB tu zip tai tay -> manifest SHA-256 -> job doc thu muc (Kaggle tu giai nen) va kiem manifest."""
    import cv2  # noqa: F401
    import ultralytics
    sys.path.insert(0, str(ROOT / "scripts/dataset"))
    import antiuav_subset as sub
    vid = tmp_path / "v.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=320x240:rate=25", "-frames:v", "12",
                    "-pix_fmt", "yuv420p", str(vid)], check=True)
    lab = {"exist": [1] * 12, "gt_rect": [[144, 108, 32, 24]] * 12}
    az = tmp_path / "Anti-UAV300.zip"
    with zipfile.ZipFile(az, "w") as z:
        for split, seq in (("test", "s01"), ("test", "s02"), ("train", "s09")):
            z.write(vid, f"Anti-UAV-RGBT/{split}/{seq}/visible.mp4"); z.writestr(f"Anti-UAV-RGBT/{split}/{seq}/visible.json", json.dumps(lab))
            z.write(vid, f"Anti-UAV-RGBT/{split}/{seq}/infrared.mp4"); z.writestr(f"Anti-UAV-RGBT/{split}/{seq}/infrared.json", json.dumps(lab))
    out = tmp_path / "subset"
    man = sub.build(az, out)
    assert len(man["sequences"]) == 2 and len(man["files"]) == 4 and man["source"]["sha256"] == ood.digest(az)
    assert not list(out.rglob("infrared*")) and not list(out.rglob("train"))
    # job doc thu muc
    tools = tmp_path / "tools"
    subprocess.run([sys.executable, str(ROOT / "scripts/kaggle/make_tools_bundle.py"), "--out", str(tools)], capture_output=True)
    w = tmp_path / "best.pt"; w.write_bytes(b"w")
    choice = json.loads((tools / "data/manifests/test_model_choice.json").read_text(encoding="utf-8"))
    real = ood.digest
    monkeypatch.setattr(ood, "digest", lambda p, algo="sha256": choice["weights_sha256"] if Path(p).name == "best.pt" else real(p, algo))
    monkeypatch.setattr(ultralytics, "YOLO", FakeYOLO)
    monkeypatch.setattr(sys, "argv", ["w11_ood.py", "--tools", str(tools), "--weights", str(w), "--out", str(tmp_path / "o"), "--work", str(tmp_path / "wk"),
                                      "--sources", "antiuav300", "--antiuav-dir", str(tmp_path), "--device", "cpu"])
    monkeypatch.setattr(sys, "path", sys.path.copy())
    assert ood.main() == 0
    st = json.loads((tmp_path / "o/w11_ood/stage_status.json").read_text(encoding="utf-8"))["antiuav300"]
    assert st["status"] == "OK" and st["images"] == 4 and st["Drone_R_at_0.25"] == 1.0 and st["subset_files"] == 4
    # sua mot tep -> lech SHA -> nguon FAILED
    (out / man["files"][1]["path"]).write_text("{}")
    with pytest.raises(ValueError, match="SHA-256 lech"):
        ood.verify_subset(out)
    with pytest.raises(SystemExit):                       # thu muc dich da co tep
        sub.build(az, out)


def test_plan_uavdb_flat_layout():
    """G5: zip UAVDB Zenodo v1.0.0 xep anh va nhan cung thu muc datasets/test/ (inventory run 27)."""
    import io
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for n in ("datasets/test/d4c6_107.jpg", "datasets/test/d4c6_107.txt", "datasets/test/d5c0_3.jpg", "datasets/test/d5c0_3.txt",
                  "datasets/train/d1c0_24.jpg", "datasets/train/d1c0_24.txt", "datasets/val/d2c1_7.jpg", "datasets/val/d2c1_7.txt"):
            z.writestr(n, b"x")
    with zipfile.ZipFile(buf) as z:
        items = ood.plan_uavdb(z)
    assert [(i["image"], i["label"], i["group"]) for i in items] == [
        ("datasets/test/d4c6_107.jpg", "datasets/test/d4c6_107.txt", "d4c6"), ("datasets/test/d5c0_3.jpg", "datasets/test/d5c0_3.txt", "d5c0")]


def test_g6_invalid_frames_listed_and_excluded():
    """G6: frame exist = 1 ma gt_rect hong chi duoc loai khi liet ke; khong liet ke -> loi; liet ke frame khong loi -> loi."""
    js = {"exist": [1, 1, 0, 1], "gt_rect": [[1, 2, 3, 4], [0, 0, 0, 0], [], [5, 6, 7, 8]]}
    assert ood.invalid_frames(js) == [1]
    assert ood.parse_antiuav(js, "s", frozenset([1])) == [(1, (1.0, 2.0, 3.0, 4.0)), (-1, None), (0, None), (1, (5.0, 6.0, 7.0, 8.0))]
    with pytest.raises(ValueError, match="1 frame exist=1"):
        ood.parse_antiuav(js, "s")
    with pytest.raises(ValueError, match="manifest lech nhan"):
        ood.parse_antiuav(js, "s", frozenset([1, 3]))


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="can ffmpeg")
def test_g6_subset_job_skips_listed_frames(tmp_path, monkeypatch):
    import ultralytics
    sys.path.insert(0, str(ROOT / "scripts/dataset"))
    import antiuav_subset as sub
    vid = tmp_path / "v.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=320x240:rate=25", "-frames:v", "21",
                    "-pix_fmt", "yuv420p", str(vid)], check=True)
    lab = {"exist": [1] * 21, "gt_rect": [[144, 108, 32, 24]] * 21}
    lab["gt_rect"][10] = [0, 0, 0, 0]                       # frame 10 (duoc lay mau) hong
    az = tmp_path / "a.zip"
    with zipfile.ZipFile(az, "w") as z:
        z.write(vid, "test/s01/visible.mp4"); z.writestr("test/s01/visible.json", json.dumps(lab))
    man = sub.build(az, tmp_path / "subset")
    assert man["excluded_invalid_frames"] == {"test/s01/visible.json": [10]} and man["excluded_invalid_frames_total"] == 1
    tools = tmp_path / "tools"
    subprocess.run([sys.executable, str(ROOT / "scripts/kaggle/make_tools_bundle.py"), "--out", str(tools)], capture_output=True)
    w = tmp_path / "best.pt"; w.write_bytes(b"w")
    choice = json.loads((tools / "data/manifests/test_model_choice.json").read_text(encoding="utf-8"))
    real = ood.digest
    monkeypatch.setattr(ood, "digest", lambda p, algo="sha256": choice["weights_sha256"] if Path(p).name == "best.pt" else real(p, algo))
    monkeypatch.setattr(ultralytics, "YOLO", FakeYOLO)
    monkeypatch.setattr(sys, "argv", ["w11_ood.py", "--tools", str(tools), "--weights", str(w), "--out", str(tmp_path / "o"), "--work", str(tmp_path / "wk"),
                                      "--sources", "antiuav300", "--antiuav-dir", str(tmp_path / "subset"), "--device", "cpu"])
    monkeypatch.setattr(sys, "path", sys.path.copy())
    assert ood.main() == 0
    st = json.loads((tmp_path / "o/w11_ood/stage_status.json").read_text(encoding="utf-8"))["antiuav300"]
    assert st["status"] == "OK" and st["images"] == 2 and st["excluded_invalid_frames_sampled"] == 1 and st["excluded_invalid_frames_listed"] == 1
    assert st["exist0_frames"] == 0                          # frame loai khong bi tinh la exist = 0


def test_exist_must_be_exact_0_1():
    """An review #194: exist = 1.5 / 0.5 / "1" / True / None la loi, khong ep int."""
    for bad in (1.5, 0.5, 2, -1, "1", True, None):
        with pytest.raises(ValueError, match="khong phai dung 0/1"):
            ood.parse_antiuav({"exist": [1, bad], "gt_rect": [[1, 2, 3, 4], [1, 2, 3, 4]]}, "s")
        with pytest.raises(ValueError, match="khong phai dung 0/1"):
            ood.invalid_frames({"exist": [bad], "gt_rect": [[0, 0, 0, 0]]})
    assert ood.parse_antiuav({"exist": [1.0, 0.0], "gt_rect": [[1, 2, 3, 4], []]}, "s") == [(1, (1.0, 2.0, 3.0, 4.0)), (0, None)]

def test_ood_explore_center_hit(tmp_path):
    sys.path.insert(0, str(ROOT / "scripts/experiments"))
    import w11_ood_explore as ox
    d = tmp_path / "s"
    wr(d / "images.csv", ["image_id", "source", "group", "frame", "width", "height", "exist"], [["0", "a", "g1", 0, 1920, 1080, 1], ["1", "a", "g2", 0, 1920, 1080, 1]])
    wr(d / "gt.csv.gz", ["image_id", "x", "y", "w", "h"], [["0", 100, 100, 20, 20], ["1", 500, 500, 20, 20]], gz=True)
    wr(d / "preds.csv.gz", ["image_id", "cls", "conf", "x", "y", "w", "h"], [["0", 3, 0.6, 80, 80, 60, 60], ["1", 2, 0.1, 500, 500, 20, 20]], gz=True)
    r = ox.explore(d)
    assert r["center_hit_at_0.25"] == {"count": 1, "frac": 0.5, "top_class": {"Helicopter": 1}}
    assert r["size_ratio_pred_over_gt"]["median"] == 3.0 and r["best_iou_any_conf"]["frac_ge_0.5"] == 0.5
