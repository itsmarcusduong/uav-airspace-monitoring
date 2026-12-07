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
    cover = d.tables[0].rows[0].cells[1].text
    assert "KHOA TRÍ TUỆ NHÂN TẠO" in cover and "TS. Nguyễn Tất Thắng" in cover
    assert d.tables[0].rows[0].cells[0].text.startswith("NHÓM E1")   # gay
    assert not any(t.startswith("[Khoảng 1 trang") for t in txt)
    # thu tu theo mau quyen cua Khoa: de cuong, phan cong, loi cam on, muc luc, thuat ngu, ..., mo dau
    order = ["ĐỀ CƯƠNG ĐỒ ÁN TỐT NGHIỆP THEO NHÓM", "BẢNG PHÂN CÔNG CÔNG VIỆC", "LỜI CẢM ƠN", "MỤC LỤC",
             "THUẬT NGỮ VIẾT TẮT", "DANH SÁCH HÌNH VẼ", "DANH SÁCH BẢNG", "MỞ ĐẦU", "TÀI LIỆU THAM KHẢO"]
    pos = [txt.index(h) for h in order]
    assert pos == sorted(pos)
    assert len(d.sections) == 3 and [round(x.mm) for x in (d.sections[2].left_margin, d.sections[2].right_margin,
                                                           d.sections[2].top_margin, d.sections[2].bottom_margin)] == [30, 20, 25, 25]
    assert d.styles["Normal"].font.size.pt == 13
    gl = next(t for t in d.tables if t.rows[0].cells[0].text == "Viết tắt")
    assert [c.text for c in gl.rows[0].cells] == ["Viết tắt", "Viết đầy đủ", "Ý nghĩa"]
    ab = [r.cells[0].text.lower() for r in gl.rows[1:]]
    assert ab == sorted(ab)
