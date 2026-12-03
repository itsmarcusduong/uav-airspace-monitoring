"""W11 (#185, #186, #187): feature freeze, bien doi do ben, so sanh ghep cap, ap luat benchmark - du lieu tong hop / ket qua da luu."""
import json
import shutil
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
for sub in ("scripts/experiments", "scripts/kaggle", "scripts/alert", "scripts/pipeline"):
    sys.path.insert(0, str(ROOT / sub))

import w11_freeze as fz  # noqa: E402
import w11_perturb as pt  # noqa: E402


# ----------------------------------------------------------------------------- freeze
def test_repo_matches_freeze():
    assert fz.check() == [], "phan da khoa (W11_PLAN muc A) bi doi: can ADR va cap nhat freeze_w11.json trong cung PR"


def _copy_frozen(tmp: Path) -> Path:
    for p in fz.frozen_files():
        d = tmp / p.relative_to(ROOT); d.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(p, d)
    (tmp / fz.FREEZE).parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / fz.FREEZE, tmp / fz.FREEZE)
    return tmp


def test_freeze_detects_change_and_ignores_crlf(tmp_path):
    r = _copy_frozen(tmp_path)
    assert fz.check(r) == []
    cfg = r / "configs/alert_e1.yaml"
    cfg.write_bytes(cfg.read_bytes().replace(b"\n", b"\r\n"))          # Windows checkout: van PASS
    assert fz.check(r) == []
    cfg.write_text(cfg.read_text(encoding="utf-8").replace("conf_min: 0.25", "conf_min: 0.30"), encoding="utf-8")
    d = fz.check(r)
    assert len(d) == 1 and d[0].startswith("configs/alert_e1.yaml")
    (r / "scripts/alert/new_rule.py").write_text("x = 1\n", encoding="utf-8")
    assert any("new_rule.py" in x and "moi" in x for x in fz.check(r))


def test_freeze_records_model_and_detector():
    f = json.loads((ROOT / fz.FREEZE).read_text(encoding="utf-8"))
    assert f["model"]["weights_sha256"].startswith("a3de1e01")
    assert f["detector"]["conf"] == 0.1 and f["detector"]["nms_iou"] == 0.5 and f["detector"]["imgsz"] == 640
    assert f["ultralytics"] == "8.4.183"


# ----------------------------------------------------------------------------- bien doi
@pytest.fixture
def frame():
    return np.random.default_rng(0).integers(0, 256, (512, 640, 3), dtype=np.uint8)


def test_levels_registered_before_run():
    assert list(pt.LEVELS) == ["clean", "res_050", "res_025", "dark_050", "dark_025", "blur_s1", "blur_s2",
                               "noise_s5", "noise_s15", "jpeg_q50", "jpeg_q20"]


def test_clean_is_identity(frame):
    assert pt.apply(frame, "clean") is frame


@pytest.mark.parametrize("code", [c for c in pt.LEVELS if c != "clean"])
def test_shape_dtype_and_change(frame, code):
    out = pt.apply(frame, code, "V_DRONE_001", 7)
    assert out.shape == frame.shape and out.dtype == np.uint8
    assert not np.array_equal(out, frame)


def test_dark_scales_values(frame):
    out = pt.apply(frame, "dark_050")
    assert np.array_equal(out, np.clip(np.rint(frame.astype(np.float32) * 0.5), 0, 255).astype(np.uint8))


def test_noise_deterministic_per_video_frame(frame):
    a = pt.apply(frame, "noise_s15", "V_A", 3); b = pt.apply(frame, "noise_s15", "V_A", 3); c = pt.apply(frame, "noise_s15", "V_A", 4)
    assert np.array_equal(a, b) and not np.array_equal(a, c)


def test_stronger_level_degrades_more(frame):
    smooth = np.full((512, 640, 3), 128, np.uint8); smooth[200:260, 300:380] = 255
    for weak, strong in (("res_050", "res_025"), ("blur_s1", "blur_s2"), ("jpeg_q50", "jpeg_q20")):
        e = [np.abs(pt.apply(smooth, c).astype(int) - smooth).mean() for c in (weak, strong)]
        assert e[1] > e[0], (weak, strong, e)


def test_stream_keeps_order(frame):
    out = list(pt.stream(iter([frame, frame]), "noise_s5", "V_A"))
    assert np.array_equal(out[0], pt.apply(frame, "noise_s5", "V_A", 0)) and np.array_equal(out[1], pt.apply(frame, "noise_s5", "V_A", 1))


# ----------------------------------------------------------------------------- so sanh ghep cap (ket qua run 24 da luu)
RUN24 = ROOT / "results/W10/kaggle_run_24/w10_test"


@pytest.mark.skipif(not (RUN24 / "ap_preds.csv.gz").is_file(), reason="thieu ket qua run 24")
def test_paired_identical_copy_has_zero_delta(tmp_path):
    import w11_robust_metrics as rm
    run = tmp_path / "w11_robust"; run.mkdir()
    for c in ("clean", "jpeg_q20"):
        (run / c).symlink_to(RUN24, target_is_directory=True)
    assert rm.main(["--run", str(run), "--out", str(tmp_path / "out"), "--bootstrap", "30"]) == 0
    s = json.loads((tmp_path / "out/robustness_summary.json").read_text(encoding="utf-8"))
    assert s["gate_clean_vs_run24"]["pass"]
    pr = s["codes"]["jpeg_q20"]["paired"]
    for k, x in pr.items():
        if x["delta_ci95"] is not None:
            assert x["delta_ci95"] == [0.0, 0.0] and x["significant_degradation"] is False, k


# ----------------------------------------------------------------------------- benchmark
def test_rss_slope(tmp_path):
    import w11_bench_select as wb
    mem = [{"minute": m, "rss_mb": 1000 + 0.5 * m} for m in range(0, 61, 5)]
    (tmp_path / "summary.json").write_text(json.dumps({"memory_samples": mem}), encoding="utf-8")
    assert wb.rss_slope(tmp_path) == pytest.approx(0.5)


def test_bench_needs_three_reps(tmp_path):
    import w11_bench_select as wb
    (tmp_path / "w11_C0_rep1").mkdir()
    with pytest.raises(SystemExit):
        wb.decide(tmp_path)


def test_notebooks_and_jobs_registered():
    import actions_kaggle_run as ak
    for job, nb in (("run25_robust", "w11_run25_robust.ipynb"), ("run26_bench", "w11_run26_bench.ipynb"), ("run27_ood", "w11_run27_ood.ipynb")):
        assert ak.JOBS[job]["notebook"] == nb
        src = "".join("".join(c["source"]) for c in json.loads((ROOT / "scripts/kaggle/notebooks" / nb).read_text(encoding="utf-8"))["cells"])
        assert "w11_freeze.py" in src and "PASS w11" in src and 'COMMIT = ""' in src
    wf = (ROOT / ".github/workflows/kaggle_run.yml").read_text(encoding="utf-8")
    assert "run25_robust" in wf and "run26_bench" in wf and "run27_ood" in wf
