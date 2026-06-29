import sys
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

try:
    logger.info("测试脚本开始")
    
    # 先测试路径
    source_path = Path('./augmented_data')
    logger.info(f"source_dir存在: {source_path.exists()}")
    logger.info(f"source_dir是目录: {source_path.is_dir()}")
    
    # 列出目录内容
    logger.info("开始遍历目录...")
    dirs = list(source_path.iterdir())
    logger.info(f"找到 {len(dirs)} 个子目录")
    
    for i, class_dir in enumerate(dirs[:5]):
        if class_dir.is_dir():
            logger.info(f"  目录 {i}: {class_dir.name}")
            images = list(class_dir.glob("*.*"))
            logger.info(f"    包含 {len(images)} 个文件")
    
    logger.info("测试完成")
    
except Exception as e:
    logger.error(f"错误: {e}", exc_info=True)
    sys.exit(1)