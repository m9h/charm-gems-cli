"""cgemsinfo — print image properties (FSL fslinfo-style)."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

from ._common import aff2axcodes, axcode_long, fsl_print, is_label_volume, load_image


USAGE = """\
Usage: cgemsinfo <input> [options]

  Print image properties for a 3D volume readable by charm_gems.KvlImage
  (NRRD, NIfTI, MGZ, etc.).

Options:
  -j, --json         Emit JSON instead of fslinfo-style key/value text
  -L, --labels       Include per-label voxel counts (integer images only)
  -h, --help         Show this help and exit

Examples:
  cgemsinfo HeadSegmentation.nrrd
  cgemsinfo -L HeadSegmentation.nrrd
  cgemsinfo --json T1.nii.gz | jq .
"""


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="cgemsinfo",
        usage=argparse.SUPPRESS,
        description="Print image properties via charm_gems.KvlImage.",
        add_help=False,
    )
    p.add_argument("input", nargs="?")
    p.add_argument("-j", "--json", action="store_true", dest="as_json")
    p.add_argument("-L", "--labels", action="store_true", dest="show_labels")
    p.add_argument("-h", "--help", action="store_true", dest="show_help")
    return p


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    if args.show_help or args.input is None:
        sys.stdout.write(USAGE)
        return 0 if args.show_help else 1

    path = Path(args.input).expanduser()
    if not path.is_file():
        print(f"cgemsinfo: {path}: not a file", file=sys.stderr)
        return 2

    buf, affine = load_image(path)
    spacing = np.linalg.norm(affine[:3, :3], axis=0)
    axcodes = aff2axcodes(affine)
    is_integer = np.issubdtype(buf.dtype, np.integer)
    label_volume = is_label_volume(buf)

    summary: dict[str, object] = {
        "filename": str(path),
        "data_type": str(buf.dtype).upper(),
        "ndim": int(buf.ndim),
        "dim": [int(d) for d in buf.shape],
        "pixdim": [float(s) for s in spacing],
        "voxels": int(buf.size),
        "orientation": list(axcodes),
    }
    if is_integer:
        summary["min"] = int(buf.min())
        summary["max"] = int(buf.max())
    else:
        finite = np.isfinite(buf)
        if finite.any():
            summary["min"] = float(buf[finite].min())
            summary["max"] = float(buf[finite].max())
            summary["mean"] = float(buf[finite].mean())

    if args.show_labels and label_volume:
        labels, counts = np.unique(buf.astype(np.int64), return_counts=True)
        summary["labels"] = {int(k): int(v) for k, v in zip(labels, counts)}

    if args.as_json:
        json.dump(summary, sys.stdout, indent=2)
        sys.stdout.write("\n")
        return 0

    rows: list[tuple[str, str]] = [
        ("filename", str(path)),
        ("data_type", str(buf.dtype).upper()),
        ("dim0", str(buf.ndim)),
    ]
    for i, d in enumerate(buf.shape, start=1):
        rows.append((f"dim{i}", str(d)))
    for i, s in enumerate(spacing, start=1):
        rows.append((f"pixdim{i}", f"{s:.6f}"))
    rows.append(("voxels", str(buf.size)))
    if "min" in summary:
        rows.append(("min", str(summary["min"])))
        rows.append(("max", str(summary["max"])))
    if "mean" in summary:
        rows.append(("mean", f"{summary['mean']:.6g}"))
    rows.append(("xorient", axcode_long(axcodes[0])))
    rows.append(("yorient", axcode_long(axcodes[1])))
    rows.append(("zorient", axcode_long(axcodes[2])))
    fsl_print(rows)

    if args.show_labels and "labels" in summary:
        labels_dict = summary["labels"]
        assert isinstance(labels_dict, dict)
        total = sum(labels_dict.values())
        print()
        print(f"{'label':<12} {'voxels':>12} {'fraction':>10}")
        for k in sorted(labels_dict):
            v = labels_dict[k]
            print(f"{k:<12} {v:>12d} {v / total:>10.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
