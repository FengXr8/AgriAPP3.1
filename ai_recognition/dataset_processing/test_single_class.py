import os
from pathlib import Path
from PIL import Image, ImageEnhance

def test_single_class(class_name):
    input_dir = Path(r'D:\病虫害项目\pest-disease-ai\dataset')
    class_dir = input_dir / class_name
    
    if not class_dir.exists():
        print(f"类别目录不存在: {class_dir}")
        return
    
    images = list(class_dir.glob('*.jpg')) + list(class_dir.glob('*.jpeg')) + list(class_dir.glob('*.png'))
    print(f"找到 {len(images)} 张图像")
    
    if not images:
        print("没有找到图像")
        return
    
    # 测试第一张图像
    img_path = images[0]
    print(f"测试图像: {img_path}")
    
    try:
        img = Image.open(img_path).convert('RGB')
        print(f"图像尺寸: {img.size}")
        
        # 测试增强
        enhancer = ImageEnhance.Brightness(img)
        bright_img = enhancer.enhance(1.3)
        print("亮度增强成功")
        
        flip_img = img.transpose(Image.FLIP_LEFT_RIGHT)
        print("翻转成功")
        
        print("测试通过！")
    except Exception as e:
        print(f"测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    test_single_class('番茄健康叶片')
