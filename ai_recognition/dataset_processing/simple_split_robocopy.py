import os
import random
import subprocess
import argparse
from pathlib import Path
from tqdm import tqdm

def main():
    parser = argparse.ArgumentParser(description='数据集划分（使用robocopy）')
    parser.add_argument('--input_dir', type=str, default='./augmented_data', help='输入目录')
    parser.add_argument('--output_dir', type=str, default='./split_data', help='输出目录')
    args = parser.parse_args()
    
    input_dir = Path(args.input_dir)
    output_dir = Path(args.output_dir)
    
    if not input_dir.exists():
        print(f"错误：输入目录不存在: {input_dir}")
        return
    
    # 删除旧的输出目录
    if output_dir.exists():
        subprocess.run(['rmdir', '/s', '/q', str(output_dir)], shell=True)
    
    output_dir.mkdir(parents=True, exist_ok=True)
    
    train_ratio = 0.8
    val_ratio = 0.1
    test_ratio = 0.1
    
    class_dirs = [d for d in input_dir.iterdir() if d.is_dir()]
    print(f"找到 {len(class_dirs)} 个类别")
    
    total_train = 0
    total_val = 0
    total_test = 0
    
    for class_dir in tqdm(class_dirs, desc="处理类别"):
        class_name = class_dir.name
        
        # 获取该类别的所有图像
        images = list(class_dir.glob('*.jpg')) + list(class_dir.glob('*.png')) + list(class_dir.glob('*.jpeg'))
        if not images:
            print(f"警告：类别 {class_name} 没有图像")
            continue
        
        print(f"\n处理 {class_name}: {len(images)} 张图像")
        
        # 随机打乱
        random.shuffle(images)
        
        # 计算划分数量
        n_total = len(images)
        n_train = int(n_total * train_ratio)
        n_val = int(n_total * val_ratio)
        
        # 创建输出目录
        train_dir = output_dir / 'train' / class_name
        val_dir = output_dir / 'val' / class_name
        test_dir = output_dir / 'test' / class_name
        
        train_dir.mkdir(parents=True, exist_ok=True)
        val_dir.mkdir(parents=True, exist_ok=True)
        test_dir.mkdir(parents=True, exist_ok=True)
        
        # 创建临时目录来存放要复制的文件列表
        train_files = images[:n_train]
        val_files = images[n_train:n_train + n_val]
        test_files = images[n_train + n_val:]
        
        # 使用robocopy复制整个目录，然后删除不需要的文件
        # 先复制整个类别目录到train
        subprocess.run(['robocopy', str(class_dir), str(train_dir), '/E', '/NFL', '/NDL', '/NJH', '/NJS'], 
                      capture_output=True)
        
        # 删除train中不属于train集的文件
        for img in val_files + test_files:
            (train_dir / img.name).unlink(missing_ok=True)
        
        # 复制val文件
        for img in tqdm(val_files, desc=f"{class_name} - val", leave=False):
            (val_dir / img.name).write_bytes(img.read_bytes())
        
        # 复制test文件
        for img in tqdm(test_files, desc=f"{class_name} - test", leave=False):
            (test_dir / img.name).write_bytes(img.read_bytes())
        
        total_train += n_train
        total_val += n_val
        total_test += len(test_files)
    
    total_files = total_train + total_val + total_test
    print(f"\n数据集划分完成！")
    print(f"训练集: {total_train} 张图像 ({total_train/total_files*100:.1f}%)")
    print(f"验证集: {total_val} 张图像 ({total_val/total_files*100:.1f}%)")
    print(f"测试集: {total_test} 张图像 ({total_test/total_files*100:.1f}%)")
    print(f"总计: {total_files} 张图像")

if __name__ == '__main__':
    main()
