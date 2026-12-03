"""W11: chay ham main cua job Kaggle run 25 (do ben) va run 26 (benchmark test, do tre xuong dia) voi video tong hop, model gia."""
import csv
import gzip
import hashlib
import json
import shutil
import subprocess
import sys
import types
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
pytestmark = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="can ffmpeg")
VIDS = [("V_DRONE_901", "Drone"), ("V_BIRD_902", "Bird"), ("V_AIRPLANE_903", "Airplane")]
N = 40


def write(p: Path, rows, fields):
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields); w.writeheader(); w.writerows(rows)


def box_at(f):
    x = 200 + 3 * f
    return x, 240.0, x + 20, 256.0


class FakeDet:
    def __init__(self, *a, **k):
        self.f = 0

    def __call__(self, frame):
        x1, y1, x2, y2 = box_at(self.f % N); self.f += 1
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
        self.n = 0

    def predict(self, frame, **kw):
        assert frame.shape == (512, 640, 3) and frame.dtype == np.uint8
        k = self.n; self.n += 10
        return [types.SimpleNamespace(boxes=FakeBoxes(k % N, 2 if (k // N) % 2 == 0 else 1))]


@pytest.fixture()
def env(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "path", sys.path.copy())
    for sub in ("scripts/pipeline", "scripts/alert", "scripts/kaggle", "scripts/experiments"):
        sys.path.insert(0, str(ROOT / sub))
    import e1pipe
    import torch
    import ultralytics
    import w3_export_yolo
    import w11_freeze
    tools = tmp_path / "tools"
    subprocess.run([sys.executable, str(ROOT / "scripts/kaggle/make_tools_bundle.py"), "--out", str(tools)], capture_output=True)
    assert (tools / "data/manifests/freeze_w11.json").is_file() and (tools / "scripts/pipeline/static/index.html").is_file()
    assert w11_freeze.check(tools) == [], "bundle tools phai mang du tep da khoa"
    data = tmp_path / "raw/Data/Video_V"; data.mkdir(parents=True)
    sums, audit = [], []
    for v, c in VIDS:
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=640x512:rate=30", "-frames:v", str(N),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", str(data / f"{v}.mp4")], check=True)
        (data / f"{v}_LABELS.mat").write_bytes(v.encode())
        for p in (data / f"{v}.mp4", data / f"{v}_LABELS.mat"):
            h = hashlib.sha256(p.read_bytes()).hexdigest()
            sums.append({"relative_path": f"Data/Video_V/{p.name}", "expected": h, "actual": h, "status": "OK"})
        audit.append({"video_id": v, "frames_decoded": N})
    write(tools / "results/W02/kaggle_run_01/checksum_verification.csv", sums, ["relative_path", "expected", "actual", "status"])
    write(tools / "results/W02/kaggle_run_01/annotation_audit.csv", audit, ["video_id", "frames_decoded"])
    write(tools / "data/manifests/test_manifest_v1.csv", [{"video_id": v, "class_name": c, "include": "True"} for v, c in VIDS[:2]]
          + [{"video_id": VIDS[2][0], "class_name": "Airplane", "include": "False"}], ["video_id", "class_name", "include"])
    write(tools / "results/W08/kaggle_run_17/w8_run17/meta.csv", [{"video_id": v, "class_name": c} for v, c in VIDS], ["video_id", "class_name"])
    wt = tmp_path / "best.pt"; wt.write_bytes(b"fake")
    ch = json.loads((tools / "data/manifests/test_model_choice.json").read_text())
    ch["weights_sha256"] = hashlib.sha256(b"fake").hexdigest()
    (tools / "data/manifests/test_model_choice.json").write_text(json.dumps(ch))
    monkeypatch.setattr(w11_freeze, "check", lambda root=None, freeze=None: [])        # manifest/mo hinh gia o tren lam lech freeze
    monkeypatch.setattr(w3_export_yolo, "load_labels", lambda mat: [(box_at(i)[0], 240.0, 20.0, 16.0) for i in range(N)] + [None])
    monkeypatch.setattr(e1pipe, "UltralyticsDetector", FakeDet)
    monkeypatch.setattr(ultralytics, "YOLO", FakeYOLO)
    monkeypatch.setattr(torch.cuda, "is_available", lambda: True)
    monkeypatch.setattr(torch.cuda, "get_device_name", lambda i=0: "fake")
    return types.SimpleNamespace(tools=tools, data=data, wt=wt, out=tmp_path / "out", w11_freeze=w11_freeze)


def test_robustness_job_all_levels(env, monkeypatch):
    import w11_perturb as pt
    import w11_robustness as wr
    base = ["x", "--data-root", str(env.data.parent.parent), "--tools", str(env.tools), "--weights", str(env.wt), "--out", str(env.out), "--commit", "t"]
    monkeypatch.setattr(sys, "argv", base + ["--split", "test", "--codes", "clean", "jpeg_q20"])
    with pytest.raises(SystemExit, match="du cac muc"):
        wr.main()
    monkeypatch.setattr(sys, "argv", base + ["--split", "val", "--max-videos", "2", "--codes", "clean", "noise_s15"])
    assert wr.main() == 0
    monkeypatch.setattr(sys, "argv", base + ["--split", "test"])
    assert wr.main() == 0
    root = env.out / "w11_robust"
    st = json.loads((root / "stage_status.json").read_text())
    assert set(st) == {"freeze", "inputs", *pt.LEVELS} and all(v["status"] == "OK" for v in st.values()), st
    for c in pt.LEVELS:
        m = json.loads((root / c / "metrics/test_metrics.json").read_text())
        assert m["videos"] == 2 and m["point"]["AP50_Drone"] == pytest.approx(0.995)
        assert not (root / c / "frames").exists() and (root / c / "gt").is_dir()
    assert not (root / "_common").exists() and (env.out / "w11_robust_evidence.zip").is_file()
    monkeypatch.setattr(sys, "argv", base + ["--split", "test"])
    with pytest.raises(SystemExit, match="da ton tai"):
        wr.main()
    import w11_robust_metrics as rm                                        # so sanh ghep cap doc duoc dau ra cua job
    assert rm.main(["--run", str(root), "--run24", str(root / "clean/metrics/test_metrics.json"), "--out", str(env.out / "rob"),
                    "--bootstrap", "20"]) == 0
    s = json.loads((env.out / "rob/robustness_summary.json").read_text())
    assert s["gate_clean_vs_run24"]["pass"] and set(s["codes"]) == set(pt.LEVELS)


def test_bench_test_split_latency_to_disk(env, monkeypatch):
    import torch
    import w9_e1pipe_bench as wb
    monkeypatch.setattr(torch.cuda, "is_available", lambda: False)          # cau hinh CPU, khong goi nvidia-smi
    base = ["x", "--data-root", str(env.data.parent.parent), "--tools", str(env.tools), "--weights", str(env.wt),
            "--weights-sha", hashlib.sha256(b"fake").hexdigest(), "--config", "CPU", "--out", str(env.out), "--commit", "t", "--split", "test"]
    monkeypatch.setattr(sys, "argv", base + ["--rep", "1", "--save-outputs", "--latency-to-disk", "--tag", "w11_CPU_rep1"])
    assert wb.main() == 0
    ev = env.out / "w11_CPU_rep1"
    inp = json.loads((ev / "inputs.json").read_text())
    assert inp["split"] == "test" and inp["test_used"] is True and inp["latency_to_disk"] is True and inp["videos"] == 2
    s = json.loads((ev / "summary.json").read_text())
    assert s["frames"] == 2 * N and s["latency_ms"]["frames_measured"] == 2 * N - 30
    with gzip.open(ev / "latency.csv.gz", "rt") as fh:
        assert sum(1 for _ in fh) == 2 * N + 1
    assert [p["lat_rows"] for p in s["per_video"]] == [N, N]
    monkeypatch.setattr(sys, "argv", base + ["--rep", "2", "--tag", "w11_CPU_rep2"])        # duong cu (giu trong RAM) van dung
    assert wb.main() == 0
    with gzip.open(env.out / "w11_CPU_rep2/latency.csv.gz", "rt") as fh:
        assert sum(1 for _ in fh) == 2 * N + 1
    monkeypatch.setattr(env.w11_freeze, "check", lambda root=None, freeze=None: ["configs/alert_e1.yaml: x -> y"])
    monkeypatch.setattr(sys, "argv", base + ["--rep", "3", "--tag", "w11_CPU_rep3"])
    with pytest.raises(SystemExit, match="freeze_w11 lech"):
        wb.main()
