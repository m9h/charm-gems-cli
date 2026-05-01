"""Shared helpers for the cgems* CLI binaries."""
from __future__ import annotations

import contextlib
import os
import sys
from pathlib import Path

import numpy as np


_AXIS_LABELS = (("R", "L"), ("A", "P"), ("S", "I"))


@contextlib.contextmanager
def _silence_fd(fd: int):
    """Redirect a file descriptor to /dev/null inside the block.

    KvlImage prints diagnostic messages from C++ ('Constructing image-to-world
    transform from header information...') that bypass Python's sys.stdout.
    We swap the underlying fd so the CLI output stays clean.
    """
    sys.stdout.flush()
    saved = os.dup(fd)
    devnull = os.open(os.devnull, os.O_WRONLY)
    try:
        os.dup2(devnull, fd)
        yield
    finally:
        os.dup2(saved, fd)
        os.close(devnull)
        os.close(saved)


def load_image(path: Path) -> tuple[np.ndarray, np.ndarray]:
    """Return (voxel_buffer, 4x4_affine) from a KvlImage-readable file."""
    import charm_gems as gems

    with _silence_fd(1):
        img = gems.KvlImage(str(path))
        buf = np.asarray(img.getImageBuffer())
        affine = np.asarray(img.transform_matrix.as_numpy_array)
    return buf, affine


def is_label_volume(buf: np.ndarray) -> bool:
    """True if buf looks like a label image (integer dtype, or float with integer values)."""
    if np.issubdtype(buf.dtype, np.integer):
        return bool(buf.max() <= 65535)
    if np.issubdtype(buf.dtype, np.floating):
        # KvlImage always promotes to float32 even for integer NRRD/NIfTI inputs.
        return bool(np.all(np.equal(buf, np.round(buf))) and buf.max() <= 65535)
    return False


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
