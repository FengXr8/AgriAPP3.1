"""
临时脚本：生成随机初始化权重 + 导出 ONNX，用于代码链路验证（不需要真实训练）

用途：在 PlantVillage 数据集下载完成前，快速拿到可用的 best_weight.pth 和 disease_model.onnx，
     验证 inference_service / main.py / Java 端到端链路是否打通。
     注意：此模型是随机权重，识别结果不具备任何实际参考价值！

用法：cd training ; python gen_dummy_weight.py
"""
import os
import sys
import torch
import torch.nn as nn
from torchvision.models import mobilenet_v3_small

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.normpath(os.path.join(BASE_DIR, "..", "models"))
os.makedirs(MODELS_DIR, exist_ok=True)

WEIGHT_PATH = os.path.join(MODELS_DIR, "best_weight.pth")
ONNX_PATH = os.path.join(MODELS_DIR, "disease_model.onnx")
NUM_CLASSES = 38
OPSET_VERSION = 17


def build_model() -> nn.Module:
    model = mobilenet_v3_small(weights=None)
    model.classifier[-1] = nn.Linear(model.classifier[-1].in_features, NUM_CLASSES)
    return model


def main():
    device = torch.device("cpu")
    print(f"[1/4] 构建 MobileNetV3-Small 模型 ({NUM_CLASSES} 类) ...")
    model = build_model().to(device)

    param_count = sum(p.numel() for p in model.parameters()) / 1e6
    print(f"      参数量: {param_count:.2f} M")

    print(f"[2/4] 保存随机权重到 {WEIGHT_PATH} ...")
    torch.save(model.state_dict(), WEIGHT_PATH)
    size_mb = os.path.getsize(WEIGHT_PATH) / 1024 / 1024
    print(f"      done, 文件大小: {size_mb:.2f} MB")

    print(f"[3/4] 导出 ONNX 模型 (opset={OPSET_VERSION}) -> {ONNX_PATH} ...")
    model.eval()
    dummy_input = torch.randn(1, 3, 224, 224, device=device)
    with torch.no_grad():
        torch.onnx.export(
            model,
            dummy_input,
            ONNX_PATH,
            input_names=["input"],
            output_names=["output"],
            opset_version=OPSET_VERSION,
            dynamic_axes={
                "input": {0: "batch"},
                "output": {0: "batch"},
            },
            do_constant_folding=True,
        )
    onnx_size_mb = os.path.getsize(ONNX_PATH) / 1024 / 1024
    print(f"      done, 文件大小: {onnx_size_mb:.2f} MB")

    print(f"[4/4] 校验 ONNX 模型 ...")
    try:
        import onnx
        onnx_model = onnx.load(ONNX_PATH)
        onnx.checker.check_model(onnx_model)
        print("      onnx.checker.check_model -> PASS")

        input_shape = [d.dim_value for d in onnx_model.graph.input[0].type.tensor_type.shape.dim]
        output_shape = [d.dim_value for d in onnx_model.graph.output[0].type.tensor_type.shape.dim]
        print(f"      输入 shape: {input_shape}")
        print(f"      输出 shape: {output_shape}")
        assert output_shape[-1] == NUM_CLASSES, f"输出类别数不对: {output_shape[-1]} != {NUM_CLASSES}"
    except ImportError:
        print("      [WARN] 未安装 onnx 包，跳过校验（pip install onnx 后可手动验证）")

    print("\n✅ 临时模型生成完成！")
    print(f"   - 权重: {WEIGHT_PATH}")
    print(f"   - ONNX: {ONNX_PATH}")
    print("   ⚠️  注意：此为随机初始化模型，仅用于验证代码链路，识别结果无实际意义。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
