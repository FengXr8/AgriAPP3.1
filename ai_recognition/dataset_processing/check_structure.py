from pathlib import Path

source_dir = Path('./augmented_data')

# 列出所有直接子项
items = list(source_dir.iterdir())
print(f"总项目数: {len(items)}")

# 区分目录和文件
dirs = [item for item in items if item.is_dir()]
files = [item for item in items if item.is_file()]

print(f"目录数: {len(dirs)}")
print(f"文件数: {len(files)}")

# 如果有文件，打印前5个
if files:
    print("\n根目录下的文件（不正常！）:")
    for f in files[:5]:
        print(f"  {f.name}")

# 打印目录名
if dirs:
    print(f"\n前5个目录:")
    for d in dirs[:5]:
        print(f"  {d.name}")