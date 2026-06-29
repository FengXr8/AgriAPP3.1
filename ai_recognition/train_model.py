# 农业病虫害图像识别模型训练
# 使用 MobileNetV3 作为骨干网络

import os
import json
import argparse
from pathlib import Path
from PIL import Image

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, Dataset, random_split
from torchvision import transforms, models
from torchvision.models import MobileNet_V3_Small_Weights
from tqdm import tqdm
import matplotlib.pyplot as plt

# 自定义数据集类，支持中文文件夹名
class CustomImageDataset(Dataset):
    def __init__(self, root_dir, transform=None, dataset_name="dataset"):
        self.root_dir = os.path.abspath(root_dir)  # 转换为绝对路径
        self.transform = transform
        self.dataset_name = dataset_name
        self.samples = []
        self.classes = []
        self.class_to_idx = {}
        self.total_samples = 0
        
        self._load_dataset()
    
    def _load_dataset(self):
        print(f"\n{'='*60}")
        print(f"正在加载 {self.dataset_name} 数据集")
        print(f"数据集路径: {self.root_dir}")
        
        # 先判断顶层文件夹是否存在
        if not os.path.exists(self.root_dir):
            print(f"错误：路径不存在 -> {self.root_dir}")
            return
        
        # 获取所有类别文件夹
        cls_list = os.listdir(self.root_dir)
        print(f"检测到 {self.dataset_name} 下总文件夹数量：{len(cls_list)}")
        
        # 过滤出目录并排序
        class_dirs = sorted([d for d in cls_list if os.path.isdir(os.path.join(self.root_dir, d))])
        print(f"有效类别目录数量：{len(class_dirs)}")
        
        for idx, class_name in enumerate(class_dirs):
            self.classes.append(class_name)
            self.class_to_idx[class_name] = idx
            
            class_path = os.path.join(self.root_dir, class_name)
            image_files = []
            
            # 收集该类别的所有图片文件（与check_data.py完全一致）
            for f in os.listdir(class_path):
                lower_name = f.lower()
                if lower_name.endswith((".jpg", ".png", ".jpeg")):
                    image_files.append(f)
            
            # 打印每类的图片数量
            print(f"  [{idx}] {class_name}: {len(image_files)} 张图片")
            
            # 添加到samples
            for file in image_files:
                full_path = os.path.join(class_path, file)
                self.samples.append((full_path, idx))
            
            self.total_samples += len(image_files)
        
        print(f"\n{self.dataset_name} 数据集加载完成")
        print(f"总类别数: {len(self.classes)}")
        print(f"总样本数: {self.total_samples}")
        print(f"{'='*60}")
    
    def __len__(self):
        return len(self.samples)
    
    def __getitem__(self, idx):
        img_path, label = self.samples[idx]
        image = Image.open(img_path).convert('RGB')
        
        if self.transform:
            image = self.transform(image)
        
        return image, label

# 数据增强和预处理
train_transform = transforms.Compose([
    transforms.RandomResizedCrop(224),
    transforms.RandomHorizontalFlip(),
    transforms.RandomVerticalFlip(),
    transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

val_test_transform = transforms.Compose([
    transforms.Resize(256),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

def main(args):
    # 加载数据集（使用自定义数据集类，支持中文文件夹名）
    train_dataset = CustomImageDataset(args.train_dir, transform=train_transform, dataset_name="训练集")
    val_dataset = CustomImageDataset(args.val_dir, transform=val_test_transform, dataset_name="验证集")
    test_dataset = CustomImageDataset(args.test_dir, transform=val_test_transform, dataset_name="测试集")
    
    # 第一时间打印数据集统计，确认读取成功
    print(f"\n{'='*60}")
    print("===== 数据集统计汇总 =====")
    print(f"训练集类别数: {len(train_dataset.classes)}")
    print(f"训练集样本数: {len(train_dataset)}")
    print(f"验证集类别数: {len(val_dataset.classes)}")
    print(f"验证集样本数: {len(val_dataset)}")
    print(f"测试集类别数: {len(test_dataset.classes)}")
    print(f"测试集样本数: {len(test_dataset)}")
    print(f"{'='*60}")
    
    # 检查是否加载成功
    if len(train_dataset) == 0:
        print("错误：训练集样本数为0，请检查数据集路径！")
        return
    if len(val_dataset) == 0:
        print("错误：验证集样本数为0，请检查数据集路径！")
        return
    
    # 创建数据加载器
    train_loader = DataLoader(train_dataset, batch_size=args.batch_size, shuffle=True, num_workers=4)
    val_loader = DataLoader(val_dataset, batch_size=args.batch_size, shuffle=False, num_workers=4)
    test_loader = DataLoader(test_dataset, batch_size=args.batch_size, shuffle=False, num_workers=4)
    
    # 保存类别映射
    class_to_idx = train_dataset.class_to_idx
    idx_to_class = {v: k for k, v in class_to_idx.items()}
    
    with open(os.path.join(args.output_dir, 'class_mapping.json'), 'w', encoding='utf-8') as f:
        json.dump({'class_to_idx': class_to_idx, 'idx_to_class': idx_to_class}, f, ensure_ascii=False, indent=2)
    
    # 创建模型
    model = models.mobilenet_v3_small(weights=MobileNet_V3_Small_Weights.IMAGENET1K_V1)
    
    # 修改最后一层以适应我们的类别数
    num_classes = len(train_dataset.classes)
    model.classifier[-1] = nn.Linear(model.classifier[-1].in_features, num_classes)
    
    # 移动到设备
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    model = model.to(device)
    print(f"\n使用设备: {device}")
    
    # 定义损失函数和优化器
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=args.lr, weight_decay=args.weight_decay)
    scheduler = optim.lr_scheduler.StepLR(optimizer, step_size=10, gamma=0.1)
    
    # 训练循环
    best_val_acc = 0.0
    train_losses = []
    val_losses = []
    train_accs = []
    val_accs = []
    
    for epoch in range(args.epochs):
        model.train()
        train_loss = 0.0
        train_correct = 0
        train_total = 0
        
        progress_bar = tqdm(train_loader, desc=f"Epoch {epoch+1}/{args.epochs} - Train")
        for images, labels in progress_bar:
            images, labels = images.to(device), labels.to(device)
            
            optimizer.zero_grad()
            
            outputs = model(images)
            loss = criterion(outputs, labels)
            
            loss.backward()
            optimizer.step()
            
            train_loss += loss.item() * images.size(0)
            _, predicted = torch.max(outputs.data, 1)
            train_total += labels.size(0)
            train_correct += (predicted == labels).sum().item()
            
            progress_bar.set_postfix({
                'loss': train_loss / train_total,
                'acc': train_correct / train_total
            })
        
        train_losses.append(train_loss / train_total)
        train_accs.append(train_correct / train_total)
        
        # 验证
        model.eval()
        val_loss = 0.0
        val_correct = 0
        val_total = 0
        
        with torch.no_grad():
            for images, labels in val_loader:
                images, labels = images.to(device), labels.to(device)
                outputs = model(images)
                loss = criterion(outputs, labels)
                
                val_loss += loss.item() * images.size(0)
                _, predicted = torch.max(outputs.data, 1)
                val_total += labels.size(0)
                val_correct += (predicted == labels).sum().item()
        
        val_losses.append(val_loss / val_total)
        val_accs.append(val_correct / val_total)
        
        print(f"Epoch {epoch+1}/{args.epochs}")
        print(f"Train Loss: {train_losses[-1]:.4f}, Train Acc: {train_accs[-1]:.4f}")
        print(f"Val Loss: {val_losses[-1]:.4f}, Val Acc: {val_accs[-1]:.4f}")
        
        # 保存最佳模型
        if val_accs[-1] > best_val_acc:
            best_val_acc = val_accs[-1]
            torch.save(model.state_dict(), os.path.join(args.output_dir, 'best_model.pth'))
            print(f"保存最佳模型，验证准确率: {best_val_acc:.4f}")
        
        scheduler.step()
    
    # 测试
    model.load_state_dict(torch.load(os.path.join(args.output_dir, 'best_model.pth')))
    model.eval()
    
    test_correct = 0
    test_total = 0
    with torch.no_grad():
        for images, labels in test_loader:
            images, labels = images.to(device), labels.to(device)
            outputs = model(images)
            _, predicted = torch.max(outputs.data, 1)
            test_total += labels.size(0)
            test_correct += (predicted == labels).sum().item()
    
    test_acc = test_correct / test_total
    print(f"\n测试准确率: {test_acc:.4f}")
    
    # 绘制训练曲线
    plt.figure(figsize=(12, 4))
    plt.subplot(1, 2, 1)
    plt.plot(train_losses, label='Train')
    plt.plot(val_losses, label='Val')
    plt.title('Loss')
    plt.legend()
    
    plt.subplot(1, 2, 2)
    plt.plot(train_accs, label='Train')
    plt.plot(val_accs, label='Val')
    plt.title('Accuracy')
    plt.legend()
    
    plt.savefig(os.path.join(args.output_dir, 'training_curve.png'))
    print("训练曲线已保存")
    
    # 导出为 ONNX 格式
    dummy_input = torch.randn(1, 3, 224, 224).to(device)
    torch.onnx.export(
        model,
        dummy_input,
        os.path.join(args.output_dir, 'model.onnx'),
        export_params=True,
        opset_version=11,
        do_constant_folding=True,
        input_names=['input'],
        output_names=['output'],
        dynamic_axes={'input': {0: 'batch_size'}, 'output': {0: 'batch_size'}}
    )
    print("ONNX 模型已导出")

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='训练病虫害识别模型')
    parser.add_argument('--train_dir', type=str, default='./dataset_processing/split_data/train', help='训练集目录')
    parser.add_argument('--val_dir', type=str, default='./dataset_processing/split_data/val', help='验证集目录')
    parser.add_argument('--test_dir', type=str, default='./dataset_processing/split_data/test', help='测试集目录')
    parser.add_argument('--output_dir', type=str, default='./models', help='输出目录')
    parser.add_argument('--batch_size', type=int, default=32, help='批次大小')
    parser.add_argument('--epochs', type=int, default=50, help='训练轮数')
    parser.add_argument('--lr', type=float, default=0.001, help='学习率')
    parser.add_argument('--weight_decay', type=float, default=1e-4, help='权重衰减')
    
    args = parser.parse_args()
    
    # 创建输出目录
    Path(args.output_dir).mkdir(parents=True, exist_ok=True)
    
    main(args)
