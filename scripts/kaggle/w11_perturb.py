#!/usr/bin/env python3
"""W11 (#187): bien doi tong hop cho danh gia do ben tren test (docs/w11/W11_PLAN.md muc C). Muc bien doi dat truoc, khong doi.

Moi ham nhan frame BGR uint8 (H, W, 3) va tra frame cung kich thuoc, uint8. Nhieu Gauss dung seed tat dinh theo (video, frame).
"""
from __future__ import annotations

import zlib

import numpy as np

SEED = 20261203
LEVELS = {                      # ma -> (loai, tham so); "clean" = khong doi (cong so voi run 24)
    "clean": ("clean", None),
    "res_050": ("res", 0.5), "res_025": ("res", 0.25),
    "dark_050": ("dark", 0.5), "dark_025": ("dark", 0.25),
    "blur_s1": ("blur", 1.0), "blur_s2": ("blur", 2.0),
    "noise_s5": ("noise", 5.0), "noise_s15": ("noise", 15.0),
    "jpeg_q50": ("jpeg", 50), "jpeg_q20": ("jpeg", 20),
}


def apply(frame: np.ndarray, code: str, video_id: str = "", f: int = 0) -> np.ndarray:
    import cv2
    kind, p = LEVELS[code]
    if kind == "clean":
        return frame
    h, w = frame.shape[:2]
    if kind == "res":
        small = cv2.resize(frame, (max(1, round(w * p)), max(1, round(h * p))), interpolation=cv2.INTER_AREA)
        return cv2.resize(small, (w, h), interpolation=cv2.INTER_LINEAR)
    if kind == "dark":
        return np.clip(np.rint(frame.astype(np.float32) * p), 0, 255).astype(np.uint8)
    if kind == "blur":
        return cv2.GaussianBlur(frame, (0, 0), sigmaX=p, sigmaY=p)
    if kind == "noise":
        rng = np.random.default_rng([SEED, zlib.crc32(video_id.encode()), int(f)])
        return np.clip(np.rint(frame.astype(np.float32) + rng.normal(0.0, p, frame.shape)), 0, 255).astype(np.uint8)
    if kind == "jpeg":
        ok, buf = cv2.imencode(".jpg", frame, [int(cv2.IMWRITE_JPEG_QUALITY), int(p)])
        if not ok:
            raise RuntimeError("imencode loi")
        return cv2.imdecode(buf, cv2.IMREAD_COLOR)
    raise KeyError(code)


def stream(frames, code: str, video_id: str):
    """Ap bien doi len chuoi frame (giu thu tu)."""
    for f, fr in enumerate(frames):
        yield apply(fr, code, video_id, f)
