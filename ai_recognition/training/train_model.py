import os
import logging
from PIL import Image
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from torchvision import transforms
from torchvision.models import mobilenet_v3_small
import argparse
from tqdm import tqdm

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

class CustomImageDataset(Dataset):
    def __init__(self, split_path, transform=None):
        self.transform = transform
        self.split_path = split_path
        self.label_map = {}
        self.class_names = []
        
        # 只读取分类名称，不遍历所有图片
        cls_names = sorted([d for d in os.listdir(split_path) if os.path.isdir(os.path.join(split_path, d))])
        for label_id, cls_name in enumerate(cls_names):
            self.label_map[cls_name] = label_id
            self.class_names.append(cls_name)
        
        # 延迟加载：只保存路径模板，不遍历所有图片
        self.file_cache = {}  # 缓存每个类别的文件列表
        logging.info(f"数据集路径 {split_path}，共 {len(self.class_names)} 个类别")

    def __len__(self):
        # 计算总样本数（遍历所有类别）
        total = 0
        for cls_name in self.class_names:
            cls_path = os.path.join(self.split_path, cls_name)
            if cls_name not in self.file_cache:
                self.file_cache[cls_name] = [f for f in os.listdir(cls_path) if f.lower().endswith((".jpg", ".jpeg", ".png"))]
            total += len(self.file_cache[cls_name])
        return total

    def __getitem__(self, idx):
        # 根据索引找到对应的类别和图片
        # 这里需要改进索引逻辑，这里简化为先构建所有路径（一次性）
        # 由于上面改成了延迟加载，这里还是需要构建完整列表，但只构建一次
        if not hasattr(self, 'samples'):
            self.samples = []
            for cls_name in self.class_names:
                cls_path = os.path.join(self.split_path, cls_name)
                if cls_name not in self.file_cache:
                    self.file_cache[cls_name] = [f for f in os.listdir(cls_path) if f.lower().endswith((".jpg", ".jpeg", ".png"))]
                label = self.label_map[cls_name]
                for fname in self.file_cache[cls_name]:
                    self.samples.append((os.path.join(cls_path, fname), label))
            logging.info(f"数据集 {self.split_path} 加载完成，共 {len(self.samples)} 张图片")
        
        img_path, lab = self.samples[idx]
        img = Image.open(img_path).convert("RGB")
        if self.transform is not None:
            img = self.transform(img)
        return img, lab

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data_dir", required=True)
    parser.add_argument("--output_dir", default="../models")
    parser.add_argument("--num_classes", type=int, default=38)
    parser.add_argument("--batch_size", type=int, default=8)
    parser.add_argument("--epochs", type=int, default=30)
    parser.add_argument("--learning_rate", type=float, default=1e-4)
    parser.add_argument("--num_workers", type=int, default=0, help="数据加载的进程数，Windows建议设为0")
    args = parser.parse_args()

    # 固定拼接train/val路径
    train_path = os.path.join(args.data_dir, "train")
    val_path = os.path.join(args.data_dir, "val")

    # 图像预处理
    train_trans = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.RandomHorizontalFlip(p=0.5),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])
    val_trans = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])

    # 加载数据集
    logging.info("开始加载训练集...")
    train_set = CustomImageDataset(train_path, train_trans)
    logging.info("开始加载验证集...")
    val_set = CustomImageDataset(val_path, val_trans)

    # DataLoader：num_workers 在 Windows 下设为 0 避免多进程问题
    train_loader = DataLoader(train_set, batch_size=args.batch_size, shuffle=True, pin_memory=False, num_workers=args.num_workers)
    val_loader = DataLoader(val_set, batch_size=args.batch_size, shuffle=False, pin_memory=False, num_workers=args.num_workers)

    # 模型初始化
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    logging.info(f"使用设备: {device}")
    
    model = mobilenet_v3_small(pretrained=True)
    model.classifier[-1] = nn.Linear(model.classifier[-1].in_features, args.num_classes)
    model = model.to(device)

    # 断点续训加载
    checkpoint_path = "../models/best_weight.pth"
    if os.path.exists(checkpoint_path):
        model.load_state_dict(torch.load(checkpoint_path, map_location=device))
        logging.info("已加载上一轮保存的权重，从第4轮继续训练")

    loss_func = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=args.learning_rate)
    os.makedirs(args.output_dir, exist_ok=True)

    # 训练循环
    for epoch in range(args.epochs):
        model.train()
        train_loss = 0.0
        
        # 添加进度条
        loop = tqdm(train_loader, desc=f"Epoch {epoch+1}/{args.epochs} Training")
        for imgs, labels in loop:
            imgs, labels = imgs.to(device), labels.to(device)
            pred = model(imgs)
            loss = loss_func(pred, labels)
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            train_loss += loss.item()
            loop.set_postfix(loss=loss.item())
        
        avg_loss = train_loss / len(train_loader)

        # 验证
        model.eval()
        total_correct = 0
        loop_val = tqdm(val_loader, desc=f"Epoch {epoch+1}/{args.epochs} Validating")
        with torch.no_grad():
            for imgs, labels in loop_val:
                imgs, labels = imgs.to(device), labels.to(device)
                out = model(imgs)
                total_correct += (torch.argmax(out, dim=1) == labels).sum().item()
        val_acc = total_correct / len(val_set)
        logging.info(f"Epoch {epoch+1}/{args.epochs} | Train Loss: {avg_loss:.4f} | Val Acc: {val_acc:.4f}")

    # 保存权重与onnx模型
    torch.save(model.state_dict(), os.path.join(args.output_dir, "best_weight.pth"))
    dummy_input = torch.randn((1, 3, 224, 224)).to(device)
    #torch.onnx.export(model, dummy_input, os.path.join(args.output_dir, "disease_model.onnx"))
    logging.info("训练全部完成，模型已保存至 {}".format(args.output_dir))

if __name__ == "__main__":
    main()