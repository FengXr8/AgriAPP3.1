import os
import shutil
import sys
import argparse
from pathlib import Path
from PIL import Image, ImageEnhance
from tqdm import tqdm

def augment_image(image_path):
    """对单张图像进行多种增强"""
    img = Image.open(image_path).convert('RGB')
    aug_images = []
    
    aug_images.append(('original', img.copy()))
    aug_images.append(('flip_h', img.transpose(Image.FLIP_LEFT_RIGHT)))
    aug_images.append(('flip_v', img.transpose(Image.FLIP_TOP_BOTTOM)))
    
    enhancer = ImageEnhance.Brightness(img)
    aug_images.append(('bright', enhancer.enhance(1.3)))
    
    enhancer = ImageEnhance.Contrast(img)
    aug_images.append(('contrast', enhancer.enhance(1.2)))
    
    return aug_images

def main():
    parser = argparse.ArgumentParser(description='数据增强')
    parser.add_argument('--input_dir', type=str, required=True, help='输入目录')
    parser.add_argument('--output_dir', type=str, required=True, help='输出目录')
    args = parser.parse_args()
    
    input_dir = Path(args.input_dir)
    output_dir = Path(args.output_dir)
    
    if not input_dir.exists():
        print(f"错误：输入目录不存在: {input_dir}", file=sys.stderr)
        return
    
    if output_dir.exists():
        print(f"删除旧的输出目录: {output_dir}")
        shutil.rmtree(output_dir)
    
    output_dir.mkdir(parents=True, exist_ok=True)
    
    class_dirs = sorted([d for d in input_dir.iterdir() if d.is_dir()], key=lambda x: x.name)
    print(f"找到 {len(class_dirs)} 个类别")
    print("类别列表:", [d.name for d in class_dirs])
    
    total_images = 0
    completed_classes = 0
    
    for idx, class_dir in enumerate(class_dirs, 1):
        class_name = class_dir.name
        print(f"\n===== [{idx}/{len(class_dirs)}] 开始处理 {class_name} =====")
        
        output_class_dir = output_dir / class_name
        output_class_dir.mkdir(exist_ok=True)
        
        images = list(class_dir.glob('*.jpg')) + list(class_dir.glob('*.jpeg')) + list(class_dir.glob('*.png'))
        print(f"找到 {len(images)} 张原始图像")
        
        if not images:
            print(f"警告：类别 {class_name} 没有图像文件")
            continue
        
        success_count = 0
        fail_count = 0
        
        for img_path in tqdm(images, desc=f"处理 {class_name}"):
            try:
                aug_results = augment_image(str(img_path))
                
                for suffix, aug_img in aug_results:
                    new_name = f"{img_path.stem}_{suffix}{img_path.suffix}"
                    dest_path = output_class_dir / new_name
                    aug_img.save(str(dest_path))
                    total_images += 1
                    success_count += 1
            except Exception as e:
                fail_count += 1
                print(f"警告：增强失败 {img_path}: {e}", file=sys.stderr)
        
        completed_classes += 1
        print(f"[{idx}/{len(class_dirs)}] {class_name}: {success_count} 成功, {fail_count} 失败")
    
    print(f"\n===== 数据增强完成 =====")
    print(f"处理了 {completed_classes}/{len(class_dirs)} 个类别")
    print(f"共生成 {total_images} 张图像")

if __name__ == '__main__':
    main()
