# 农业病虫害图像数据集处理工具
# 支持图像清洗、数据增强、训练验证集划分U
import os
import shutil
import random
import hashlib
import json
from pathlib import Path
from typing import List, Tuple, Dict, Optional
from concurrent.futures import ProcessPoolExecutor, as_completed
import logging

import cv2
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
from tqdm import tqdm

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ImageCleaner:
    """图像清洗工具：检测损坏图像、过滤非图像文件"""

    def __init__(self, valid_extensions: List[str] = None):
        self.valid_extensions = valid_extensions or ['.jpg', '.jpeg', '.png', '.bmp', '.webp']

    def is_valid_image(self, file_path: str) -> Tuple[bool, str]:
        """检查图像是否有效"""
        ext = Path(file_path).suffix.lower()
        if ext not in self.valid_extensions:
            return False, f"无效的扩展名: {ext}"

        try:
            img = Image.open(file_path)
            img.verify()  # 验证图像完整性
            img = Image.open(file_path)
            img.load()  # 确保可以加载
            return True, "OK"
        except Exception as e:
            return False, str(e)

    def clean_dataset(self, source_dir: str, output_dir: str, move_invalid: bool = False) -> Dict:
        """清洗数据集，返回统计信息"""
        source_path = Path(source_dir)
        output_path = Path(output_dir)
        invalid_path = output_path / "invalid_images"
        
        stats = {
            "total": 0,
            "valid": 0,
            "invalid": 0,
            "invalid_files": []
        }

        image_files = list(source_path.rglob("*.*"))
        stats["total"] = len(image_files)

        for img_file in tqdm(image_files, desc="清洗图像"):
            is_valid, msg = self.is_valid_image(str(img_file))
            
            if is_valid:
                rel_path = img_file.relative_to(source_path)
                dest_path = output_path / rel_path
                dest_path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(img_file, dest_path)
                stats["valid"] += 1
            else:
                if move_invalid:
                    invalid_path.mkdir(parents=True, exist_ok=True)
                    shutil.move(str(img_file), invalid_path / img_file.name)
                stats["invalid"] += 1
                stats["invalid_files"].append({"file": str(img_file), "reason": msg})

        return stats


class ImageAugmenter:
    """图像数据增强工具"""

    def __init__(self, output_dir: str):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def horizontal_flip(self, image: np.ndarray) -> np.ndarray:
        """水平翻转"""
        return cv2.flip(image, 1)

    def vertical_flip(self, image: np.ndarray) -> np.ndarray:
        """垂直翻转"""
        return cv2.flip(image, 0)

    def rotate(self, image: np.ndarray, angle: int) -> np.ndarray:
        """旋转图像"""
        h, w = image.shape[:2]
        center = (w // 2, h // 2)
        matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
        return cv2.warpAffine(image, matrix, (w, h), borderMode=cv2.BORDER_REFLECT)

    def adjust_brightness(self, image: np.ndarray, factor: float) -> np.ndarray:
        """调整亮度"""
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV).astype(np.float32)
        hsv[:, :, 2] = hsv[:, :, 2] * factor
        hsv[:, :, 2] = np.clip(hsv[:, :, 2], 0, 255)
        return cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)

    def add_gaussian_noise(self, image: np.ndarray, mean: float = 0, std: float = 10) -> np.ndarray:
        """添加高斯噪声"""
        noise = np.random.normal(mean, std, image.shape).astype(np.float32)
        noisy_image = image.astype(np.float32) + noise
        return np.clip(noisy_image, 0, 255).astype(np.uint8)

    def adjust_contrast(self, image: np.ndarray, factor: float) -> np.ndarray:
        """调整对比度"""
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        l = np.clip(l.astype(np.float32) * factor, 0, 255).astype(np.uint8)
        return cv2.cvtColor(cv2.merge([l, a, b]), cv2.COLOR_LAB2BGR)

    def random_crop(self, image: np.ndarray, crop_ratio: float = 0.8) -> np.ndarray:
        """随机裁剪"""
        h, w = image.shape[:2]
        new_h, new_w = int(h * crop_ratio), int(w * crop_ratio)
        
        top = random.randint(0, h - new_h)
        left = random.randint(0, w - new_w)
        
        cropped = image[top:top + new_h, left:left + new_w]
        return cv2.resize(cropped, (w, h))

    def blur(self, image: np.ndarray, kernel_size: int = 5) -> np.ndarray:
        """高斯模糊"""
        return cv2.GaussianBlur(image, (kernel_size, kernel_size), 0)

    def _read_image(self, image_path: str) -> np.ndarray:
        """读取图像，支持中文路径"""
        try:
            # 使用PIL读取图像（支持中文路径），然后转换为OpenCV格式（BGR）
            img = Image.open(image_path).convert('RGB')
            image = np.array(img)
            # PIL读取的是RGB，需要转换为OpenCV的BGR格式
            image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
            return image
        except Exception as e:
            raise ValueError(f"无法读取图像: {image_path}, 错误: {str(e)}")

    def augment_image(self, image_path: str, augmentations: List[str] = None) -> List[Tuple[str, np.ndarray]]:
        """
        对单张图像应用增强
        
        Args:
            image_path: 图像路径
            augmentations: 增强方法列表，可选值：
                'flip_h', 'flip_v', 'rotate_90', 'rotate_180', 'rotate_270',
                'brightness_up', 'brightness_down', 'noise', 'contrast', 'blur'
        
        Returns:
            List of (augmentation_name, augmented_image)
        """
        image = self._read_image(image_path)

        if augmentations is None:
            augmentations = ['flip_h', 'flip_v', 'rotate_90', 'brightness_up', 'brightness_down', 'noise']

        results = []
        aug_funcs = {
            'flip_h': (self.horizontal_flip, 'flipped_h'),
            'flip_v': (self.vertical_flip, 'flipped_v'),
            'rotate_90': (lambda img: self.rotate(img, 90), 'rotated_90'),
            'rotate_180': (lambda img: self.rotate(img, 180), 'rotated_180'),
            'rotate_270': (lambda img: self.rotate(img, 270), 'rotated_270'),
            'brightness_up': (lambda img: self.adjust_brightness(img, 1.3), 'brightness_up'),
            'brightness_down': (lambda img: self.adjust_brightness(img, 0.7), 'brightness_down'),
            'noise': (self.add_gaussian_noise, 'noisy'),
            'contrast': (lambda img: self.adjust_contrast(img, 1.2), 'contrast_up'),
            'blur': (self.blur, 'blurred'),
        }

        for aug_name in augmentations:
            if aug_name in aug_funcs:
                func, suffix = aug_funcs[aug_name]
                aug_image = func(image)
                results.append((suffix, aug_image))

        return results

    def batch_augment(
        self,
        input_dir: str,
        extensions: List[str] = None,
        augmentations: List[str] = None,
        copies_per_image: int = 1,
        workers: int = 4
    ):
        """批量增强图像"""
        extensions = extensions or ['.jpg', '.jpeg', '.png']
        input_path = Path(input_dir)
        
        image_files = []
        for ext in extensions:
            image_files.extend(input_path.rglob(f"*{ext}"))

        logger.info(f"找到 {len(image_files)} 张图像待增强")

        for img_file in tqdm(image_files, desc="增强图像"):
            for i in range(copies_per_image):
                aug_name_suffix = f"_aug_{i}"
                try:
                    aug_results = self.augment_image(str(img_file), augmentations)
                    for suffix, aug_image in aug_results:
                        rel_path = img_file.relative_to(input_path)
                        new_name = f"{rel_path.stem}_{suffix}{aug_name_suffix}{rel_path.suffix}"
                        output_path = self.output_dir / rel_path.parent / new_name
                        output_path.parent.mkdir(parents=True, exist_ok=True)
                        self._write_image(aug_image, str(output_path))
                except Exception as e:
                    logger.error(f"增强失败 {img_file}: {e}")

    def _write_image(self, image: np.ndarray, output_path: str):
        """保存图像，支持中文路径"""
        try:
            # 使用PIL保存图像（支持中文路径）
            # OpenCV图像是BGR格式，需要转换为RGB
            img = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            pil_img = Image.fromarray(img)
            pil_img.save(output_path)
        except Exception as e:
            raise ValueError(f"无法保存图像: {output_path}, 错误: {str(e)}")


class DatasetSplitter:
    """数据集划分工具"""

    def __init__(
        self,
        source_dir: str,
        output_dir: str,
        train_ratio: float = 0.8,
        val_ratio: float = 0.1,
        test_ratio: float = 0.1,
        seed: int = 42
    ):
        self.source_dir = Path(source_dir)
        self.output_dir = Path(output_dir)
        self.train_ratio = train_ratio
        self.val_ratio = val_ratio
        self.test_ratio = test_ratio
        self.seed = seed
        
        random.seed(seed)
        np.random.seed(seed)

        assert abs(train_ratio + val_ratio + test_ratio - 1.0) < 1e-6, "比例之和必须为1"

    def create_splits(self, copy_files: bool = False) -> Dict:
        """执行数据集划分（流式处理，使用符号链接避免内存问题）"""
        # 确保输出目录存在
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        stats = {'train': 0, 'val': 0, 'test': 0}
        
        # 遍历每个类别目录
        for class_dir in tqdm(list(self.source_dir.iterdir()), desc="处理类别"):
            if not class_dir.is_dir():
                continue
            
            class_name = class_dir.name
            
            # 获取该类别的所有图像
            images = list(class_dir.glob("*.*"))
            images = [str(img) for img in images if img.suffix.lower() in ['.jpg', '.jpeg', '.png', '.bmp']]
            
            if not images:
                continue
            
            # 随机打乱
            random.shuffle(images)
            
            # 计算划分数量
            n_total = len(images)
            n_train = int(n_total * self.train_ratio)
            n_val = int(n_total * self.val_ratio)
            
            # 划分并创建符号链接（或复制）
            # Train
            for img_path in images[:n_train]:
                dest_path = self.output_dir / 'train' / class_name / Path(img_path).name
                dest_path.parent.mkdir(parents=True, exist_ok=True)
                if copy_files:
                    shutil.copy2(img_path, dest_path)
                else:
                    if dest_path.exists():
                        dest_path.unlink()
                    os.symlink(os.path.abspath(img_path), str(dest_path))
                stats['train'] += 1
            
            # Val
            for img_path in images[n_train:n_train + n_val]:
                dest_path = self.output_dir / 'val' / class_name / Path(img_path).name
                dest_path.parent.mkdir(parents=True, exist_ok=True)
                if copy_files:
                    shutil.copy2(img_path, dest_path)
                else:
                    if dest_path.exists():
                        dest_path.unlink()
                    os.symlink(os.path.abspath(img_path), str(dest_path))
                stats['val'] += 1
            
            # Test
            for img_path in images[n_train + n_val:]:
                dest_path = self.output_dir / 'test' / class_name / Path(img_path).name
                dest_path.parent.mkdir(parents=True, exist_ok=True)
                if copy_files:
                    shutil.copy2(img_path, dest_path)
                else:
                    if dest_path.exists():
                        dest_path.unlink()
                    os.symlink(os.path.abspath(img_path), str(dest_path))
                stats['test'] += 1

        # 保存划分信息
        split_info = {
            'source_dir': str(self.source_dir),
            'output_dir': str(self.output_dir),
            'ratios': {
                'train': self.train_ratio,
                'val': self.val_ratio,
                'test': self.test_ratio
            },
            'stats': stats,
            'seed': self.seed
        }
        
        with open(self.output_dir / 'split_info.json', 'w', encoding='utf-8') as f:
            json.dump(split_info, f, ensure_ascii=False, indent=2)

        logger.info(f"划分完成: {stats}")
        return split_info


def main():
    """主函数示例"""
    import argparse
    
    parser = argparse.ArgumentParser(description='农业病虫害数据集处理工具')
    parser.add_argument('--mode', choices=['clean', 'augment', 'split'], required=True,
                        help='处理模式')
    parser.add_argument('--input', required=True, help='输入目录')
    parser.add_argument('--output', required=True, help='输出目录')
    parser.add_argument('--augmentations', nargs='+', 
                        default=['flip_h', 'flip_v', 'rotate_90', 'brightness_up', 'brightness_down', 'noise'],
                        help='增强方法')
    parser.add_argument('--train_ratio', type=float, default=0.8)
    parser.add_argument('--val_ratio', type=float, default=0.1)
    parser.add_argument('--test_ratio', type=float, default=0.1)
    
    args = parser.parse_args()
    
    if args.mode == 'clean':
        cleaner = ImageCleaner()
        stats = cleaner.clean_dataset(args.input, args.output)
        logger.info(f"清洗完成: {stats}")
        
    elif args.mode == 'augment':
        augmenter = ImageAugmenter(args.output)
        augmenter.batch_augment(args.input, augmentations=args.augmentations)
        
    elif args.mode == 'split':
        splitter = DatasetSplitter(
            args.input, args.output,
            train_ratio=args.train_ratio,
            val_ratio=args.val_ratio,
            test_ratio=args.test_ratio
        )
        splitter.create_splits()


if __name__ == '__main__':
    main()
