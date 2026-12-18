# BEVDet · `bevdet_r50_decoder-a1000`

Multi-camera 3D detection · NX-3 (A1000) · BSTNNX `8.3.1-de1720ad` · model `bevdet_r50` · part 2 of 2 (`decoder`)

Parts in execution order: [`bevdet_r50_encoder-a1000`](../../../benchmarks/a1000/bevdet_r50_encoder-a1000/bev3d.md) → **`bevdet_r50_decoder-a1000`**

## Test environment

| Item | Value |
|---|---|
| Board | Kalos · NX-3 (A1000) |
| System | BST OS `2.1.0_20261117-001338_371859`, kernel `5.10.59+2.0.0-rt52` |
| Runtime | libbsnnrt `0.13.0`, bstnpu `0.1.5`, firmware `master-v8.0.0`, auto engine |
| Tool | `tools/bench/bsnn_bench` (native C++17 build) |
| Method | Random input, batch 1. One untimed warm-up. Each of three rounds averages N synchronous `bsnn_run` + `bsnn_wait` calls. Report the median of the round means. Exclude input copies, explicit memory synchronization, CPU preprocessing and postprocessing. |
| Round length | A separate probe selects 50, 20, 8 or 3 calls per round at thresholds of 15, 80 and 300 ms. |
| Stability | Separate back-to-back run for at least 5 seconds after timing. |
| Date | 2026-12-18 |

## Results

| Item | Value |
|---|---|
| Timing status | Completed |
| Latency (median) | **23.286 ms** (rounds: 23.320, 23.285, 23.286 ms, 20 inferences per round) |
| Equivalent rate | **42.94 FPS** |
| Probe latency | 23.294 ms |
| NPU memory | 42.9 MiB (weights 18.5 MiB, internal 21.6 MiB, I/O 2.8 MiB) |
| Stability | 212 inferences in 5.01 s, 0 failures |
| `bevdet_r50` (each package once) | **43.730 ms / 22.87 FPS** |
| Model UID | `0x71c1e46d` |

Equivalent FPS uses the unrounded package latency. A split-model estimate sums the displayed per-package latencies once each, excluding inter-stage work and repeated calls. Stability counts use a separate wall-clock interval. This timing test does not validate output accuracy.

## Inputs and outputs

| Tensor | Shape | Type | Format | Layout |
|-|-|-|-|-|
| input `bev_feature` | 1x64x128x128 | INT8 | DEFAULT | DWH |
| outputs | 6 tensors | | | |

## Package

Directory `model/a1000/bevdet_r50_decoder-a1000/`, compiled from [`conversion/configs/a1000/bevdet_r50_decoder-a1000/bev3d.yaml`](../../../conversion/configs/a1000/bevdet_r50_decoder-a1000/bev3d.yaml).

| File | Size (bytes) | SHA256 |
|-|-:|-|
| `bevdet_r50_decoder.ModelGraph.bin` | 160 | `f65715aa75e861e0bfa3f6a8b1f91747fd2d6e2f7d0c6802eeaf33dd898f0b50` |
| `bevdet_r50_decoder.ModelGraph.bin.txt` | 2,606 | `1ecd86d5fe0040d18928cc5cd6c087f4fb3d70e33f06457a1c73f613c92e2803` |
| `bevdet_r50_decoder.meta` | 4,478 | `b0e875b6638f848159db1636baece1baf74bfa5c7451273036f4c140fbff13d5` |
| `bevdet_r50_decoder.sdag.bin` | 16,384 | `97fc8ecb1f12e45764f9b812c843b0f59e605a3fda30290d1716fba3e2e2229b` |
| `weights.bin` | 19,438,528 | `bd598f8a1325ce2538a527748a5313022ec6a45b147d64f9112845aeeaf60427` |

## Reproduce

On the board, from the repository root:

```bash
sh tools/verify.sh --chip a1000 bevdet_r50
sh tools/benchmark.sh bevdet_r50 --chip a1000
```
