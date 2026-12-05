"""Review cua An o #123: --out da co du lieu thi mac dinh tu choi, chi xoa khi co --overwrite."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _run(*args):
    return subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True, timeout=300)


def test_make_tools_bundle_refuses_nonempty_out(tmp_path):
    out = tmp_path / "tools"; out.mkdir(); (out / "giu.txt").write_text("du lieu", encoding="utf-8")
    r = _run(ROOT / "scripts/kaggle/make_tools_bundle.py", "--out", out)
    assert r.returncode != 0 and "--overwrite" in (r.stderr + r.stdout) and (out / "giu.txt").is_file()
    r = _run(ROOT / "scripts/kaggle/make_tools_bundle.py", "--out", out, "--overwrite")
    assert not (out / "giu.txt").exists() and (out / "TOOLS_MANIFEST.json").is_file()   # ma thoat 1 neu worktree chua commit


def test_transcode_refuses_nonempty_out(tmp_path):
    src = (ROOT / "scripts/kaggle/w8_transcode_media.py").read_text(encoding="utf-8")
    i_chk, i_rm = src.index("if any(a.out.iterdir()) and not a.overwrite"), src.index("shutil.rmtree(a.out)")
    assert i_chk < i_rm and '"--overwrite"' in src
