"""W10-01: job AirBirds (run 23) tren zip tong hop phuc vu qua HTTP Range gia, detector gia; khong ghi anh ra dia/dau ra."""
import csv
import io
import json
import subprocess
import sys
import zipfile
from pathlib import Path

import shutil

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
for sub in ("scripts/dataset", "scripts/kaggle", "scripts/pipeline", "scripts/alert"):
    sys.path.insert(0, str(ROOT / sub))
cv2 = pytest.importorskip("cv2")
import airbirds_index as ai  # noqa: E402
import w10_neg_airbirds as nb  # noqa: E402


class Resp(io.BytesIO):
    def __init__(self, data, headers, url):
        super().__init__(data); self.headers = headers; self.status = 206; self._u = url

    def geturl(self):
        return self._u

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def hf_server(files: dict, log: list):
    def opener(req, timeout=0):
        name = req.full_url.rsplit("/", 1)[1]; blob = files[name]; rng = req.headers["Range"][6:]
        log.append((req.full_url, rng))
        if rng.startswith("-"):
            s = len(blob) - int(rng[1:]); e = len(blob) - 1
        else:
            a, b = rng.split("-"); s = int(a); e = int(b) if b else len(blob) - 1
        e = min(e, len(blob) - 1)
        return Resp(blob[s:e + 1], {"Content-Range": f"bytes {s}-{e}/{len(blob)}"}, "https://cdn.example/" + name)
    return opener


def png(v):
    im = np.full((1080, 1920, 3), v, np.uint8)
    return cv2.imencode(".png", im)[1].tobytes()


def test_geometry_and_bird_match():
    assert nb.crop_box(1920, 1080) == (285, 0, 1350, 1080)
    # chim o tam anh goc, 19x10 px -> trong khung 640x512 sau crop
    boxes, n = nb.yolo_to_frame("0 0.5 0.5 0.01 0.01\n0 0.01 0.5 0.01 0.01\n")
    assert n == 2 and len(boxes) == 1                                   # hop thu hai nam ngoai vung cat
    b = boxes[0]
    assert b[0] == pytest.approx((960 - 9.6 - 285) * 640 / 1350) and b[2] == pytest.approx(19.2 * 640 / 1350)
    assert nb.birds_called_drone([b], [b]) == 1 and nb.birds_called_drone([b], [(0, 0, 5, 5)]) == 0


def test_job_end_to_end(tmp_path, monkeypatch):
    import e1pipe
    monkeypatch.setattr(sys, "path", sys.path.copy())
    names = [f"images0/D01_20210222150209_{f:07d}.png" for f in range(0, 60, 5)] + \
            [f"images0/D01_20210222170000_{f:07d}.png" for f in (0, 5, 10, 15)] + ["images0/0000001.png"]
    zb = io.BytesIO()
    with zipfile.ZipFile(zb, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("images0/", b"")
        for i, n in enumerate(names):
            z.writestr(n, png(40 + i))
    lb = io.BytesIO()
    with zipfile.ZipFile(lb, "w") as z:
        for n in names:
            z.writestr("labels0/" + Path(n).stem + ".txt", "0 0.5 0.5 0.0105 0.0185\n" if "150209" in n else "")
    log = []
    monkeypatch.setattr(ai.urllib.request, "urlopen", hf_server({"images0.zip": zb.getvalue(), "labels0.zip": lb.getvalue()}, log))
    tools = tmp_path / "tools"
    subprocess.run([sys.executable, str(ROOT / "scripts/kaggle/make_tools_bundle.py"), "--out", str(tools)], capture_output=True)
    idx = tools / "data/manifests/airbirds"
    assert ai.main(["index", "--parts", "0", "--out", str(idx)]) == 0
    ch = list(csv.DictReader((idx / "airbirds_chains_v1.csv").open()))
    with (idx / "airbirds_keep_v1.csv").open("w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["chain_id", "keep"]); w.writerows([[c["chain_id"], "True"] for c in ch])

    class FakeDet:                                       # Drone trung dung hop chim o giua khung
        def __init__(self, *a, **k):
            pass

        def __call__(self, frame):
            b = nb.yolo_to_frame("0 0.5 0.5 0.0105 0.0185")[0][0]
            return np.array([[b[0], b[1], b[0] + b[2], b[1] + b[3], 0.9, 2]], np.float32)
    monkeypatch.setattr(e1pipe, "UltralyticsDetector", FakeDet)
    wt = tmp_path / "best.pt"; wt.write_bytes(b"w")
    import hashlib
    sha = hashlib.sha256(b"w").hexdigest()
    out = tmp_path / "out"
    assert nb.main(["--tools", str(tools), "--model", f"v1={wt}:{sha}", "--parts", "0", "--out", str(out), "--commit", "t"]) == 0
    ev = out / "w10_neg_airbirds"
    st = json.loads((ev / "stage_status.json").read_text())
    assert all(v.get("status", "OK") == "OK" for k, v in st.items() if k != "labels"), st
    s = json.loads((ev / "neg_summary.json").read_text())["models"]["v1"]
    assert s["main_ge10"]["chains"] == 1 and s["main_ge10"]["frames"] == 12 and s["sens_part0_ge3"]["frames"] == 16 and s["sens_part0_ge10"]["frames"] == 12
    assert s["main_ge10"]["bird_boxes_in_crop"] == 12 and s["main_ge10"]["bird_boxes_called_drone_iou03"] == 12
    assert s["main_ge10"]["exploratory"]["drone_boxes_with_bird_center"] == 12 and (ev / "drone_dets.csv.gz").is_file()
    assert s["main_ge10"]["R1"]["false_alerts"] >= 1 and s["main_ge10"]["R1"]["closed_at_eof"] >= 1
    # khong co anh trong dau ra; anh doc qua CDN sau lan dau
    assert not [p for p in out.rglob("*") if p.suffix.lower() in (".png", ".jpg", ".mp4")]
    assert sum(u.startswith("https://cdn.example/") for u, _ in log) > sum(u.startswith("https://huggingface.co/") for u, _ in log)
    with pytest.raises(SystemExit):
        nb.main(["--tools", str(tools), "--model", f"v1={wt}:{sha}", "--parts", "0", "--out", str(out)])
    # chan doan run 23b: chi toa do hop, khong anh
    import w10_airbirds_diag as dg
    shutil.copy(ROOT / "scripts/kaggle/w10_airbirds_diag.py", tools / "scripts/kaggle/w10_airbirds_diag.py")
    assert dg.main(["--tools", str(tools), "--weights", str(wt), "--weights-sha", sha, "--chains", "2", "--out", str(tmp_path / "d")]) == 0
    rows = list(csv.DictReader((tmp_path / "d/w10_airbirds_diag/detections.csv").open()))
    assert rows and rows[0]["cls"] == "2" and 285 <= int(rows[0]["orig_x1"]) <= 1635
    assert not [p for p in (tmp_path / "d").rglob("*") if p.suffix in (".png", ".jpg")]


def test_crc_mismatch_raises():
    z = io.BytesIO()
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as f:
        f.writestr("a.png", b"x" * 100)
    blob = z.getvalue(); zi = zipfile.ZipFile(io.BytesIO(blob)).getinfo("a.png")
    rz = nb.RemoteZip("https://h/images0.zip", opener=hf_server({"images0.zip": blob}, []))
    e = {"name": "a.png", "offset": zi.header_offset, "csize": zi.compress_size, "method": 8, "crc32": f"{zi.CRC:08x}"}
    assert rz.entry(e) == b"x" * 100
    with pytest.raises(ValueError):
        rz.entry({**e, "crc32": "00000000"})


def test_mask_osd_and_bird_center():
    im = np.zeros((1080, 1920, 3), np.uint8); im[80:, :] = 200; im[10:40, 100:500] = 255     # chu OSD trang tren nen toi
    out = nb.mask_osd(im, (0, 0, 620, 80))
    assert (out[0:80, 0:620] == 200).all() and (im[10:40, 100:500] == 255).all()              # khong sua anh goc
    assert nb.mask_osd(im, None) is im
    birds = [(100.0, 100.0, 4.0, 4.0)]
    assert nb.drones_with_bird_center(birds, [(90.0, 90.0, 30.0, 30.0), (300.0, 300.0, 20.0, 20.0)]) == 1
    assert nb.birds_called_drone(birds, [(90.0, 90.0, 30.0, 30.0)]) == 0                       # IoU < 0,3 du cung con chim
