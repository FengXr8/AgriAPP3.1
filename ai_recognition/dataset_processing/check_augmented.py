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

# 打印前5个目录名
if dirs:
    print("\n前5个目录:")
    for d in dirs[:5]:
        print(f"  {d.name}")

# 检查是否有异常文件
if files:
    print(f"\n根目录下有 {len(files)} 个文件，这是不正常的！")
    print("前5个文件:")
    for f in files[:5]:
        print(f"  {f.name}")