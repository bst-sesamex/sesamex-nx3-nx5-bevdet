# BEVDet · `bevdet_r50_decoder-c1200`

Multi-camera 3D detection · NX-5 (C1200) · BSTNNX `8.3.1-de1720ad` · model `bevdet_r50` · part 2 of 2 (`decoder`)

Parts in execution order: [`bevdet_r50_encoder-c1200`](../../../benchmarks/c1200/bevdet_r50_encoder-c1200/bev3d.md) → **`bevdet_r50_decoder-c1200`**

## Test environment

| Item | Value |
|---|---|
| Board | Aura · NX-5 (C1200) |
| System | BST OS `V2.1.1_20261210-224245_391612`, kernel `6.1.64-rt17` |
| Runtime | libbsnnrt `0.13.0`, bstnpu `0.2.3`, firmware `master-v8.0.0`, auto engine |
| Tool | `tools/bench/bsnn_bench` (native C++17 build) |
| Method | Random input, batch 1. One untimed warm-up. Each of three rounds averages N synchronous `bsnn_run` + `bsnn_wait` calls. Report the median of the round means. Exclude input copies, explicit memory synchronization, CPU preprocessing and postprocessing. |
| Round length | A separate probe selects 50, 20, 8 or 3 calls per round at thresholds of 15, 80 and 300 ms. |
| Stability | Separate back-to-back run for at least 5 seconds after timing. |
| Date | 2026-12-18 |

## Results

| Item | Value |
|---|---|
| Timing status | Completed |
| Latency (median) | **13.014 ms** (rounds: 13.014, 13.018, 13.014 ms, 50 inferences per round) |
| Equivalent rate | **76.84 FPS** |
| Probe latency | 13.005 ms |
| NPU memory | 43.2 MiB (weights 18.5 MiB, internal 21.9 MiB, I/O 2.8 MiB) |
| Stability | 379 inferences in 5.01 s, 0 failures |
| `bevdet_r50` (each package once) | **23.741 ms / 42.12 FPS** |
| Model UID | `0xb31fa9aa` |

Equivalent FPS uses the unrounded package latency. A split-model estimate sums the displayed per-package latencies once each, excluding inter-stage work and repeated calls. Stability counts use a separate wall-clock interval. This timing test does not validate output accuracy.

## Inputs and outputs

| Tensor | Shape | Type | Format | Layout |
|-|-|-|-|-|
| input `bev_feature` | 1x64x128x128 | INT8 | DEFAULT | DWH |
| outputs | 6 tensors | | | |

## Package

Directory `model/c1200/bevdet_r50_decoder-c1200/`, compiled from [`conversion/configs/c1200/bevdet_r50_decoder-c1200/bev3d.yaml`](../../../conversion/configs/c1200/bevdet_r50_decoder-c1200/bev3d.yaml).

| File | Size (bytes) | SHA256 |
|-|-:|-|
| `bevdet_r50_decoder.ModelGraph.bin` | 160 | `f65715aa75e861e0bfa3f6a8b1f91747fd2d6e2f7d0c6802eeaf33dd898f0b50` |
| `bevdet_r50_decoder.ModelGraph.bin.txt` | 2,606 | `1ecd86d5fe0040d18928cc5cd6c087f4fb3d70e33f06457a1c73f613c92e2803` |
| `bevdet_r50_decoder.meta` | 4,476 | `f974231ad111b03303ebe22f21cac784841f98aabe79333af440561c44c41e0c` |
| `bevdet_r50_decoder.sdag.bin` | 15,872 | `7d04c2f3e0572fa5edff40793e27e0c8a938e1c682c0540f7ee2d4392509779a` |
| `weights.bin` | 19,438,528 | `11cbcafc690a3c9afe197b22568585e9ef2bacd0c1071f18c408a6ab9214a542` |

## Reproduce

On the board, from the repository root:

```bash
sh tools/verify.sh --chip c1200 bevdet_r50
sh tools/benchmark.sh bevdet_r50 --chip c1200
```
