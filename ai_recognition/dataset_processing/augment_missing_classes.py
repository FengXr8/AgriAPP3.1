import os
from pathlib import Path
from PIL import Image, ImageEnhance
from tqdm import tqdm

def augment_image(image_path):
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
    input_dir = Path(r'D:\病虫害项目\pest-disease-ai\dataset')
    output_dir = Path(r'D:\病虫害项目\pest-disease-ai\dataset_processing\missing_augmented')
    
    # 需要重新增强的15个类别
    missing_classes = [
        '南瓜白粉病',
        '土豆健康叶片',
        '大豆健康叶片',
        '柑橘黄龙病',
        '树莓健康叶片',
        '桃子健康叶片',
        '桃树细菌性穿孔病',
        '樱桃健康叶片',
        '樱桃白粉病',
        '玉米健康叶片',
        '玉米大斑病',
        '玉米灰斑病',
        '玉米锈病',
        '甜椒健康叶片',
        '甜椒细菌性斑点病'
    ]
    
    # 删除旧的输出目录
    if output_dir.exists():
        import shutil
        shutil.rmtree(output_dir)
    
    output_dir.mkdir(parents=True, exist_ok=True)
    
    total_images = 0
    
    for class_name in missing_classes:
        class_dir = input_dir / class_name
        output_class_dir = output_dir / class_name
        output_class_dir.mkdir(exist_ok=True)
        
        images = list(class_dir.glob('*.jpg')) + list(class_dir.glob('*.jpeg')) + list(class_dir.glob('*.png'))
        print(f"处理 {class_name}: {len(images)} 张原始图像")
        
        for img_path in tqdm(images, desc=f"处理 {class_name}"):
            aug_results = augment_image(str(img_path))
            
            for suffix, aug_img in aug_results:
                new_name = f"{img_path.stem}_{suffix}{img_path.suffix}"
                dest_path = output_class_dir / new_name
                aug_img.save(str(dest_path))
                total_images += 1
    
    print(f"\n数据增强完成，共生成 {total_images} 张图像")
    print(f"输出目录: {output_dir}")

if __name__ == '__main__':
    main()
