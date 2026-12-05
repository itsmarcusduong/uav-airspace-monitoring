"""W12 run 29 (UAVDB): o chia, gop NMS, luat chon B.4 va bao test ghep cap theo nhom (du lieu tong hop + du doan run 27d)."""
import json
import shutil
import sys
import zipfile
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
for sub in ("scripts/kaggle", "scripts/experiments"):
    sys.path.insert(0, str(ROOT / sub))
import w11_ood as ood  # noqa: E402
import w12_uavdb as uj  # noqa: E402
import w12_uavdb_select as us  # noqa: E402

R27D = ROOT / "results/W11/kaggle_run_27d/w11_ood/uavdb"


def test_tile_origins_cover_and_plan():
    o = uj.tile_origins(1920, 1080)
    assert len(o) == 8 and {x for x, _ in o} == {0, 427, 853, 1280} and {y for _, y in o} == {0, 440}
    assert len(uj.tile_origins(1440, 1080)) == 6
    assert uj.tile_origins(600, 500) == [(0, 0)]
    for W, H in ((1920, 1080), (1440, 1080), (3840, 2160)):
        oo = uj.tile_origins(W, H)
        xs = sorted({x for x, _ in oo}); ys = sorted({y for _, y in oo})
        assert xs[-1] + 640 == W and ys[-1] + 640 == H
        assert all(b - a <= 640 - 64 for a, b in zip(xs, xs[1:])) and all(b - a <= 640 - 64 for a, b in zip(ys, ys[1:]))


def test_merge_nms_same_class_only():
    pytest.importorskip("torchvision")
    b = np.array([[0, 0, 10, 10, 0.9, 0], [1, 1, 10, 10, 0.8, 0], [1, 1, 10, 10, 0.7, 1], [50, 50, 60, 60, 0.6, 0]], np.float32)
    m = uj.merge_nms(b)
    assert m.shape[0] == 3 and list(m[:, 4]) == pytest.approx([0.9, 0.7, 0.6])
    assert uj.merge_nms(np.zeros((0, 6), np.float32)).shape == (0, 6)


class _Boxes:
    def __init__(self, a):
        self.xyxy, self.conf, self.cls = a[:, :4], a[:, 4], a[:, 5]

    def cpu(self):
        return self

    def numpy(self):
        return self

    def __len__(self):
        return len(self.conf)


class FakeModel:
    """Tra mot hop Drone o giua moi anh/o dau vao."""
    def __init__(self):
        self.calls = []

    def predict(self, img, imgsz, **kw):
        h, w = img.shape[:2]; self.calls.append((w, h, imgsz))
        return [type("R", (), {"boxes": _Boxes(np.array([[w / 2 - 5, h / 2 - 5, w / 2 + 5, h / 2 + 5, 0.9, 0]], np.float32))})()]


def test_predict_tiles_shift_to_original():
    pytest.importorskip("torchvision")
    m = FakeModel(); img = np.zeros((1080, 1920, 3), np.uint8)
    b = uj.predict(m, img, uj.CONFIGS["U2"], "cpu")
    assert len(m.calls) == 8 and all(c == (640, 640, 640) for c in m.calls)
    centers = sorted(((x1 + x2) / 2, (y1 + y2) / 2) for x1, y1, x2, y2, *_ in b)
    assert (320.0, 320.0) in centers and (1600.0, 760.0) in centers
    m2 = FakeModel(); uj.predict(m2, img, uj.CONFIGS["U1"], "cpu")
    assert m2.calls == [(1920, 1080, 1280)]


def _zip(tmp: Path, split: str, n: int = 4) -> Path:
    import cv2
    z = tmp / "datasets.zip"
    with zipfile.ZipFile(z, "w") as zf:
        for k in range(n):
            ok, enc = cv2.imencode(".jpg", np.zeros((1080, 1920, 3), np.uint8)); assert ok
            zf.writestr(f"datasets/{split}/d9c{k % 2}_{k}.jpg", enc.tobytes())
            zf.writestr(f"datasets/{split}/d9c{k % 2}_{k}.txt", "0 0.5 0.5 0.01 0.01\n")
        zf.writestr("datasets/test/d1c1_0.jpg", b"x"); zf.writestr("datasets/test/d1c1_0.txt", "0 0.5 0.5 0.1 0.1\n")
    return z


def test_plan_uavdb_split_val(tmp_path):
    with zipfile.ZipFile(_zip(tmp_path, "val")) as z:
        v = ood.plan_uavdb(z, "val"); t = ood.plan_uavdb(z, "test")
    assert len(v) == 4 and {i["group"] for i in v} == {"d9c0", "d9c1"} and len(t) == 1


def test_run_config_writes_metrics(tmp_path):
    pytest.importorskip("torchvision"); pytest.importorskip("cv2")
    with zipfile.ZipFile(_zip(tmp_path, "val")) as z:
        items = ood.plan_uavdb(z, "val")
        st = uj.run_config("U2", uj.CONFIGS["U2"], z, items, FakeModel(), tmp_path / "U2", "cpu", ood)
    assert st["status"] == "OK" and st["images"] == 4 and st["AP50_Drone"] is not None and st["p95_ms"] > 0
    assert (tmp_path / "U2" / "timing.csv.gz").is_file() and not list((tmp_path / "U2").glob("*.jpg"))


def _fake_val(tmp: Path, aps: dict, thr: dict) -> Path:
    if not (R27D / "preds.csv.gz").is_file():
        pytest.skip("thieu run 27d")
    v = tmp / "w12_uavdb_val"
    for c in us.ORDER:
        d = v / c; shutil.copytree(R27D, d, ignore=shutil.ignore_patterns("inventory.json"))
        m = json.loads((d / "ood_metrics.json").read_text(encoding="utf-8"))
        (d / "timing_summary.json").write_text(json.dumps({"images": 1, "throughput_img_s": thr[c], "p50_ms": 10.0, "p95_ms": 20.0}))
    return v


def test_select_tie_keeps_u0(tmp_path):
    v = _fake_val(tmp_path, {}, {"U0": 60.0, "U1": 30.0, "U2": 16.0})
    r = us.select(v, R27D / "images.csv")
    assert r["choice"] == "U0" and r["run_test"] is False            # ba cau hinh giong het -> hoa
    assert r["shared_groups_val_test"] == r["val_groups"]


def test_select_nfr1_excludes(tmp_path):
    v = _fake_val(tmp_path, {}, {"U0": 10.0, "U1": 30.0, "U2": 12.0})
    r = us.select(v)
    assert r["candidates"]["U0"]["nfr1_pass"] is False and r["choice"] == "U1"


def test_report_identical_is_zero(tmp_path):
    if not (R27D / "preds.csv.gz").is_file():
        pytest.skip("thieu run 27d")
    t = tmp_path / "w12_uavdb_test"; shutil.copytree(R27D, t / "U1")
    r = us.report(t, R27D, n=50)
    assert r["delta_AP50_Drone"] == 0 and r["ci95_by_group"] == [0.0, 0.0] and r["groups"] == 5
