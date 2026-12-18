import numpy as np
import onnx
from onnx import helper, numpy_helper, TensorProto
import onnxruntime as ort
from pathlib import Path

def strip_opset18_attrs(graph):
    for n in graph.node:
        if n.op_type == "Resize":
            keep = [a for a in n.attribute if a.name not in ("keep_aspect_ratio_policy", "antialias", "axes")]
            del n.attribute[:]
            n.attribute.extend(keep)

prep_dir = Path("./work/model/BEVDET/onnx")
prep_dir.mkdir(parents=True, exist_ok=True)

# 1. Decoder: downgrade opset 21 -> 17, ir -> 8
dec_src = "./work/pretrained/52_bevdet/bevdet-onnx-float/decoder_onnx/decoder.onnx"
dec_dst = str(prep_dir / "bevdet_r50_decoder.onnx")
md = onnx.load(dec_src, load_external_data=True)
strip_opset18_attrs(md.graph)
md.ir_version = 8
for op in md.opset_import:
    if op.domain in ("", "ai.onnx"):
        op.version = 17
onnx.checker.check_model(md)
onnx.save(md, dec_dst)
print("Saved decoder opset=17:", dec_dst)

# 2. Encoder: strip nodes 0..3 (batch reshape + RGB->BGR GatherND) & trailing 5D reshapes 133..134,
#    set single-camera input [1, 3, 256, 704] -> depth [1, 59, 16, 44], feat [1, 64, 16, 44], opset=17
enc_src = "./work/pretrained/52_bevdet/bevdet-onnx-float/encoder_onnx/encoder.onnx"
enc_dst = str(prep_dir / "bevdet_r50_encoder.onnx")
me_orig = onnx.load(enc_src, load_external_data=True)

kept_nodes = list(me_orig.graph.node[4:133])
assert kept_nodes[0].input[0] == "index"
kept_nodes[0].input[0] = "image"
resize_size_inputs = set()
for n in kept_nodes:
    if n.op_type == "Resize" and len(n.input) >= 4 and n.input[3]:
        resize_size_inputs.add(n.input[3])
    for idx, o in enumerate(n.output):
        if o == "softmax":
            n.output[idx] = "depth"
        elif o == "val_20":
            n.output[idx] = "feat"

used_inputs = set()
for n in kept_nodes:
    used_inputs.update(n.input)
kept_inits = []
for init in me_orig.graph.initializer:
    if init.name not in used_inputs:
        continue
    if init.name in resize_size_inputs:
        arr = numpy_helper.to_array(init).copy()
        if arr.ndim == 1 and len(arr) == 4 and arr[0] == 6:
            print("Patched Resize sizes:", init.name, arr, "->", [1, *arr[1:]])
            arr[0] = 1
            init = numpy_helper.from_array(arr, name=init.name)
    kept_inits.append(init)

new_in = helper.make_tensor_value_info("image", TensorProto.FLOAT, [1, 3, 256, 704])
new_out_d = helper.make_tensor_value_info("depth", TensorProto.FLOAT, [1, 59, 16, 44])
new_out_f = helper.make_tensor_value_info("feat", TensorProto.FLOAT, [1, 64, 16, 44])

new_graph = helper.make_graph(kept_nodes, "bevdet_r50_encoder", [new_in], [new_out_d, new_out_f], initializer=kept_inits)
strip_opset18_attrs(new_graph)
me_new = helper.make_model(new_graph, opset_imports=[helper.make_opsetid("", 17)])
me_new.ir_version = 8
me_new = onnx.shape_inference.infer_shapes(me_new)
onnx.checker.check_model(me_new)
onnx.save(me_new, enc_dst)
print("Saved encoder opset=17:", enc_dst)

# 3. Verify numerical equivalence on ORT
rng = np.random.default_rng(42)
x_6cam = rng.random((1, 18, 256, 704), dtype=np.float32)
sess_orig = ort.InferenceSession(enc_src, providers=["CPUExecutionProvider"])
d_orig, f_orig = sess_orig.run(None, {"image": x_6cam})
x_cam0_bgr = x_6cam.reshape(6, 3, 256, 704)[0:1, [2, 1, 0], :, :]
sess_new = ort.InferenceSession(enc_dst, providers=["CPUExecutionProvider"])
d_new, f_new = sess_new.run(None, {"image": x_cam0_bgr})
print("Encoder cam0 max_diff depth:", np.max(np.abs(d_orig[0, 0:1] - d_new)), "feat:", np.max(np.abs(f_orig[0, 0:1] - f_new)))

x_bev = rng.random((1, 64, 128, 128), dtype=np.float32)
sd_orig = ort.InferenceSession(dec_src, providers=["CPUExecutionProvider"]).run(None, {"bev_feature": x_bev})
sd_new = ort.InferenceSession(dec_dst, providers=["CPUExecutionProvider"]).run(None, {"bev_feature": x_bev})
print("Decoder max_diff:", max(np.max(np.abs(a - b)) for a, b in zip(sd_orig, sd_new)))
