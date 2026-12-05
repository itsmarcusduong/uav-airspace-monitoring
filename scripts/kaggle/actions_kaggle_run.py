#!/usr/bin/env python3
"""Chay mot job Kaggle tu GitHub Actions (ADR-0016; docs/w9/W9_PLAN.md muc E). Chi duoc goi tu workflow bam tay.

Cac buoc:
  1. dung dataset tools tu repo dung commit (make_tools_bundle.py) -> mot tep e1-w9-tools.zip -> kaggle datasets version;
  2. chep notebook, dien COMMIT / RUNNER / CONFIG bang thay the co kiem (khong sua tay) -> kernel-metadata.json
     (dataset_sources, kernel_sources, GPU) -> kaggle kernels push;
  3. cho trang thai complete/error (toi da --timeout-min);
  4. kaggle kernels output -> SHA-256 tung tep -> ACTIONS_OUTPUT_MANIFEST.json (workflow tai len lam artifact).
Ket qua KHONG tu commit vao repo. Du lieu (Svanstrom, FBD-SV) khong di qua runner: notebook doc dataset Kaggle co san.

    python scripts/kaggle/actions_kaggle_run.py --job run18_bench --commit <sha> --out out
Can bien moi truong KAGGLE_USERNAME, KAGGLE_KEY (GitHub Secrets do Quang them).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
USER = "minhquangdng"
TOOLS_DATASET = f"{USER}/e1-w9-tools"
JOBS = {
    "run18_bench": {"notebook": "w9_run18_bench.ipynb", "datasets": [TOOLS_DATASET, f"{USER}/e1-svanstrom-raw"], "gpu": True},
    "run19_neg_fbdsv": {"notebook": "w9_run19_neg_fbdsv.ipynb", "datasets": [TOOLS_DATASET, f"{USER}/e1-fbd-sv-2024"], "gpu": True},
    "run20_stability": {"notebook": "w9_run20_stability.ipynb", "datasets": [TOOLS_DATASET, f"{USER}/e1-svanstrom-raw"], "gpu": True},
    "run21_neg_commons": {"notebook": "w10_run21_neg_commons.ipynb", "datasets": [TOOLS_DATASET, f"{USER}/e1-commons-neg"], "gpu": True},
    "run22_hn": {"notebook": "w10_run22_hn.ipynb", "datasets": [TOOLS_DATASET, f"{USER}/e1-svanstrom-raw", f"{USER}/e1-fbd-sv-2024",
                                                               f"{USER}/e1-commons-neg"], "gpu": True,
                 "kernels": [f"{USER}/e1-w3-run03b"]},
    "run23_airbirds": {"notebook": "w10_run23_airbirds.ipynb", "datasets": [TOOLS_DATASET], "gpu": True},
    "run23b_airbirds_diag": {"notebook": "w10_run23b_airbirds_diag.ipynb", "datasets": [TOOLS_DATASET], "gpu": True},
    "run24_test": {"notebook": "w10_run24_test.ipynb", "datasets": [TOOLS_DATASET, f"{USER}/e1-svanstrom-raw"], "gpu": True},
    "run25_robust": {"notebook": "w11_run25_robust.ipynb", "datasets": [TOOLS_DATASET, f"{USER}/e1-svanstrom-raw"], "gpu": True},
    "run26_bench": {"notebook": "w11_run26_bench.ipynb", "datasets": [TOOLS_DATASET, f"{USER}/e1-svanstrom-raw"], "gpu": True},
    "run27_ood": {"notebook": "w11_run27_ood.ipynb", "datasets": [TOOLS_DATASET], "gpu": True},   # du lieu OOD tai trong notebook (#188)
    "run27_ood_local": {"notebook": "w11_run27_ood.ipynb", "datasets": [TOOLS_DATASET, f"{USER}/e1-antiuav300-test"], "gpu": True},  # G4
    "run28_ablation": {"notebook": "w12_run28_ablation.ipynb", "datasets": [TOOLS_DATASET, f"{USER}/e1-svanstrom-raw"], "gpu": True},
    "run29_uavdb": {"notebook": "w12_run29_uavdb.ipynb", "datasets": [TOOLS_DATASET], "gpu": True},   # UAVDB tai tu Zenodo trong notebook (#188)
    "run30_demo": {"notebook": "w13_run30_demo.ipynb", "datasets": [TOOLS_DATASET, f"{USER}/e1-svanstrom-raw"], "gpu": False, "kernels": []},
}
KERNEL_SOURCES = [f"{USER}/e1-w5-run13"]                 # best.pt yolo11n_640_s20261030


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for c in iter(lambda: fh.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def fill_notebook(nb: dict, values: dict[str, str]) -> dict:
    """Thay dong `NAME = ...` dau tien cua moi bien trong o code dau tien co bien do. Moi bien phai xuat hien dung mot lan."""
    for name, val in values.items():
        hits = 0
        for c in nb["cells"]:
            if c["cell_type"] != "code":
                continue
            src = c["source"] if isinstance(c["source"], str) else "".join(c["source"])
            new, k = re.subn(rf'^{name} = "[^"\n]*"', f'{name} = "{val}"', src, count=1, flags=re.M)
            if k:
                c["source"] = new; hits += k
        if hits != 1:
            raise SystemExit(f"notebook: bien {name} xuat hien {hits} lan (can dung 1)")
    return nb


def kernel_metadata(job: str, slug: str) -> dict:
    j = JOBS[job]
    return {"id": slug, "title": slug.split("/", 1)[1], "code_file": j["notebook"], "language": "python", "kernel_type": "notebook",
            "is_private": True, "enable_gpu": j["gpu"], "enable_internet": True, "dataset_sources": j["datasets"],
            "kernel_sources": j.get("kernels", KERNEL_SOURCES), "competition_sources": [], "machine_shape": "NvidiaTeslaT4" if j["gpu"] else "None"}


def log_tail(p: Path, n: int = 80) -> str:
    """Log Kaggle la mang JSON [{stream_name, time, data}]; tra n dong cuoi (doc tho neu khong phai JSON)."""
    raw = p.read_text(encoding="utf-8", errors="replace")
    try:
        lines = "".join(e.get("data", "") for e in json.loads(raw)).splitlines()
    except (ValueError, AttributeError, TypeError):
        lines = raw.splitlines()
    return "\n".join(lines[-n:])


def remote_tools_commit(d: Path) -> str:
    """Tai dataset tools (vai tram KB) va doc commit trong TOOLS_MANIFEST.json (truc tiep hoac trong e1-w9-tools.zip)."""
    import zipfile
    shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True)
    sh("kaggle", "datasets", "download", TOOLS_DATASET, "-p", str(d), "--unzip", "--force", check=False)
    for m in d.rglob("TOOLS_MANIFEST.json"):
        return json.loads(m.read_text(encoding="utf-8")).get("commit", "")
    for z in d.rglob("*.zip"):
        with zipfile.ZipFile(z) as zf:
            for n in zf.namelist():
                if n.endswith("TOOLS_MANIFEST.json"):
                    return json.loads(zf.read(n).decode("utf-8")).get("commit", "")
    return ""


def sh(*cmd: str, check: bool = True) -> str:
    r = subprocess.run(cmd, capture_output=True, text=True)
    print("$", " ".join(cmd), "\n", r.stdout[-2000:], r.stderr[-2000:], flush=True)
    if check and r.returncode != 0:
        raise SystemExit(f"loi: {' '.join(cmd)}")
    return r.stdout


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--job", choices=["check", "fetch", *JOBS], required=True)
    ap.add_argument("--commit", required=True)
    ap.add_argument("--config", default="", help="run20_stability: C0/C1/C2")
    ap.add_argument("--tag", default="", help="nhan run (ADR-0016 muc 2), vd. b2: tao notebook Kaggle rieng e1-w9-<job>-<tag>, khong ghi de notebook dang chay")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--timeout-min", type=int, default=300)
    ap.add_argument("--dry-run", action="store_true", help="chi dung thu muc, khong goi Kaggle (kiem thu)")
    a = ap.parse_args()
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    if head != a.commit:
        raise SystemExit(f"checkout {head[:12]} khac --commit {a.commit[:12]}")
    if a.job == "check":                                  # chi kiem ket noi va quyen doc cac dataset private
        a.out.mkdir(parents=True, exist_ok=True)
        res = {d: sh("kaggle", "datasets", "status", d, check=False).strip()[-80:]
               for d in (TOOLS_DATASET, f"{USER}/e1-svanstrom-raw", f"{USER}/e1-fbd-sv-2024")}
        for d, s in res.items():
            print(f"{d}: {s}")
        (a.out / "ACTIONS_OUTPUT_MANIFEST.json").write_text(json.dumps({"job": "check", "commit": a.commit, "datasets": res}, indent=2) + "\n")
        return 0 if all("ready" in s.lower() for s in res.values()) else 1
    if a.job == "fetch":                                  # chi cho + tai Output cua notebook (vd. ban Quang chay tay), khong day notebook
        if a.config not in JOBS:
            raise SystemExit(f"fetch can --config <job>, mot trong {sorted(JOBS)}")
        a.out.mkdir(parents=True, exist_ok=True)
        slug = f"{USER}/e1-w9-{a.config.replace('_', '-')}" + (f"-{a.tag}" if a.tag else "")
        return wait_and_fetch(slug, a, cancel_grace_min=a.timeout_min)   # fetch: ban chay tay co the van bao CANCEL toi khi xong
    if a.job == "run20_stability" and a.config not in ("C0", "C1", "C2"):
        raise SystemExit("run20_stability can --config C0/C1/C2")
    build = a.out / "_build"
    shutil.rmtree(build, ignore_errors=True)
    tools = build / "tools_src"
    if subprocess.run([sys.executable, str(ROOT / "scripts/kaggle/make_tools_bundle.py"), "--out", str(tools), "--zip"]).returncode != 0:
        raise SystemExit("make_tools_bundle that bai (worktree khong sach?)")
    ds = build / "tools_dataset"; ds.mkdir(parents=True)
    shutil.move(str(tools.with_suffix(".zip")), ds / "e1-w9-tools.zip")
    (ds / "dataset-metadata.json").write_text(json.dumps({"id": TOOLS_DATASET, "title": "e1-w9-tools", "licenses": [{"name": "other"}]}))
    kd = build / "kernel"; kd.mkdir()
    nb = json.loads((ROOT / "scripts/kaggle/notebooks" / JOBS[a.job]["notebook"]).read_text(encoding="utf-8"))
    vals = {"COMMIT": a.commit, "RUNNER": "github-actions"}
    if a.job == "run20_stability":
        vals["CONFIG"] = a.config
    if a.job == "run22_hn":
        if a.config not in ("v1", "v1+v2", "v2"):
            raise SystemExit("run22_hn can --config v1 / v1+v2 / v2 (manifest Commons cho neg_train va neg_eval)")
        vals["MANIFESTS"] = a.config
    if a.job == "run23_airbirds":                           # --config: cac phan images<k>.zip, vd. "0 1 2 3"
        parts = a.config.split()
        if not parts or parts != [str(k) for k in range(len(parts))]:
            raise SystemExit("run23_airbirds can --config \"0 1 ...\" (lien tiep tu 0)")
        vals["PARTS"] = a.config
        ch = ROOT / "data/manifests/test_model_choice.json"           # them notebook chua weights -hn neu da chon
        extra = [json.loads(ch.read_text(encoding="utf-8"))["kaggle_kernel"]] if ch.is_file() else []
        JOBS[a.job]["kernels"] = list(dict.fromkeys(KERNEL_SOURCES + extra))
    if a.job == "run24_test":                               # "val" = chi thu 2 video val; "test" = mo test (mot lan)
        if a.config not in ("val", "test"):
            raise SystemExit("run24_test can --config val (chi thu) hoac test (mo test)")
        vals["OPEN_TEST"] = "yes" if a.config == "test" else "no"
        choice = json.loads((ROOT / "data/manifests/test_model_choice.json").read_text(encoding="utf-8"))
        JOBS[a.job]["kernels"] = [choice["kaggle_kernel"]]          # notebook chua best.pt cua mo hinh da chon tren val
    if a.job == "run21_neg_commons":                        # manifest Commons da --finalize: v1, v1+v2
        if a.config not in ("v1", "v1+v2", "v2"):
            raise SystemExit("run21_neg_commons can --config v1 / v1+v2 / v2")
        vals["MANIFESTS"] = a.config
    if a.job in ("run27_ood", "run27_ood_local") and a.config:                   # run 27b (W11_PLAN G3): chi nguon da chon, vd. "antiuav300"
        if not set(a.config.split()) <= {"uavdb", "antiuav300"}:
            raise SystemExit("run27_ood --config: uavdb / antiuav300 (cach nhau bang dau cach)")
        vals["SOURCES"] = a.config
    if a.job == "run29_uavdb":                              # "val" = run 29a; "test:U1" / "test:U2" = run 29b (cau hinh da chon)
        if a.config == "val":
            vals.update({"SPLIT": "val", "CONFIG": ""})
        elif a.config in ("test:U1", "test:U2"):
            sel = json.loads((ROOT / "results/W12/uavdb/uavdb_selection.json").read_text(encoding="utf-8"))
            if sel.get("choice") != a.config.split(":")[1]:
                raise SystemExit(f"cau hinh {a.config} khac uavdb_selection.json ({sel.get('choice')})")
            vals.update({"SPLIT": "test", "CONFIG": a.config.split(":")[1]})
        else:
            raise SystemExit("run29_uavdb can --config val hoac test:U1 / test:U2")
    if a.job == "run18_bench" and a.config:                 # run 18b: chi chay mot cau hinh (vd. C2), khong CPU
        if a.config not in ("C0", "C1", "C2"):
            raise SystemExit("run18_bench --config chi nhan C0/C1/C2 (de trong = ca ke hoach)")
        vals["ONLY"] = a.config
    (kd / JOBS[a.job]["notebook"]).write_text(json.dumps(fill_notebook(nb, vals), ensure_ascii=False, indent=1), encoding="utf-8")
    if a.tag and not re.fullmatch(r"[a-z0-9]{1,12}", a.tag):
        raise SystemExit("--tag chi gom a-z, 0-9, toi da 12 ky tu")
    slug = f"{USER}/e1-w9-{a.job.replace('_', '-')}" + (f"-{a.tag}" if a.tag else "")
    (kd / "kernel-metadata.json").write_text(json.dumps(kernel_metadata(a.job, slug), indent=2))
    if a.dry_run:
        print("dry-run:", build)
        return 0
    kdir = Path.home() / ".kaggle"
    if not (os.environ.get("KAGGLE_API_TOKEN") or (kdir / "access_token").is_file() or (kdir / "kaggle.json").is_file()):
        raise SystemExit("chua co khoa Kaggle (buoc actions_kaggle_auth.py)")
    sh("kaggle", "datasets", "version", "-p", str(ds), "-m", f"commit {a.commit} (GitHub Actions run {os.environ.get('GITHUB_RUN_ID', '')})")
    for _ in range(60):                                   # cho dataset xu ly xong
        if "ready" in sh("kaggle", "datasets", "status", TOOLS_DATASET, check=False).lower():
            break
        time.sleep(30)
    else:
        raise SystemExit("dataset tools chua san sang sau 30 phut")
    # "ready" ngay sau version la cua ban CU (run20 #5: notebook mount tools 7833289). Tai lai dataset va doi toi khi
    # TOOLS_MANIFEST.json mang dung commit, roi moi push kernel.
    for i in range(20):
        got = remote_tools_commit(build / f"_remote_{i}")
        print("tools tren Kaggle:", got[:12] or "(chua doc duoc)", flush=True)
        if got == a.commit:
            break
        time.sleep(30)
    else:
        raise SystemExit("dataset tools tren Kaggle chua len ban moi sau 10 phut")
    out_push = sh("kaggle", "kernels", "push", "-p", str(kd))
    if "error" in out_push.lower():
        raise SystemExit(f"kernels push loi: {out_push.strip()[-300:]}")
    return wait_and_fetch(slug, a, build)


def failed_stages(res: Path) -> list[str]:
    """Moi muc FAILED trong cac stage_status.json cua Output (An review #195: notebook COMPLETE khong co nghia la job dat)."""
    out = []
    for p in sorted(res.rglob("stage_status.json")):
        try:
            st = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            out.append(f"{p.relative_to(res).as_posix()}: khong doc duoc ({e})")
            continue
        for k, v in (st.items() if isinstance(st, dict) else []):
            if isinstance(v, dict) and str(v.get("status", "")).upper() == "FAILED":
                out.append(f"{p.relative_to(res).as_posix()}:{k}: {str(v.get('error', ''))[:200]}")
    return out


def wait_and_fetch(slug: str, a, build: Path | None = None, cancel_grace_min: float = 15) -> int:
    """Cho notebook xong roi tai Output. Neu ban do Actions day len bi huy (Quang huy ban QUEUED va chay tay ban moi tren
    Kaggle), tiep tuc theo doi toi 15 phut xem co ban moi chay khong; trang thai la cua ban moi nhat cua notebook."""
    t0 = time.time(); state = ""; cancel_at = None
    while time.time() - t0 < a.timeout_min * 60:
        time.sleep(60)
        state = sh("kaggle", "kernels", "status", slug, check=False).lower()
        if "complete" in state or "error" in state:
            break
        if "cancel" in state:
            cancel_at = cancel_at or time.time()
            if time.time() - cancel_at > cancel_grace_min * 60:
                break
        else:
            cancel_at = None
    res = a.out / "kernel_output"; res.mkdir(parents=True, exist_ok=True)
    sh("kaggle", "kernels", "output", slug, "-p", str(res), check=False)
    for lg in sorted(res.glob("*.log")):                   # in duoi log cua notebook de doc ngay trong Actions
        print(f"--- {lg.name} (cuoi) ---"); print(log_tail(lg), flush=True)
    files = sorted(p for p in res.rglob("*") if p.is_file())
    man = {"job": a.job, "commit": a.commit, "tag": a.tag, "kernel": slug, "final_status": state.strip()[-200:], "actions_run_id": os.environ.get("GITHUB_RUN_ID", ""),
           "kaggle_cli": sh("kaggle", "--version", check=False).strip(),
           "files": [{"path": p.relative_to(res).as_posix(), "bytes": p.stat().st_size, "sha256": sha256(p)} for p in files]}
    (a.out / "ACTIONS_OUTPUT_MANIFEST.json").write_text(json.dumps(man, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if build is not None:
        shutil.rmtree(build, ignore_errors=True)
    bad = failed_stages(res)
    for b in bad:
        print(f"::error::stage FAILED {b}", flush=True)
    return 0 if ("complete" in state and not bad) else 1


if __name__ == "__main__":
    sys.exit(main())
