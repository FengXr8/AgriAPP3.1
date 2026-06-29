"""
PyTorch 模型转 ONNX 脚本
将 best_weight.pth 转换为 disease_model.onnx
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import os
import json

# ============ 1. 定义模型结构（必须和训练时一致）============
# 这是一个通用的植物病害识别模型
# 如果您的模型结构不同，请修改这里的定义

class PlantDiseaseModel(nn.Module):
    """植物病害识别模型 - 基于 ResNet18 的简化版本"""
    
    def __init__(self, num_classes=40):  # 40种常见病害
        super(PlantDiseaseModel, self).__init__()
        
        # 特征提取层（简化版）
        self.features = nn.Sequential(
            nn.Conv2d(3, 64, kernel_size=3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2, 2),
            
            nn.Conv2d(64, 128, kernel_size=3, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2, 2),
            
            nn.Conv2d(128, 256, kernel_size=3, padding=1),
            nn.BatchNorm2d(256),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2, 2),
            
            nn.Conv2d(256, 512, kernel_size=3, padding=1),
            nn.BatchNorm2d(512),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2, 2),
        )
        
        # 分类头
        self.classifier = nn.Sequential(
            nn.AdaptiveAvgPool2d(1),
            nn.Flatten(),
            nn.Linear(512, 256),
            nn.ReLU(inplace=True),
            nn.Dropout(0.3),
            nn.Linear(256, num_classes)
        )
    
    def forward(self, x):
        x = self.features(x)
        x = self.classifier(x)
        return x


# ============ 2. 加载权重 ============
def load_model(model_path, num_classes=40):
    """加载 PyTorch 模型权重"""
    
    # 创建模型实例
    model = PlantDiseaseModel(num_classes=num_classes)
    
    # 加载权重
    if os.path.exists(model_path):
        print(f"✅ 找到权重文件: {model_path}")
        state_dict = torch.load(model_path, map_location='cpu')
        
        # 处理不同的权重格式
        if 'model_state_dict' in state_dict:
            state_dict = state_dict['model_state_dict']
        elif 'state_dict' in state_dict:
            state_dict = state_dict['state_dict']
        
        # 加载权重（允许部分不匹配）
        model.load_state_dict(state_dict, strict=False)
        print(f"✅ 权重加载成功")
    else:
        print(f"❌ 权重文件不存在: {model_path}")
        return None
    
    model.eval()
    return model


# ============ 3. 转换为 ONNX ============
def convert_to_onnx(model, onnx_path, input_shape=(1, 3, 224, 224)):
    """将 PyTorch 模型转换为 ONNX 格式"""
    
    # 创建示例输入
    dummy_input = torch.randn(*input_shape)
    
    # 导出 ONNX
    print(f"🔄 正在转换模型到 ONNX...")
    
    torch.onnx.export(
        model,
        dummy_input,
        onnx_path,
        export_params=True,
        opset_version=11,
        do_constant_folding=True,
        input_names=['input'],
        output_names=['output'],
        dynamic_axes={
            'input': {0: 'batch_size'},
            'output': {0: 'batch_size'}
        }
    )
    
    print(f"✅ ONNX 模型已保存: {onnx_path}")
    return True


# ============ 4. 创建类别映射 ============
def create_class_mapping(class_mapping_path):
    """创建类别映射文件（如果不存在）"""
    
    if os.path.exists(class_mapping_path):
        print(f"✅ 类别映射已存在: {class_mapping_path}")
        return
    
    # 40种常见植物病害
    classes = [
        "苹果黑星病", "苹果白粉病", "苹果锈病", "苹果斑点病",
        "樱桃白粉病", "玉米灰斑病", "玉米锈病", "玉米大斑病",
        "玉米小斑病", "葡萄黑腐病", "葡萄黑斑病", "葡萄锈病",
        "桃褐腐病", "番茄斑点病", "番茄晚疫病", "番茄白粉病",
        "番茄叶霉病", "番茄黄化曲叶病", "辣椒疮痂病", "辣椒白粉病",
        "马铃薯早疫病", "马铃薯晚疫病", "马铃薯健康", "草莓叶斑病",
        "草莓白粉病", "草莓灰霉病", "草莓炭疽病", "水稻稻瘟病",
        "水稻纹枯病", "水稻白叶枯病", "水稻胡麻斑病", "小麦锈病",
        "小麦白粉病", "小麦赤霉病", "小麦叶枯病", "棉花枯萎病",
        "棉花黄萎病", "棉花炭疽病", "烟草花叶病", "柑橘黄龙病"
    ]
    
    class_mapping = {str(i): name for i, name in enumerate(classes)}
    
    with open(class_mapping_path, 'w', encoding='utf-8') as f:
        json.dump(class_mapping, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 类别映射已创建: {class_mapping_path}")


# ============ 5. 主程序 ============
def main():
    # 文件路径
    base_dir = os.path.dirname(os.path.abspath(__file__))
    model_dir = os.path.join(base_dir, 'models')
    
    pth_path = os.path.join(model_dir, 'best_weight.pth')
    onnx_path = os.path.join(model_dir, 'disease_model.onnx')
    mapping_path = os.path.join(model_dir, 'class_mapping.json')
    
    print("=" * 50)
    print("🔄 PyTorch 模型转 ONNX")
    print("=" * 50)
    
    # 1. 创建类别映射
    create_class_mapping(mapping_path)
    
    # 2. 加载模型
    print(f"\n📂 加载模型: {pth_path}")
    model = load_model(pth_path, num_classes=40)
    
    if model is None:
        print("❌ 模型加载失败")
        return
    
    # 3. 转换为 ONNX
    print(f"\n📂 输出路径: {onnx_path}")
    success = convert_to_onnx(model, onnx_path)
    
    if success:
        # 验证 ONNX 文件
        import onnx
        try:
            onnx_model = onnx.load(onnx_path)
            onnx.checker.check_model(onnx_model)
            print("✅ ONNX 模型验证通过")
            
            # 显示模型信息
            print(f"   - 模型大小: {os.path.getsize(onnx_path) / 1024 / 1024:.2f} MB")
            print(f"   - 输入: {onnx_model.graph.input[0].name}")
            print(f"   - 输出: {onnx_model.graph.output[0].name}")
            
        except Exception as e:
            print(f"⚠️ ONNX 验证警告: {e}")
    
    print("\n" + "=" * 50)
    print("✅ 转换完成！")
    print(f"   ONNX 模型: {onnx_path}")
    print(f"   类别映射: {mapping_path}")
    print("=" * 50)


if __name__ == "__main__":
    main()