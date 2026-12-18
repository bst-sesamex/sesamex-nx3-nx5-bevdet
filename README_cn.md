[English](./README.md) | 简体中文

# BEVDet

适用平台为 NX-3（Kalos 开发板，A1000 芯片）和 NX-5（Aura 开发板，C1200 芯片）。

BEVDet 多相机 3D 目标检测（ResNet-50，256x704），在 NPU 上按图像编码器与 BEV 解码器两段部署。模型由 BSTNNX 8.3.1 为黑芝麻 NX-3（A1000）与 NX-5（C1200）编译；本仓库提供编译后的模型包、Python 与 C++ 示例、转换配置和测试报告。

## 概述

- **任务**：多相机 3D 检测
- **论文**：https://arxiv.org/abs/2112.11790
- **上游实现**：[HuangJunJie2017/BEVDet](https://github.com/HuangJunJie2017/BEVDet)
- **工具链**：BSTNNX 8.3.1 (`8.3.1-de1720ad`)
- **板端运行时**：libbsnnrt 0.13.0
训练代码不包含在本仓库中。

### 部署说明

- 分段：`encoder`（`[1,3,256,704]` → depth `[1,59,16,44]` 与特征 `[1,64,16,44]`，每个相机调用一次）与 `decoder`（`[1,64,128,128]` → 回归、高度、尺寸、朝向、速度与热力图）。
- 运行时示例在 NPU 上执行各编译段并输出原始张量。相机几何、视角变换（BEV pooling）与 3D 解码属于上游流程的主机侧步骤，不包含在本仓库中。

### 上游预训练权重下载

- 浮点 ONNX 发布包：Qualcomm AI Hub `bevdet` v0.68.0 — https://aihub.qualcomm.com/models/bevdet （代码：https://github.com/quic/ai-hub-models ，上游：https://github.com/HuangJunJie2017/BEVDet ）

## 支持的模型

| 模型 | 任务 | 输入 | 段数 | NX-3（A1000）单次分段合计折算 FPS | NX-5（C1200）单次分段合计折算 FPS |
|-|-|-|-:|-:|-:|
| `bevdet_r50` | 多相机 3D 检测 | 1x3x256x704 | 2 | 22.87 ([1](benchmarks/a1000/bevdet_r50_encoder-a1000/bev3d.md) + [2](benchmarks/a1000/bevdet_r50_decoder-a1000/bev3d.md)) | 42.12 ([1](benchmarks/c1200/bevdet_r50_encoder-c1200/bev3d.md) + [2](benchmarks/c1200/bevdet_r50_decoder-c1200/bev3d.md)) |

基准测试按每包一次计时，仅输出原始张量。图像段按单路输入计时，多路相机重复调用、主机侧几何变换和解码均不计入。

每个模型包使用随机输入，batch 为 1。首次预热后，在板端用单调时钟仅测量 `bsnn_run` 和 `bsnn_wait`，不计输入复制、显式内存同步及 CPU 前后处理。每轮执行 N 次并计算平均时延，取 3 轮平均时延的中位数。折算 FPS 为 1000 除以时延（毫秒）。单包速率采用工具未舍入的时延换算，分段合计采用报告中各段的毫秒值。稳定性测试独立计数。多段模型按每个包独立测得的时延各计一次后求和，未计入段间处理和重复调用。此值不能代表完整任务吞吐量。 [测试方法](./evaluator/README_cn.md)

## 模型包

| 芯片 | 模型 | 包目录（按执行顺序） | 大小 | 编译配置 | 测试报告 |
|-|-|-|-:|-|-|
| A1000 | `bevdet_r50` | `bevdet_r50_encoder-a1000` → `bevdet_r50_decoder-a1000` | 48.3 MiB | [1](conversion/configs/a1000/bevdet_r50_encoder-a1000/bev3d.yaml) [2](conversion/configs/a1000/bevdet_r50_decoder-a1000/bev3d.yaml) | [1](benchmarks/a1000/bevdet_r50_encoder-a1000/bev3d.md) [2](benchmarks/a1000/bevdet_r50_decoder-a1000/bev3d.md) |
| C1200 | `bevdet_r50` | `bevdet_r50_encoder-c1200` → `bevdet_r50_decoder-c1200` | 53.8 MiB | [1](conversion/configs/c1200/bevdet_r50_encoder-c1200/bev3d.yaml) [2](conversion/configs/c1200/bevdet_r50_decoder-c1200/bev3d.yaml) | [1](benchmarks/c1200/bevdet_r50_encoder-c1200/bev3d.md) [2](benchmarks/c1200/bevdet_r50_decoder-c1200/bev3d.md) |

模型包在本仓库 `model/<芯片>/<包目录>/` 下，克隆后可直接在板端使用。执行 `sh tools/verify.sh --chip <芯片> <模型>` 按 `manifest.yaml` 校验每个文件的 SHA256。

## 目录结构

```text
.
├── README.md / README_cn.md
├── LICENSE                                # MIT 许可
├── manifest.yaml                          # 模型索引与逐文件 SHA256
├── model/<chip>/<package>/                # 编译后的模型包
├── conversion/                            # 导出脚本与编译配置
├── benchmarks/<chip>/<package>/<task>.md  # 逐包测试报告
├── runtime/{common,cpp,python}/           # Python 与 C++ 示例、公共头文件
├── evaluator/                             # 性能与精度评测说明
├── test_data/                             # 示例输入与参考输出
├── tools/                                 # zoo.py、校验 / 运行 / 测速脚本、bsnn_bench
```

## 快速开始

板端需要：libbsnnrt 0.13.0 与 PyBSNN，Python 3 及 numpy、opencv-python、PyYAML，C++ 示例需要 g++ / CMake。

在板端执行 `python3 -c "import pybsnn"` 检查依赖。若未安装，请从目标板系统镜像配套的 SDK 发布包获取匹配 Python ABI 和 libbsnnrt 的 wheel，复制到板端后执行以下命令。仓库不含 wheel。

```bash
read -r -p "PyBSNN wheel path: " PYBSNN_WHEEL
sh tools/install_pybsnn.sh "$PYBSNN_WHEEL"
```

```bash
# 板端，在仓库根目录执行（在 A1000 平台上使用 --chip a1000）
python3 tools/zoo.py list
sh tools/verify.sh --chip c1200 bevdet_r50
sh tools/run.sh bevdet_r50 --chip c1200
sh tools/benchmark.sh bevdet_r50 --chip c1200

# Python 示例（PyBSNN）
(cd runtime/python && python3 pybsnn_demo.py)

# C++ 示例（板端原生编译）
sh tools/build.sh
(cd runtime/cpp && bash run_demo.sh)
```

自行转换与编译模型见 [conversion/README_cn.md](./conversion/README_cn.md)。

## 许可

本仓库的代码与文档采用 MIT 许可，见 [LICENSE](./LICENSE)。

模型源自下列第三方项目与数据集，使用、再分发编译后的模型时须同时遵守其许可：

| 组件 | 来源 | 许可 |
|-|-|-|
| 模型代码 | [HuangJunJie2017/BEVDet](https://github.com/HuangJunJie2017/BEVDet) | Apache-2.0 |
| 浮点 ONNX | [Qualcomm AI Hub `bevdet` v0.68.0](https://github.com/quic/ai-hub-models) | BSD-3-Clause (code); model asset terms on the AI Hub model page |
| 训练数据 | [nuScenes (CC BY-NC-SA 4.0)](https://www.nuscenes.org/terms-of-use) | CC BY-NC-SA 4.0 |
