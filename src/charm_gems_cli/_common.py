"""Shared helpers for the cgems* CLI binaries."""
from __future__ import annotations

from pathlib import Path

import numpy as np


_AXIS_LABELS = (("R", "L"), ("A", "P"), ("S", "I"))


def load_image(path: Path) -> tuple[np.ndarray, np.ndarray]:
    """Return (voxel_buffer, 4x4_affine) from a KvlImage-readable file."""
    import charm_gems as gems

    img = gems.KvlImage(str(path))
    buf = np.asarray(img.getImageBuffer())
    affine = np.asarray(img.transform_matrix.as_numpy_array)
    return buf, affine


def aff2axcodes(affine: np.ndarray) -> tuple[str, str, str]:
    """FSL-style axis labels (e.g. ('R','A','S')) from a 4x4 affine."""
    rot = affine[:3, :3]
    codes = []
    for col in range(3):
        idx = int(np.argmax(np.abs(rot[:, col])))
        sign = float(rot[idx, col])
        codes.append(_AXIS_LABELS[idx][0 if sign > 0 else 1])
    return tuple(codes)  # type: ignore[return-value]


def axcode_long(code: str) -> str:
    return {
        "R": "Left-to-Right",
        "L": "Right-to-Left",
        "A": "Posterior-to-Anterior",
        "P": "Anterior-to-Posterior",
        "S": "Inferior-to-Superior",
        "I": "Superior-to-Inferior",
    }[code]


def fsl_print(rows: list[tuple[str, str]]) -> None:
    """FSL-style 'key  value' output: 12-char left-aligned key, space-separated value."""
    for k, v in rows:
        print(f"{k:<12} {v}")
