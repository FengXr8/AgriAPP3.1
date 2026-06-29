import os
import random
from pathlib import Path

def main():
    input_dir = Path(r'D:\病虫害项目\pest-disease-ai\dataset_processing\augmented_data')
    output_dir = Path(r'D:\病虫害项目\pest-disease-ai\dataset_processing\split_data')
    
    train_ratio = 0.8
    val_ratio = 0.1
    
    class_dirs = [d for d in input_dir.iterdir() if d.is_dir()]
    
    ps_script = []
    ps_script.append(f'$outputDir = "{output_dir}"')
    ps_script.append('New-Item -Path "$outputDir/train" -ItemType Directory -Force')
    ps_script.append('New-Item -Path "$outputDir/val" -ItemType Directory -Force')
    ps_script.append('New-Item -Path "$outputDir/test" -ItemType Directory -Force')
    
    for class_dir in class_dirs:
        class_name = class_dir.name
        images = list(class_dir.glob('*.jpg')) + list(class_dir.glob('*.png')) + list(class_dir.glob('*.jpeg'))
        
        if not images:
            continue
            
        random.shuffle(images)
        
        n_total = len(images)
        n_train = int(n_total * train_ratio)
        n_val = int(n_total * val_ratio)
        
        train_images = images[:n_train]
        val_images = images[n_train:n_train + n_val]
        test_images = images[n_train + n_val:]
        
        ps_script.append(f'New-Item -Path "$outputDir/train/{class_name}" -ItemType Directory -Force')
        ps_script.append(f'New-Item -Path "$outputDir/val/{class_name}" -ItemType Directory -Force')
        ps_script.append(f'New-Item -Path "$outputDir/test/{class_name}" -ItemType Directory -Force')
        
        for img in train_images:
            ps_script.append(f'Copy-Item -Path "{img}" -Destination "$outputDir/train/{class_name}"')
        
        for img in val_images:
            ps_script.append(f'Copy-Item -Path "{img}" -Destination "$outputDir/val/{class_name}"')
        
        for img in test_images:
            ps_script.append(f'Copy-Item -Path "{img}" -Destination "$outputDir/test/{class_name}"')
    
    ps_script_path = 'split_script.ps1'
    with open(ps_script_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(ps_script))
    
    print(f"PowerShell脚本已生成: {ps_script_path}")
    print(f"包含 {len(ps_script)} 条命令")

if __name__ == '__main__':
    main()
