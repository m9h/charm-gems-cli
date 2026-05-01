# charm-gems-cli

FSL-style command-line binaries for [`charm-gems`](https://github.com/simnibs/charm-gems) — the C++ segmentation kernels (`KvlImage`, `KvlMesh`, `KvlGMM`, `KvlEMSegmenter`) underneath SimNIBS CHARM.

`charm-gems` itself ships only as a Python library. This package exposes its functionality as standalone CLI tools that follow [FSL](https://fsl.fmrib.ox.ac.uk/) conventions: one binary per task, 12-character left-aligned key/value output, single-letter flags.

## Status

| Binary | Wraps | Status |
|---|---|---|
| `cgemsinfo` | `KvlImage` | shipped (v0.1) |
| `cgemsgmm`  | `KvlGMM` + `KvlEMSegmenter` (intensity-only) | reserved |
| `cgemsseg`  | full atlas-prior segmentation | reserved (needs CHARM atlas distribution) |
| `cgemsmesh` | `KvlMesh` / `KvlMeshCollection` | reserved |

## Install

```sh
pip install charm-gems-cli
```

`charm-gems` itself is a transitive dependency. On macOS you may prefer to install via Homebrew (`brew install m9h/neuro/charm-gems`) and then `pip install charm-gems-cli` into the same Python.

## cgemsinfo

```sh
$ cgemsinfo HeadSegmentation.nrrd
filename     /data/sci/HeadSegmentation.nrrd
data_type    UINT8
dim0         3
dim1         256
dim2         256
dim3         180
pixdim1      1.000000
pixdim2      1.000000
pixdim3      1.000000
voxels       11796480
min          0
max          8
xorient      Right-to-Left
yorient      Posterior-to-Anterior
zorient      Inferior-to-Superior

$ cgemsinfo -L HeadSegmentation.nrrd | tail -10
label              voxels   fraction
0             10245112     0.8685
1                12348     0.0010
2               523099     0.0443
3               428103     0.0363
...

$ cgemsinfo --json HeadSegmentation.nrrd | jq .dim
[256, 256, 180]
```

### Flags
- `-L`, `--labels` — append per-label voxel counts (integer images only)
- `-j`, `--json` — emit machine-readable JSON instead of FSL-style text
- `-h`, `--help` — usage

## License

GPL-3.0-or-later (matches the upstream `charm-gems` license, since this package is a derivative work that links it at runtime).
