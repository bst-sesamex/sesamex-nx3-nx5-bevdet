[English](./README.md) | 简体中文

# BEVDet 模型转换

`model/` 下的模型包由 `configs/` 中的配置经 BSTNNX 8.3.1 工具链（`bstnnx_run`，编译器版本 `8.3.1-de1720ad`）编译得到。训练代码不包含在本仓库中。

## 上游预训练权重下载

- 浮点 ONNX 发布包：Qualcomm AI Hub `bevdet` v0.68.0 — https://aihub.qualcomm.com/models/bevdet （代码：https://github.com/quic/ai-hub-models ，上游：https://github.com/HuangJunJie2017/BEVDet ）

## 步骤

1. **浮点模型**：每个发布模型包所用的浮点 ONNX 都在 `assets/` 下，配置中的 `model_path` 指向它。需要时可用下列脚本从上游权重重新导出。
2. **校准数据**：校准数据不随仓库提供，请自行准备，放到配置中 `input_data_set_path` 指定的目录（见下表“校准输入”列）：`image_folder_data_reader` 用图像，`npy_folder_data_reader` 用 `.npy` 文件。标为“随机”的配置使用 `random_data_reader`，不需要数据。分段模型的后续段，校准数据是前一段对同一批输入的量化输出。
3. **编译**　在已安装 BSTNNX 8.3.1 的主机环境中，从仓库根目录执行以下命令。

```bash
cd conversion
bstnnx_run --config configs/a1000/bevdet_r50_encoder-a1000/bev3d.yaml
bstnnx_run --config configs/a1000/bevdet_r50_decoder-a1000/bev3d.yaml
```

4. **验证产物**　将新生成的模型包保存在独立目录中验证，保留发布包及原始校验值。维护者发布新版本时再一起更新模型、配置、校验清单和测试报告。

脚本与配置中的路径均相对于 `conversion/`；导出脚本默认上游代码、权重与中间文件位于 `./work/`，请按实际环境调整。

## 脚本

- [`scripts/prep_bevdet_onnx.py`](./scripts/prep_bevdet_onnx.py)：由浮点发布包整理 BEVDet encoder 与 decoder ONNX（去除 opset-18 Resize 属性）。

## 编译配置

| 芯片 | 包目录 | 配置 | 浮点模型（`model_path`） | 随附 | 校准输入 |
|-|-|-|-|-|-|
| A1000 | `bevdet_r50_encoder-a1000` | [configs/a1000/bevdet_r50_encoder-a1000/bev3d.yaml](configs/a1000/bevdet_r50_encoder-a1000/bev3d.yaml) | `./assets/onnx/bevdet_r50_encoder.onnx` | 是 | 随机 |
| A1000 | `bevdet_r50_decoder-a1000` | [configs/a1000/bevdet_r50_decoder-a1000/bev3d.yaml](configs/a1000/bevdet_r50_decoder-a1000/bev3d.yaml) | `./assets/onnx/bevdet_r50_decoder.onnx` | 是 | 随机 |
| C1200 | `bevdet_r50_encoder-c1200` | [configs/c1200/bevdet_r50_encoder-c1200/bev3d.yaml](configs/c1200/bevdet_r50_encoder-c1200/bev3d.yaml) | `./assets/onnx/bevdet_r50_encoder.onnx` | 是 | 随机 |
| C1200 | `bevdet_r50_decoder-c1200` | [configs/c1200/bevdet_r50_decoder-c1200/bev3d.yaml](configs/c1200/bevdet_r50_decoder-c1200/bev3d.yaml) | `./assets/onnx/bevdet_r50_decoder.onnx` | 是 | 随机 |

## 输入格式

各配置中的 `Quant.inputs[].image_process_config` 定义了编译后模型在 NPU 上执行的颜色转换、均值与缩放。运行时按包内 `.meta` 描述送入原始的平面 uint8 图像，不能重复这些步骤。
