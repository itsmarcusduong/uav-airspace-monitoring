#!/usr/bin/env python3
"""W11-02 (#186): ap luat benchmark co dinh tren test (docs/w11/W11_PLAN.md muc B) len ket qua Kaggle run 26.

    python scripts/experiments/w11_bench_select.py --run results/W11/kaggle_run_26 --out results/W11/benchmark

Thu muc run: w11_C0_rep1 (--save-outputs), w11_C0_rep2, w11_C0_rep3, w11_C0_rep1_stab (60 phut, --latency-to-disk).
- cong tai tao: track log rep 1 khop run 24 >= 99% dong, su kien R1 trung (w9_bench_select.gate_b voi run 24 lam moc);
- NFR1: trung vi 3 lan FPS >= 15 va p95 total <= 500 ms;
- on dinh: RSS phut 60 <= 1,10 x RSS phut 10, khong loi; them do doc RSS (tham do).
"""
from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for sub in ("scripts/experiments", "scripts/alert", "scripts/pipeline"):
    sys.path.insert(0, str(ROOT / sub))
import w9_bench_select as bs  # noqa: E402

RUN24 = ROOT / "results/W10/kaggle_run_24/w10_test"
LOG = logging.getLogger("w11_bench_select")


def rss_slope(stab: Path) -> float | None:
    """Do doc RSS (MB/phut) tu phut 10 toi cuoi, binh phuong toi thieu (tham do, W9 = 1,76)."""
    mem = json.loads((stab / "summary.json").read_text(encoding="utf-8")).get("memory_samples") or []
    pts = [(m["minute"], m["rss_mb"]) for m in mem if m["minute"] >= 10 and m["rss_mb"] > 0]
    if len(pts) < 3:
        return None
    n = len(pts); mx = sum(x for x, _ in pts) / n; my = sum(y for _, y in pts) / n
    den = sum((x - mx) ** 2 for x, _ in pts)
    return round(sum((x - mx) * (y - my) for x, y in pts) / den, 4) if den else None


def decide(run: Path, run24: Path = RUN24) -> dict:
    reps = {int(p.name.rsplit("_rep", 1)[1]): p for p in sorted(run.glob("w11_C0_rep*")) if p.is_dir() and not p.name.endswith("_stab")}
    if sorted(reps) != [1, 2, 3]:
        raise SystemExit(f"can 3 lan do w11_C0_rep1..3, co {sorted(reps)}")
    for k, p in reps.items():
        st = json.loads((p / "stage_status.json").read_text(encoding="utf-8"))
        inp = json.loads((p / "inputs.json").read_text(encoding="utf-8"))
        if st.get("run", {}).get("status") != "OK" or inp.get("split") != "test" or inp.get("config") != "C0":
            raise SystemExit(f"rep {k}: run khong OK hoac khong phai C0 tren test")
    gate = {k.replace("run17", "run24"): v for k, v in bs.gate_b(reps[1], run17=run24).items()}   # gate_b cua W9 dat ten moc la run17
    tm = bs.timing(reps)
    nfr1 = tm["fps_median"] >= 15 and tm["p95_total_median"] <= 500
    stab_dir = next((p for p in run.glob("w11_C0_rep*_stab") if p.is_dir()), None)
    st = bs.stability(stab_dir)
    if st is not None:
        st["rss_slope_mb_per_min"] = rss_slope(stab_dir)
        st["latency_to_disk"] = json.loads((stab_dir / "inputs.json").read_text(encoding="utf-8")).get("latency_to_disk")
    return {"plan": "docs/w11/W11_PLAN.md muc B", "split": "test", "config": "C0", "gate": gate, "timing": tm,
            "nfr1": {"fps_ge_15": tm["fps_median"] >= 15, "p95_le_500ms": tm["p95_total_median"] <= 500, "pass": nfr1},
            "stability": st, "w9_val_reference": {"fps_median": 89.3, "p95_total_median": 12.1, "rss_slope_mb_per_min": 1.76,
                                                  "source": "results/W09/benchmark/benchmark_summary.json, rss_growth_check.json"}}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", type=Path, required=True)
    ap.add_argument("--run24", type=Path, default=RUN24)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    d = decide(a.run, a.run24)
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "benchmark_summary.json").write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    LOG.info("cong %s; FPS %.1f, p95 %.1f ms -> NFR1 %s; on dinh %s", d["gate"]["pass"], d["timing"]["fps_median"],
             d["timing"]["p95_total_median"], d["nfr1"]["pass"], d["stability"] and d["stability"]["pass"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
