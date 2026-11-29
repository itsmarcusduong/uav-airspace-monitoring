#!/usr/bin/env python3
"""W10-03 (#159): ghi mo hinh duoc chon cho test TU quyet dinh tren val (ADR-0011 muc 4), truoc khi mo test.

Giao thuc test muc 1.3: truoc khi mo test, ghi ten mo hinh, seed/checkpoint, SHA-256 weights va quyet dinh chon. Tep ra
duoc commit; notebook run 24 doc tep nay trong dataset tools va chi dung weights co dung SHA-256.

    python scripts/experiments/w10_test_model_choice.py --decision results/W10/hn/hn_decision.json \
        --run22 results/W10/kaggle_run_22 --out data/manifests/test_model_choice.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
V1 = {"model": "e1-yolo-v1", "experiment": "yolo11n_640_s20261030", "seed": 20261030,
      "weights_sha256": "a3de1e0195e4380aac497612296ed57f67e41ceb5ae3314e82a5ad66b125ef8a", "kaggle_kernel": "minhquangdng/e1-w5-run13"}


def choose(decision: dict, run22: Path | None, kernel22: str) -> dict:
    if not decision["choose_hn"]:
        return dict(V1)
    s = int(decision["representative_seed"])
    if run22 is None:
        raise SystemExit("chon -hn: can --run22 de doc SHA-256 weights cua seed dai dien")
    inp = json.loads((run22 / f"w10_hn_s{s}_val" / "inputs.json").read_text(encoding="utf-8"))
    return {"model": "e1-yolo-v1-hn", "experiment": f"yolo11n_640_hn_s{s}", "seed": s, "weights_sha256": inp["weights_sha256"],
            "kaggle_kernel": kernel22}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--decision", type=Path, required=True, help="hn_decision.json cua w10_hn_select.py")
    ap.add_argument("--run22", type=Path, default=None)
    ap.add_argument("--kernel22", default="minhquangdng/e1-w9-run22-hn", help="notebook Kaggle chua best.pt cua run 22")
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    d = json.loads(a.decision.read_text(encoding="utf-8"))
    ch = choose(d, a.run22, a.kernel22)
    rel = a.decision.resolve()
    out = {**ch, "rule": d.get("rule", ""), "choose_hn": d["choose_hn"],
           "decision_file": rel.relative_to(ROOT).as_posix() if rel.is_relative_to(ROOT) else rel.as_posix(),
           "decision_sha256": hashlib.sha256(a.decision.read_bytes()).hexdigest(),
           "note": "chon chi dua tren val (ADR-0003, ADR-0011 muc 4); test chua mo khi ghi tep nay"}
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{out['model']} seed {out['seed']} weights {out['weights_sha256'][:12]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
