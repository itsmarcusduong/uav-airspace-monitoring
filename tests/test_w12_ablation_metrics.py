"""w12_ablation_metrics: bien the giong het B0 -> Delta 0, khong co y nghia; cong khong dat -> khong bao bien the.
Dung evidence run 24 lam du lieu (chi de thu logic, khong phai val)."""
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "experiments"))
import w12_ablation_metrics as am  # noqa: E402

RUN24 = ROOT / "results/W10/kaggle_run_24/w10_test"


@pytest.fixture(scope="module")
def run(tmp_path_factory):
    if not (RUN24 / "ap_preds.csv.gz").is_file():
        pytest.skip("thieu evidence run 24")
    d = tmp_path_factory.mktemp("abl") / "w12_ablation"
    for c in ("B0", "P0", "P1", "T1"):
        shutil.copytree(RUN24, d / c, ignore=shutil.ignore_patterns("frames", "metrics", "demo"))
    return d


def test_identical_variants(run):
    res = am.summarize(run, n=30, run17=RUN24)
    assert res["gate_B0_vs_run17"]["pass"]
    for c in ("P0", "P1", "T1"):
        for k, x in res["variants"][c]["delta"].items():
            if x["delta"] is not None:
                assert x["delta"] == 0 and x["significant"] is False, (c, k)
    a0 = res["variants"]["A0"]["delta"]
    assert set(a0) == {"event_recall", "fa_per_hour_nondrone"}
    assert res["bootstrap"]["seed"] == 20261206


def test_gate_fail_reports_nothing(run, tmp_path):
    bad = tmp_path / "w12_ablation"
    shutil.copytree(run, bad)
    t = next((bad / "B0" / "tracks" / "tracker_bytetrack_e1").glob("*.csv"))
    lines = t.read_text(encoding="utf-8").splitlines()
    t.write_text("\n".join(lines[:1]) + "\n", encoding="utf-8")         # xoa het track mot video
    res = am.summarize(bad, n=5, run17=RUN24)
    assert not res["gate_B0_vs_run17"]["pass"] and "variants" not in res


def test_flag_directions():
    assert am.flag("idsw_per_1000_gt_frames", [-2.0, -0.5], -1.0)["direction"] == "better"
    assert am.flag("AP50_Drone", [-0.2, -0.01], -0.1)["direction"] == "worse"
    assert am.flag("mAP50_95", [0.001, 0.009], 0.005)["tie"] is True
    assert am.flag("AP50_Drone", [-0.01, 0.02], 0.005)["significant"] is False
