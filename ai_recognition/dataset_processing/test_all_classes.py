import os
from pathlib import Path

def main():
    input_dir = Path(r'D:\病虫害项目\pest-disease-ai\dataset')
    
    class_dirs = sorted([d for d in input_dir.iterdir() if d.is_dir()], key=lambda x: x.name)
    print(f"找到 {len(class_dirs)} 个类别")
    
    for idx, class_dir in enumerate(class_dirs, 1):
        class_name = class_dir.name
        images = list(class_dir.glob('*.jpg')) + list(class_dir.glob('*.jpeg')) + list(class_dir.glob('*.png'))
        print(f"{idx}: {class_name} - {len(images)} 张图像")

if __name__ == '__main__':
    main()
