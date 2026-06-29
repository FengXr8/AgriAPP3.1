
import os
import sys
import torch
import torch.nn as nn
from torchvision.models import mobilenet_v3_small

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(BASE_DIR, "models")
os.makedirs(MODELS_DIR, exist_ok=True)

WEIGHT_PATH = os.path.join(MODELS_DIR, "best_weight.pth")
ONNX_PATH = os.path.join(MODELS_DIR, "disease_model.onnx")
NUM_CLASSES = 38
OPSET_VERSION = 17


def build_model():
    model = mobilenet_v3_small(weights=None)
    model.classifier[-1] = nn.Linear(model.classifier[-1].in_features, NUM_CLASSES)
    return model


def main():
    device = torch.device("cpu")
    print(f"[1/4] Building MobileNetV3-Small ({NUM_CLASSES} classes) ...")
    sys.stdout.flush()
    model = build_model().to(device)

    param_count = sum(p.numel() for p in model.parameters()) / 1e6
    print(f"      Params: {param_count:.2f} M")
    sys.stdout.flush()

    print(f"[2/4] Saving random weights to {WEIGHT_PATH} ...")
    sys.stdout.flush()
    torch.save(model.state_dict(), WEIGHT_PATH)
    size_mb = os.path.getsize(WEIGHT_PATH) / 1024 / 1024
    print(f"      done, size: {size_mb:.2f} MB")
    sys.stdout.flush()

    print(f"[3/4] Exporting ONNX (opset={OPSET_VERSION}) -> {ONNX_PATH} ...")
    sys.stdout.flush()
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
    print(f"      done, size: {onnx_size_mb:.2f} MB")
    sys.stdout.flush()

    print(f"[4/4] Verifying ONNX model ...")
    sys.stdout.flush()
    try:
        import onnx
        onnx_model = onnx.load(ONNX_PATH)
        onnx.checker.check_model(onnx_model)
        print("      onnx.checker.check_model -> PASS")

        input_shape = [d.dim_value for d in onnx_model.graph.input[0].type.tensor_type.shape.dim]
        output_shape = [d.dim_value for d in onnx_model.graph.output[0].type.tensor_type.shape.dim]
        print(f"      Input shape: {input_shape}")
        print(f"      Output shape: {output_shape}")
    except ImportError:
        print("      [WARN] onnx package not installed, skip check")

    print("\n[OK] Temp model generated!")
    print(f"   - Weight: {WEIGHT_PATH}")
    print(f"   - ONNX: {ONNX_PATH}")
    sys.stdout.flush()
    return 0


if __name__ == "__main__":
    sys.exit(main())
