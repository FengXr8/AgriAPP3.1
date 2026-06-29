import os
import torch
import torch.nn as nn
from torchvision.models import mobilenet_v3_small

# 1. 路径配置，不用修改
weight_path = "../models/best_weight.pth"
onnx_save_path = "../models/disease_model.onnx"
num_classes = 38

# 2. 重建和训练时一模一样的模型结构
model = mobilenet_v3_small(pretrained=False)
model.classifier[-1] = nn.Linear(model.classifier[-1].in_features, num_classes)

# 3. 加载训练好的权重，CPU加载
device = torch.device("cpu")
model.load_state_dict(torch.load(weight_path, map_location=device))
model.eval()  # 推理模式

# 4. 构造虚拟输入，导出ONNX
dummy_input = torch.randn(1, 3, 224, 224)
torch.onnx.export(
    model,
    dummy_input,
    onnx_save_path,
    input_names=["input"],
    output_names=["output"]
)
print(f"ONNX模型导出成功！保存路径：{onnx_save_path}")