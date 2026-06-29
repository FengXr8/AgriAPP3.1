import os
import shutil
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

def process_class(class_name):
    input_dir = Path(r'D:\病虫害项目\pest-disease-ai\dataset')
    output_dir = Path(r'D:\病虫害项目\pest-disease-ai\dataset_processing\augmented_data')
    
    class_dir = input_dir / class_name
    output_class_dir = output_dir / class_name
    output_class_dir.mkdir(exist_ok=True)
    
    images = list(class_dir.glob('*.jpg')) + list(class_dir.glob('*.jpeg')) + list(class_dir.glob('*.png'))
    print(f"处理 {class_name}: {len(images)} 张图像")
    
    success_count = 0
    fail_count = 0
    
    for img_path in tqdm(images[:10], desc=f"测试 {class_name}"):
        try:
            aug_results = augment_image(str(img_path))
            
            for suffix, aug_img in aug_results:
                new_name = f"{img_path.stem}_{suffix}{img_path.suffix}"
                dest_path = output_class_dir / new_name
                aug_img.save(str(dest_path))
                success_count += 1
        except Exception as e:
            fail_count += 1
            print(f"失败 {img_path}: {e}")
    
    print(f"完成: {success_count} 成功, {fail_count} 失败")

if __name__ == '__main__':
    process_class('番茄健康叶片')
