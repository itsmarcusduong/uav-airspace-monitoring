"""W12 run 28: tracker BoT-SORT boc de nhan frame hien tai; B0 dung dung BYTETracker nhu e1pipe (du lieu tong hop, khong GPU)."""
import sys
from pathlib import Path

import numpy as np
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
for sub in ("scripts/kaggle", "scripts/pipeline", "scripts/alert"):
    sys.path.insert(0, str(ROOT / sub))
pytest.importorskip("ultralytics")
import e1pipe  # noqa: E402
import w12_ablation as ab  # noqa: E402


def _cfg(name):
    return yaml.safe_load((ROOT / f"configs/{name}").read_text(encoding="utf-8"))


def _frames(n=12, w=640, h=512):
    rng = np.random.default_rng(0)
    base = rng.integers(0, 255, (h, w, 3), dtype=np.uint8)
    for k in range(n):
        yield np.roll(base, k, axis=1)


def _det(k):
    return np.array([[100 + 3 * k, 100, 140 + 3 * k, 130, 0.9, 0]], np.float32)


def test_codes_one_factor():
    b0 = ab.CODES["B0"]
    for c, v in ab.CODES.items():
        assert sum(x != y for x, y in zip(v, b0)) <= 1, c
    assert ab.CODES["B0"] == (0.5, False, "configs/tracker_bytetrack_e1.yaml")


def test_bytetrack_same_as_e1pipe():
    holder = ab.FrameHolder(lambda f: None)
    t_ab = ab.make_tracker(_cfg("tracker_bytetrack_e1.yaml"), holder)
    from ultralytics.utils import IterableSimpleNamespace
    t_ref = e1pipe.make_tracker(IterableSimpleNamespace(**_cfg("tracker_bytetrack_e1.yaml")))
    assert type(t_ab) is type(t_ref)
    for k in range(10):
        assert e1pipe.track_step(t_ab, _det(k), 640, 512) == e1pipe.track_step(t_ref, _det(k), 640, 512)


def test_botsort_receives_current_frame():
    seen = []
    holder = ab.FrameHolder(lambda f: _det(len(seen)))
    tr = ab.make_tracker(_cfg("tracker_botsort_e1.yaml"), holder)
    assert isinstance(tr, ab.ImgTracker)
    orig = tr.t.update

    def spy(results, img=None, **kw):
        seen.append(img)
        return orig(results, img, **kw)

    tr.t.update = spy
    ids = []
    for k, fr in enumerate(_frames()):
        det = holder(fr)
        rows = e1pipe.track_step(tr, det, 640, 512)
        assert seen[-1] is fr
        ids += [r["id"] for r in rows]
    assert ids and len(set(ids)) == 1                  # mot doi tuong di chuyen deu -> mot ID


def test_main_rejects_partial_codes(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["x", "--data-root", str(tmp_path), "--tools", str(ROOT), "--weights", str(tmp_path / "w.pt"),
                                      "--out", str(tmp_path), "--codes", "B0", "P0"])
    with pytest.raises(SystemExit, match="du B0 P0 P1 T1"):
        ab.main()


def test_w12_notebooks_parse_and_fill():
    import ast
    import json as _json
    import actions_kaggle_run as ak
    for n, vals in (("w12_run28_ablation.ipynb", {"COMMIT": "a" * 40, "RUNNER": "github-actions"}),
                    ("w12_run29_uavdb.ipynb", {"COMMIT": "a" * 40, "RUNNER": "github-actions", "SPLIT": "test", "CONFIG": "U2"})):
        nb = _json.loads((ROOT / "scripts/kaggle/notebooks" / n).read_text(encoding="utf-8"))
        out = ak.fill_notebook(nb, vals)
        for c in out["cells"]:
            if c["cell_type"] == "code":
                src = c["source"] if isinstance(c["source"], str) else "".join(c["source"])
                ast.parse("\n".join(l for l in src.splitlines() if not l.lstrip().startswith("!")))
        assert n.replace(".ipynb", "") in {v["notebook"].replace(".ipynb", "") for v in ak.JOBS.values()}
    m = ak.kernel_metadata("run28_ablation", "minhquangdng/e1-w9-run28-ablation")
    assert "minhquangdng/e1-svanstrom-raw" in m["dataset_sources"] and m["enable_gpu"]


def test_tools_bundle_includes_w12_inputs():
    import make_tools_bundle as mb
    assert "configs/tracker_botsort_e1.yaml" in mb.INCLUDE and "results/W12/uavdb/uavdb_selection.json" in mb.INCLUDE
