import os
from pathlib import Path

# 获取绝对路径
source_dir = Path('./augmented_data').resolve()
print(f"绝对路径: {source_dir}")
print(f"目录存在: {source_dir.exists()}")
print(f"是否是目录: {source_dir.is_dir()}")

# 尝试列出目录内容
try:
    items = list(source_dir.iterdir())
    print(f"\n成功获取目录内容")
    print(f"总项目数: {len(items)}")
    
    # 区分目录和文件
    dirs = [item for item in items if item.is_dir()]
    files = [item for item in items if item.is_file()]
    
    print(f"目录数: {len(dirs)}")
    print(f"文件数: {len(files)}")
    
    # 打印目录名
    if dirs:
        print("\n前5个目录:")
        for d in dirs[:5]:
            print(f"  {d.name}")
    
except Exception as e:
    print(f"\n获取目录内容失败: {e}")

# 检查当前工作目录
print(f"\n当前工作目录: {os.getcwd()}")