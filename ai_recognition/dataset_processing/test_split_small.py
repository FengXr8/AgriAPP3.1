import shutil
from pathlib import Path
import random
import shutil

# 创建测试目录
test_input = Path('./test_aug')
test_output = Path('./test_split')

# 复制几个类别的数据作为测试
augmented_data = Path('./augmented_data')
class_dirs = list(augmented_data.glob('*'))[:3]  # 只取前3个类别

# 创建测试输入目录
if test_input.exists():
    shutil.rmtree(test_input)

for class_dir in class_dirs:
    dest = test_input / class_dir.name
    dest.mkdir(parents=True)
    # 只复制前3个文件
    files = list(class_dir.glob('*.jpg'))[:3] + list(class_dir.glob('*.png'))[:3]
    for f in files[:3]:
        shutil.copy(f, dest / f.name)
    print(f"复制 {len(list(dest.glob('*')))} 个文件到 {dest}")

# 手动执行划分
print("\n开始划分...")
train_ratio = 0.8
val_ratio = 0.1
test_ratio = 0.1

stats = {'train': 0, 'val': 0, 'test': 0}

for class_dir in test_input.iterdir():
    if not class_dir.is_dir():
        continue
    
    class_name = class_dir.name
    images = list(class_dir.glob("*.*"))
    
    if not images:
        continue
    
    random.shuffle(images)
    
    n_total = len(images)
    n_train = int(n_total * train_ratio)
    n_val = int(n_total * val_ratio)
    
    # Train
    for img_path in images[:n_train]:
        dest_path = test_output / 'train' / class_name / img_path.name
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(img_path, dest_path)
        stats['train'] += 1
    
    # Val
    for img_path in images[n_train:n_train + n_val]:
        dest_path = test_output / 'val' / class_name / img_path.name
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(img_path, dest_path)
        stats['val'] += 1
    
    # Test
    for img_path in images[n_train + n_val:]:
        dest_path = test_output / 'test' / class_name / img_path.name
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(img_path, dest_path)
        stats['test'] += 1

print(f"划分完成: {stats}")

# 验证结果
for split in ['train', 'val', 'test']:
    split_dir = test_output / split
    if split_dir.exists():
        classes = list(split_dir.iterdir())
        print(f"{split}: {len(classes)} 个类别")

# 清理测试目录
shutil.rmtree(test_input)
shutil.rmtree(test_output)