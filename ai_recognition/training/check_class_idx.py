from torchvision.datasets import ImageFolder

# 你的数据集根目录，直接复制你电脑路径
dataset_root = r"D:\病虫害项目\pest-disease-ai\dataset"

# 加载数据集，自动读取分类
dataset = ImageFolder(dataset_root)

print("===== 编号 | 病害名称 =====")
for index, disease_name in enumerate(dataset.classes):
    print(f"{index:2d}  |  {disease_name}")