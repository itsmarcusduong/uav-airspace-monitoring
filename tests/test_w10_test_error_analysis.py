import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts/experiments"))
import w10_test_error_analysis as analysis  # noqa: E402


def video(cls, gt, dets):
    return {
        "video_id": "V_TEST_001",
        "class_name": analysis.wm.CLASSES[cls],
        "cls": cls,
        "frames": 10,
        "gt": gt,
        "dets": dets,
    }


def detection(cls, conf, x=0):
    return {"frame": 0, "cls": cls, "conf": conf, "x": x, "y": 0, "w": 10, "h": 10}


@pytest.mark.parametrize(
    ("gt", "dets", "category", "max_iou", "nearest_class", "already_matched"),
    [
        ({}, [detection(2, 0.9)], "no_gt_box_in_frame", None, None, False),
        (
            {0: (0, 0, 10, 10)},
            [detection(2, 0.9, x=4.285714)],
            "drone_localization_iou_0.39_to_0.48",
            0.4,
            "Drone",
            False,
        ),
        (
            {0: (0, 0, 10, 10)},
            [detection(2, 0.9, x=7)],
            "drone_localization_iou_below_0.3",
            0.1765,
            "Drone",
            False,
        ),
        (
            {0: (0, 0, 10, 10)},
            [detection(0, 0.9), detection(2, 0.8)],
            "duplicate_over_matched_airplane",
            1.0,
            "Airplane",
            True,
        ),
    ],
)
def test_unmatched_drone_error_retains_maximum_gt_iou(
    gt, dets, category, max_iou, nearest_class, already_matched
):
    rows = analysis.errors_for_video(video(0 if nearest_class == "Airplane" else 2, gt, dets))
    error = next(row for row in rows if row["target"] == "Drone")

    assert error["source"] == "nen"
    if max_iou is None:
        assert error["max_gt_iou"] is None
    else:
        assert error["max_gt_iou"] == pytest.approx(max_iou)
    assert error["nearest_gt_class"] == nearest_class
    assert error["nearest_gt_already_matched"] is already_matched
    assert analysis.unmatched_drone_category(error) == category
