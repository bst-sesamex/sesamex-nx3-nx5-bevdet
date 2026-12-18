# BEVDet · `bevdet_r50_encoder-a1000`

Multi-camera 3D detection · NX-3 (A1000) · BSTNNX `8.3.1-de1720ad` · model `bevdet_r50` · part 1 of 2 (`encoder`)

Parts in execution order: **`bevdet_r50_encoder-a1000`** → [`bevdet_r50_decoder-a1000`](../../../benchmarks/a1000/bevdet_r50_decoder-a1000/bev3d.md)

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
| Latency (median) | **20.444 ms** (rounds: 20.424, 20.444, 20.446 ms, 20 inferences per round) |
| Equivalent rate | **48.91 FPS** |
| Probe latency | 20.411 ms |
| NPU memory | 86.4 MiB (weights 29.7 MiB, internal 53.8 MiB, I/O 2.9 MiB) |
| Stability | 236 inferences in 5.02 s, 0 failures |
| `bevdet_r50` (each package once) | **43.730 ms / 22.87 FPS** |
| Model UID | `0x827c754c` |

Equivalent FPS uses the unrounded package latency. A split-model estimate sums the displayed per-package latencies once each, excluding inter-stage work and repeated calls. Stability counts use a separate wall-clock interval. This timing test does not validate output accuracy.

## Inputs and outputs

| Tensor | Shape | Type | Format | Layout |
|-|-|-|-|-|
| input `image` | 1x3x256x704 | INT8 | DEFAULT | DWH |
| outputs | 2 tensors | | | |

## Package

Directory `model/a1000/bevdet_r50_encoder-a1000/`, compiled from [`conversion/configs/a1000/bevdet_r50_encoder-a1000/bev3d.yaml`](../../../conversion/configs/a1000/bevdet_r50_encoder-a1000/bev3d.yaml).

| File | Size (bytes) | SHA256 |
|-|-:|-|
| `bevdet_r50_encoder.ModelGraph.bin` | 296 | `94f26438eb06da874f1e2ac1d7aff12a5380e42a58a9b5f5e8f8bf1f3704924a` |
| `bevdet_r50_encoder.ModelGraph.bin.txt` | 5,029 | `9be8df2456a99c5dd75c772426ab4b6d944e0981bf3c1e8b422888f43aae6991` |
| `bevdet_r50_encoder.meta` | 2,128 | `93b1b6718abdf00e2d8e8946e80878c9b3e7688fc17d38d3eeab568b681c550f` |
| `bevdet_r50_encoder.sdag.bin` | 29,696 | `83980e8fe3f582f549ff63672477d4c8dfddd314bd7f89776f711cc79e43c3d8` |
| `weights.bin` | 31,145,664 | `a83ab0d848ad0850e1a848c6d60111f976c10e161eda05cfb591f2fb7d6c93f0` |

## Reproduce

On the board, from the repository root:

```bash
sh tools/verify.sh --chip a1000 bevdet_r50
sh tools/benchmark.sh bevdet_r50 --chip a1000
```
