from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

pytest.importorskip("charm_gems")
import charm_gems as gems


@pytest.fixture(scope="module")
def label_volume(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Synthesize a small labelled NRRD via KvlImage so tests don't need network data.

    KvlImage's numpy constructor only accepts float32 (it promotes everything
    internally). Integer-valued floats are still detected as labels by cgemsinfo.
    """
    path = tmp_path_factory.mktemp("data") / "labels.nrrd"
    rng = np.random.default_rng(0)
    arr = rng.integers(0, 5, size=(16, 16, 16)).astype(np.float32)
    img = gems.KvlImage(arr)
    img.write(str(path), img.transform_matrix)
    return path


def _run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "charm_gems_cli.info", *args],
        capture_output=True, text=True,
    )


def test_fslstyle_text(label_volume: Path) -> None:
    r = _run(str(label_volume))
    assert r.returncode == 0
    assert "filename     " in r.stdout
    assert "dim1         16" in r.stdout
    assert "xorient" in r.stdout


def test_json(label_volume: Path) -> None:
    r = _run("--json", str(label_volume))
    assert r.returncode == 0
    payload = json.loads(r.stdout)
    assert payload["dim"] == [16, 16, 16]
    # KvlImage promotes everything to FLOAT32 even for integer-valued inputs.
    assert payload["data_type"] == "FLOAT32"


def test_labels(label_volume: Path) -> None:
    r = _run("-L", str(label_volume))
    assert r.returncode == 0
    assert "label " in r.stdout or "label\n" in r.stdout or "label   " in r.stdout
    # Five label classes 0..4 expected:
    for k in range(5):
        assert f"\n{k:<12}" in r.stdout


def test_missing_file(tmp_path: Path) -> None:
    r = _run(str(tmp_path / "nope.nrrd"))
    assert r.returncode == 2
    assert "not a file" in r.stderr


def test_help() -> None:
    r = _run("-h")
    assert r.returncode == 0
    assert "Usage: cgemsinfo" in r.stdout


def test_no_args() -> None:
    r = _run()
    assert r.returncode == 1
    assert "Usage:" in r.stdout
