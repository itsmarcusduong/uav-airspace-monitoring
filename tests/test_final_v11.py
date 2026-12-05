"""Ban nop cuoi v1.1 (#231): builder chay duoc tu quyen v1.0 da commit, khong con khung template, bang noi dung khong doi."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "reports/w14/E1_DoAn_v1.0_W14.docx"


@pytest.mark.skipif(not SRC.is_file(), reason="thieu quyen v1.0")
def test_build_final_v11(tmp_path):
    out, chk = tmp_path / "v11.docx", tmp_path / "check.json"
    r = subprocess.run([sys.executable, str(ROOT / "scripts/reporting/build_final_v11.py"), "--out", str(out), "--check-out", str(chk)],
                       capture_output=True, text=True, timeout=600)
    assert r.returncode == 0, r.stdout + r.stderr
    c = json.loads(chk.read_text(encoding="utf-8"))
    assert c["check"]["template_residue"] == [] and c["check"]["content_tables"][0] == c["check"]["content_tables"][1]
    assert c["removed"]["guidance_tables"] == 24 and c["edits"]["equations_numbered"] == 2
    import docx
    d = docx.Document(str(out))
    txt = [p.text for p in d.paragraphs]
    assert "KHOA TRÍ TUỆ NHÂN TẠO" in txt[0] and not any(t.startswith("[Khoảng 1 trang") for t in txt)
    assert any("TS. Nguyễn Tất Thắng" in t for t in txt[:40])
