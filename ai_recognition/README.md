# AgriApp 2.1 - 病虫害识别模块

## 概述

本模块是 AgriApp 2.1 农业智能辅助APP 的病虫害图像识别子模块，提供农作物病虫害的图像识别、分类和防治建议功能。

### 主要特性

- 支持 **38种** 农作物病虫害分类识别
- 涵盖 **15种** 作物类型（南瓜、土豆、玉米、番茄、苹果等）
- 对齐总项目字段规范（AgriApp2.1-字段清单.md 第七章）
- 提供 Mock 识别接口，便于前期开发测试

---

## 目录结构

```
ai_recognition/
│
├── api/                          # API 服务层
│   └── main.py                   # FastAPI 主入口
│
├── db/                           # 数据库脚本
│   └── V1__init_recognition_tables.sql   # Flyway 建表脚本
│
├── models/                       # 模型文件（.gitignore屏蔽）
│   └── disease_model.onnx        # ONNX 推理模型
│
├── classifier/                   # 分类器模块
│
├── preprocessor/                 # 图像预处理模块
│
├── config/                       # 配置文件
│
├── docs/                        # 文档
│   ├── 字段差异对照表.md         # 新旧字段映射
│   └── Git操作指南.md            # Git 分支管理
│
├── requirements.txt              # Python 依赖
├── .gitignore                    # Git 忽略规则
└── README.md                     # 本文档
```

---

## 快速开始

### 1. 环境要求

- Python 3.9+（推荐 3.10 ~ 3.12；Python 3.13+ 请参考下方说明）
- pip
- 虚拟环境（推荐 venv）

### 2. 安装依赖（两种方式）

> ⚠️ **Python 3.13+ 用户请注意**：原依赖 `numpy==1.26.x` 不支持 Python 3.13/3.14，项目已将 numpy 升级为 2.3.5。若仍遇到安装问题，请参阅 [docs/部署说明.md](docs/部署说明.md)。

#### 方式 A：完整安装（推荐 Python 3.10 ~ 3.12）

直接安装全部依赖（含 numpy 2.3.5，Python 3.10+ 均可正常使用）：

```bash
cd ai_recognition
pip install -r api/requirements.txt
```

> 若使用根目录 requirements.txt（含训练依赖），请执行 `pip install -r requirements.txt`

#### 方式 B：跳过 NumPy 重装（适用于 Python 3.13+ 或已预装 NumPy 的环境）

若环境中已手动安装兼容版本的 NumPy，可避免重复安装：

```bash
cd ai_recognition

# 第一步：单独安装兼容版本的 NumPy（已预装可跳过）
pip install numpy==2.3.5

# 第二步：安装其余依赖，跳过 NumPy 及其子依赖解析
pip install -r api/requirements.txt --no-deps
```

> 注意：`--no-deps` 会跳过子依赖自动安装，若运行时报缺包错误，请单独 `pip install <包名>` 补装，或改用 **方式 A**。

### 3. 启动服务

```bash
cd api
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 4. 访问 API 文档

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

---

## API 接口

| 接口 | 方法 | 说明 |
|-----|------|------|
| `/` | GET | 服务首页 |
| `/health` | GET | 健康检查 |
| `/recognize` | POST | 图片上传识别 |
| `/recognize/base64` | POST | Base64图片识别 |
| `/classes` | GET | 获取38类病虫害列表 |
| `/prevention/{disease_name}` | GET | 获取防治建议 |

### 识别接口示例

```bash
# 上传图片识别
curl -X POST "http://localhost:8000/recognize" \
     -F "file=@test.jpg"
```

### 响应示例

```json
{
  "id": "rec_a1b2c3d4e5f6",
  "image_url": "/uploads/rec_a1b2c3d4e5f6.jpg",
  "crop_type": "玉米",
  "disease_name": "玉米锈病",
  "confidence": "95.32%",
  "status": "completed",
  "description": "玉米锈病",
  "symptoms": ["叶片出现橙黄色锈斑", "病斑隆起呈疱疹状", "严重时叶片枯死"],
  "detections": [
    {"x1": 23.5, "y1": 45.2, "x2": 156.8, "y2": 189.3, "confidence": 0.92}
  ],
  "suggestion": {
    "suggestion_id": "sug_a1b2c3d4",
    "disease_name": "玉米锈病",
    "prevention_methods": ["轮作换茬", "清除病残体", "通风降湿"],
    "chemical_controls": ["粉锈宁", "丙环唑", "氟硅唑"],
    "biological_controls": [],
    "precautions": "发病初期及时喷药，间隔7-10天连续防治"
  },
  "created_at": "2026-06-27T10:30:00Z"
}
```

---

## 38类病虫害清单

| ID | 病害名称 | 作物 | 危险等级 |
|----|---------|------|---------|
| 0 | 南瓜白粉病 | 南瓜 | 中等 |
| 1 | 土豆健康叶片 | 土豆 | 低 |
| 2 | 大豆健康叶片 | 大豆 | 低 |
| 3 | 柑橘黄龙病 | 柑橘 | 高 |
| 4 | 树莓健康叶片 | 树莓 | 低 |
| 5 | 桃子健康叶片 | 桃子 | 低 |
| 6 | 桃树细菌性穿孔病 | 桃树 | 中等 |
| 7 | 樱桃健康叶片 | 樱桃 | 低 |
| 8 | 樱桃白粉病 | 樱桃 | 中等 |
| 9 | 玉米健康叶片 | 玉米 | 低 |
| 10 | 玉米大斑病 | 玉米 | 中等 |
| 11 | 玉米灰斑病 | 玉米 | 中等 |
| 12 | 玉米锈病 | 玉米 | 高 |
| 13 | 甜椒健康叶片 | 甜椒 | 低 |
| 14 | 甜椒细菌性斑点病 | 甜椒 | 中等 |
| 15 | 番茄健康叶片 | 番茄 | 低 |
| 16 | 番茄叶霉病 | 番茄 | 高 |
| 17 | 番茄斑枯病 | 番茄 | 中等 |
| 18 | 番茄早疫病 | 番茄 | 中等 |
| 19 | 番茄晚疫病 | 番茄 | 高 |
| 20 | 番茄红蜘蛛虫害 | 番茄 | 中等 |
| 21 | 番茄细菌性斑点病 | 番茄 | 中等 |
| 22 | 番茄花叶病毒病 | 番茄 | 高 |
| 23 | 番茄轮纹斑病 | 番茄 | 中等 |
| 24 | 番茄黄化曲叶病毒 | 番茄 | 高 |
| 25 | 苹果健康叶片 | 苹果 | 低 |
| 26 | 苹果斑点落叶病 | 苹果 | 中等 |
| 27 | 苹果锈病 | 苹果 | 中等 |
| 28 | 苹果黑腐病 | 苹果 | 高 |
| 29 | 草莓健康叶片 | 草莓 | 低 |
| 30 | 草莓叶焦病 | 草莓 | 中等 |
| 31 | 葡萄健康叶片 | 葡萄 | 低 |
| 32 | 葡萄霜霉病 | 葡萄 | 高 |
| 33 | 葡萄黑痘病 | 葡萄 | 中等 |
| 34 | 葡萄黑麻疹病 | 葡萄 | 中等 |
| 35 | 蓝莓健康叶片 | 蓝莓 | 低 |
| 36 | 马铃薯早疫病 | 马铃薯 | 中等 |
| 37 | 马铃薯晚疫病 | 马铃薯 | 高 |

---

## 数据库

### 建表脚本

使用 Flyway 管理数据库迁移，脚本位于 `db/V1__init_recognition_tables.sql`

### 表结构

| 表名 | 说明 |
|-----|------|
| `agri_recognition_result` | 识别结果表 |
| `agri_recognition_detection` | 检测框表 |
| `agri_disease_info` | 病虫害信息表 |
| `agri_control_suggestion` | 防治建议表 |
| `agri_recognition_feedback` | 识别反馈表 |

### Flyway 迁移

```bash
# 执行迁移
flyway migrate

# 查看状态
flyway info
```

---

## 字段规范

本模块对齐 **AgriApp2.1-字段清单.md** 第七章病虫害识别模块规范。

详细变更对照请参考：[docs/字段差异对照表.md](docs/字段差异对照表.md)

---

## Git 分支管理

详见：[docs/Git操作指南.md](docs/Git操作指南.md)

```bash
# 创建功能分支
git checkout -b feature/image-recognition

# 提交代码
git add .
git commit -m "feat: 添加病虫害识别模块"

# 推送到远程
git push -u origin feature/image-recognition
```

---

## 开发阶段

| 阶段 | 状态 | 说明 |
|-----|------|------|
| Mock 接口 | ✅ 已完成 | 当前阶段 |
| 数据库集成 | ⏳ 待开发 | 接入 MySQL |
| 模型推理 | ⏳ 待开发 | 替换 Mock 为实际模型 |
| 集成测试 | ⏳ 待开发 | 与总项目联调 |

---

## 注意事项

1. **当前阶段**：仅提供 Mock 识别接口，不连接 MySQL
2. **图片资源**：不纳入 Git 版本控制（.gitignore）
3. **数据集**：不纳入代码交付包
4. **字段对齐**：严格遵循总项目第七章字段规范

---

## 联系方式

- 模块负责人：病虫害识别组
- 合并负责人：AgriApp 2.1 组长

---

**版本**：1.0.0  
**更新日期**：2026-06-27  
**适用项目**：AgriApp 2.1
