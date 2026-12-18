English | [简体中文](./README_cn.md)

# BEVDet

Target platforms are NX-3 (Kalos board, A1000 chip) and NX-5 (Aura board, C1200 chip).

Multi-camera 3D object detection with BEVDet (ResNet-50, 256x704), compiled for the NPU as an image encoder and a BEV decoder. The models are compiled with BSTNNX 8.3.1 for Black Sesame NX-3 (A1000) and NX-5 (C1200); this repository provides the compiled packages, Python and C++ samples, conversion configs and test reports.

## Overview

- **Task**: Multi-camera 3D detection
- **Paper**: https://arxiv.org/abs/2112.11790
- **Upstream**: [HuangJunJie2017/BEVDet](https://github.com/HuangJunJie2017/BEVDet)
- **Toolchain**: BSTNNX 8.3.1 (`8.3.1-de1720ad`)
- **Board runtime**: libbsnnrt 0.13.0
Training code is not part of this repository.

### Deployment notes

- Parts: `encoder` (`[1,3,256,704]` → depth `[1,59,16,44]` + feature `[1,64,16,44]`, one call per camera) and `decoder` (`[1,64,128,128]` → regression, height, dimension, rotation, velocity and heatmap).
- The runtime samples run every compiled part on the NPU and report the raw output tensors. Camera geometry, view transformation (BEV pooling) and 3D decoding are host-side steps of the upstream pipeline and are not part of this repository.

### Upstream pretrained weights

- Float ONNX release: Qualcomm AI Hub `bevdet` v0.68.0 — https://aihub.qualcomm.com/models/bevdet (code: https://github.com/quic/ai-hub-models, upstream: https://github.com/HuangJunJie2017/BEVDet)

## Supported models

| Model | Task | Input | Parts | NX-3 (A1000) one call per part, equivalent FPS | NX-5 (C1200) one call per part, equivalent FPS |
|-|-|-|-:|-:|-:|
| `bevdet_r50` | Multi-camera 3D detection | 1x3x256x704 | 2 | 22.87 ([1](benchmarks/a1000/bevdet_r50_encoder-a1000/bev3d.md) + [2](benchmarks/a1000/bevdet_r50_decoder-a1000/bev3d.md)) | 42.12 ([1](benchmarks/c1200/bevdet_r50_encoder-c1200/bev3d.md) + [2](benchmarks/c1200/bevdet_r50_decoder-c1200/bev3d.md)) |

The benchmark counts each package once and returns raw tensors. The image stage uses one camera input. Repeated calls for other views, host geometry and decoding are excluded.

Each package runs with random inputs and batch size 1. After one warm-up, a monotonic clock on the board measures only `bsnn_run` and `bsnn_wait`. Input copies, explicit memory synchronization and CPU pre- and post-processing are excluded. Each of three rounds averages N calls. The reported latency is the median of the three round means. Equivalent FPS is 1000 divided by latency in milliseconds. Single-package rates use the unrounded latency. Split-model sums use the displayed millisecond values. Stability is measured separately. For split models, each package contributes its independently measured latency once. This sum excludes inter-stage processing and repeated calls. It does not measure full task throughput. [Method](./evaluator/README.md)

## Model packages

| Chip | Model | Package directories (execution order) | Size | Config | Report |
|-|-|-|-:|-|-|
| A1000 | `bevdet_r50` | `bevdet_r50_encoder-a1000` → `bevdet_r50_decoder-a1000` | 48.3 MiB | [1](conversion/configs/a1000/bevdet_r50_encoder-a1000/bev3d.yaml) [2](conversion/configs/a1000/bevdet_r50_decoder-a1000/bev3d.yaml) | [1](benchmarks/a1000/bevdet_r50_encoder-a1000/bev3d.md) [2](benchmarks/a1000/bevdet_r50_decoder-a1000/bev3d.md) |
| C1200 | `bevdet_r50` | `bevdet_r50_encoder-c1200` → `bevdet_r50_decoder-c1200` | 53.8 MiB | [1](conversion/configs/c1200/bevdet_r50_encoder-c1200/bev3d.yaml) [2](conversion/configs/c1200/bevdet_r50_decoder-c1200/bev3d.yaml) | [1](benchmarks/c1200/bevdet_r50_encoder-c1200/bev3d.md) [2](benchmarks/c1200/bevdet_r50_decoder-c1200/bev3d.md) |

The model packages are stored in this repository under `model/<chip>/<package>/` and can be used on the board right after cloning. Run `sh tools/verify.sh --chip <chip> <model>` to check every file against the SHA256 in `manifest.yaml`.

## Layout

```text
.
├── README.md / README_cn.md
├── LICENSE                                # MIT
├── manifest.yaml                          # model index and per-file SHA256
├── model/<chip>/<package>/                # compiled model packages
├── conversion/                            # export scripts and compile configs
├── benchmarks/<chip>/<package>/<task>.md  # per-package test report
├── runtime/{common,cpp,python}/           # Python and C++ samples, shared headers
├── evaluator/                             # benchmark and accuracy instructions
├── test_data/                             # sample inputs and reference outputs
├── tools/                                 # zoo.py, verify / run / benchmark scripts, bsnn_bench
```

## Quick start

Requirements on the board: libbsnnrt 0.13.0 with PyBSNN, Python 3 with numpy, opencv-python and PyYAML, and g++ / CMake for the C++ sample.

Check the board installation with `python3 -c "import pybsnn"`. To install PyBSNN, obtain a wheel matching the board image, Python ABI and libbsnnrt from the corresponding SDK release. Copy it to the board. The repository does not include a wheel.

```bash
read -r -p "PyBSNN wheel path: " PYBSNN_WHEEL
sh tools/install_pybsnn.sh "$PYBSNN_WHEEL"
```

```bash
# On the board, from the repository root (use --chip a1000 on NX-3)
python3 tools/zoo.py list
sh tools/verify.sh --chip c1200 bevdet_r50
sh tools/run.sh bevdet_r50 --chip c1200
sh tools/benchmark.sh bevdet_r50 --chip c1200

# Python sample (PyBSNN)
(cd runtime/python && python3 pybsnn_demo.py)

# C++ sample (native build on the board)
sh tools/build.sh
(cd runtime/cpp && bash run_demo.sh)
```

To compile the models yourself, see [conversion/README.md](./conversion/README.md).

## License

The code and documentation in this repository are licensed under the MIT License, see [LICENSE](./LICENSE).

The models are derived from the third-party projects and datasets below. Use and redistribution of the compiled models must also follow their licenses:

| Component | Source | License |
|-|-|-|
| Model code | [HuangJunJie2017/BEVDet](https://github.com/HuangJunJie2017/BEVDet) | Apache-2.0 |
| Float ONNX | [Qualcomm AI Hub `bevdet` v0.68.0](https://github.com/quic/ai-hub-models) | BSD-3-Clause (code); model asset terms on the AI Hub model page |
| Training data | [nuScenes (CC BY-NC-SA 4.0)](https://www.nuscenes.org/terms-of-use) | CC BY-NC-SA 4.0 |
