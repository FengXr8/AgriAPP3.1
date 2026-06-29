import torch
import torch.nn as nn
from torchvision import transforms
from torchvision.models import mobilenet_v3_small
from PIL import Image

num_classes = 38
class_names = [
    "南瓜白粉病",
    "土豆健康叶片",
    "大豆健康叶片",
    "柑橘黄龙病",
    "树莓健康叶片",
    "桃子健康叶片",
    "桃树细菌性穿孔病",
    "樱桃健康叶片",
    "樱桃白粉病",
    "玉米健康叶片",
    "玉米大斑病",
    "玉米灰斑病",
    "玉米锈病",
    "甜椒健康叶片",
    "甜椒细菌性斑点病",
    "番茄健康叶片",
    "番茄叶霉病",
    "番茄斑枯病",
    "番茄早疫病",
    "番茄晚疫病",
    "番茄红蜘蛛虫害",
    "番茄细菌性斑点病",
    "番茄花叶病毒病",
    "番茄轮纹斑病",
    "番茄黄化曲叶病毒",
    "苹果健康叶片",
    "苹果斑点落叶病",
    "苹果锈病",
    "苹果黑腐病",
    "草莓健康叶片",
    "草莓叶焦病",
    "葡萄健康叶片",
    "葡萄霜霉病",
    "葡萄黑痘病",
    "葡萄黑麻疹病",
    "蓝莓健康叶片",
    "马铃薯早疫病",
    "马铃薯晚疫病"
]

weight_path = "../models/best_weight.pth"
test_img = r"D:\病虫害项目\ymdb.jpg"

device = torch.device("cpu")
model = mobilenet_v3_small(pretrained=False)
model.classifier[-1] = nn.Linear(model.classifier[-1].in_features, num_classes)
model.load_state_dict(torch.load(weight_path, map_location=device))
model.eval()

trans = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
])
img = Image.open(test_img).convert("RGB")
img_tensor = trans(img).unsqueeze(0).to(device)

with torch.no_grad():
    output = model(img_tensor)
pred = torch.argmax(output, dim=1).item()
print(f"图片预测病害类别编号：{pred}，病害名称：{class_names[pred]}")