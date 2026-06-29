import sys
import logging
from pathlib import Path
from data_processor import ImageAugmenter

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

try:
    # 创建测试目录
    test_input = './cleaned_data/南瓜白粉病'
    test_output = './test_augment'
    
    # 找到一个测试图像
    input_path = Path(test_input)
    images = list(input_path.glob("*.jpg"))[:1]
    
    if not images:
        images = list(input_path.glob("*.png"))[:1]
    
    if not images:
        logger.error("没有找到测试图像")
        sys.exit(1)
    
    test_image = images[0]
    logger.info(f"测试图像: {test_image}")
    
    # 创建增强器并测试
    augmenter = ImageAugmenter(test_output)
    aug_results = augmenter.augment_image(str(test_image), augmentations=['flip_h'])
    
    for suffix, aug_image in aug_results:
        output_path = Path(test_output) / f"test_{suffix}.jpg"
        augmenter._write_image(aug_image, str(output_path))
        logger.info(f"已保存增强图像: {output_path}")
    
    logger.info("测试成功！")
    
except Exception as e:
    logger.error(f"错误: {e}", exc_info=True)
    sys.exit(1)