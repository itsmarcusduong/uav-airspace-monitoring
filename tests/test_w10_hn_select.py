"""W10-02 (#158): luat ADR-0011 muc 4 tren so gia."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "experiments"))
import w10_hn_select as hs  # noqa: E402


def _side(m, r, det, ev, drone):
    return {"map_mean": m, "drone_recall": r, "r1_detected": det, "r1_events": ev, "neg": {"drone_frames": drone}}


def test_all_conditions_pass():
    d = hs.decide(_side(0.344, 0.8718, 23, 23, 1000), _side(0.336, 0.855, 23, 23, 700))
    assert d["choose_hn"] and d["conditions"]["4_neg_eval_drone_frames_reduction_ge_30pct"]["reduction"] == 0.3


def test_each_condition_can_fail():
    v1 = _side(0.344, 0.8718, 23, 23, 1000)
    assert not hs.decide(v1, _side(0.333, 0.87, 23, 23, 100))["choose_hn"]            # mAP giam 0,011
    assert not hs.decide(v1, _side(0.344, 0.851, 23, 23, 100))["choose_hn"]           # recall giam 0,0208
    assert not hs.decide(v1, _side(0.344, 0.87, 22, 23, 100))["choose_hn"]            # mat 1 su kien
    assert not hs.decide(v1, _side(0.344, 0.87, 23, 23, 701))["choose_hn"]            # giam 29,9%


def test_v1_map_mean_from_seed_comparison():
    assert hs.v1_map_mean() == 0.34403
