# BEVDet · `bevdet_r50_encoder-c1200`

Multi-camera 3D detection · NX-5 (C1200) · BSTNNX `8.3.1-de1720ad` · model `bevdet_r50` · part 1 of 2 (`encoder`)

Parts in execution order: **`bevdet_r50_encoder-c1200`** → [`bevdet_r50_decoder-c1200`](../../../benchmarks/c1200/bevdet_r50_decoder-c1200/bev3d.md)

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
| Latency (median) | **10.727 ms** (rounds: 10.720, 10.727, 10.732 ms, 50 inferences per round) |
| Equivalent rate | **93.22 FPS** |
| Probe latency | 10.691 ms |
| NPU memory | 94.6 MiB (weights 35.2 MiB, internal 56.5 MiB, I/O 2.9 MiB) |
| Stability | 449 inferences in 5.00 s, 0 failures |
| `bevdet_r50` (each package once) | **23.741 ms / 42.12 FPS** |
| Model UID | `0x43132728` |

Equivalent FPS uses the unrounded package latency. A split-model estimate sums the displayed per-package latencies once each, excluding inter-stage work and repeated calls. Stability counts use a separate wall-clock interval. This timing test does not validate output accuracy.

## Inputs and outputs

| Tensor | Shape | Type | Format | Layout |
|-|-|-|-|-|
| input `image` | 1x3x256x704 | INT8 | DEFAULT | DWH |
| outputs | 2 tensors | | | |

## Package

Directory `model/c1200/bevdet_r50_encoder-c1200/`, compiled from [`conversion/configs/c1200/bevdet_r50_encoder-c1200/bev3d.yaml`](../../../conversion/configs/c1200/bevdet_r50_encoder-c1200/bev3d.yaml).

| File | Size (bytes) | SHA256 |
|-|-:|-|
| `bevdet_r50_encoder.ModelGraph.bin` | 296 | `94f26438eb06da874f1e2ac1d7aff12a5380e42a58a9b5f5e8f8bf1f3704924a` |
| `bevdet_r50_encoder.ModelGraph.bin.txt` | 5,029 | `9be8df2456a99c5dd75c772426ab4b6d944e0981bf3c1e8b422888f43aae6991` |
| `bevdet_r50_encoder.meta` | 2,126 | `5aaec83aefe32aa6fd4cb41bbf91fc6cbadc7a2b728d9ca9b182532992e2276c` |
| `bevdet_r50_encoder.sdag.bin` | 29,696 | `82389fc15366ae9937a0039b476930decdb07bc43bc95537953f648caee6688a` |
| `weights.bin` | 36,912,832 | `dce00acf38f797c312bf8eb565668ac30eb6b2592a7e4c8c58be9fbbe4286fe3` |

## Reproduce

On the board, from the repository root:

```bash
sh tools/verify.sh --chip c1200 bevdet_r50
sh tools/benchmark.sh bevdet_r50 --chip c1200
```
