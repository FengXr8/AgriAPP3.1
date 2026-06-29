# Git 操作指南

## 分支规范

- **分支名称**：`feature/image-recognition`
- **禁止操作**：`main` 主线分支
- **提交类型**：feature 分支开发

---

## 一、初始化 Git 仓库（首次）

```bash
# 进入 ai_recognition 模块目录
cd D:\病虫害项目\pest-disease-ai\ai_recognition

# 初始化 Git 仓库
git init

# 添加远程仓库（替换为实际仓库地址）
git remote add origin https://your-repo-url/AgriApp2.1.git
```

---

## 二、创建功能分支

```bash
# 创建并切换到功能分支
git checkout -b feature/image-recognition
```

---

## 三、添加文件到暂存区

```bash
# 添加所有文件（会自动使用 .gitignore 规则过滤）
git add .

# 或仅添加指定文件/目录
git add ai_recognition/api/
git add ai_recognition/db/
git add ai_recognition/models/
git add ai_recognition/config/
git add ai_recognition/.gitignore
git add ai_recognition/requirements.txt
git add ai_recognition/README.md
```

---

## 四、提交到本地仓库

```bash
# 提交所有暂存的文件
git commit -m "$(cat <<'EOF'
feat: 添加病虫害识别模块

- 实现FastAPI识别服务，支持图片上传和Base64识别
- 对齐AgriApp2.1总项目字段规范（第七章）
- 生成Flyway建表脚本（5张表，agri_前缀）
- 添加38类病虫害数据，支持15种作物
- 生成字段差异对照表
- 添加Mock识别接口（当前阶段）

模块目录结构：
ai_recognition/
├── api/              # API服务
├── db/               # 数据库脚本
├── models/           # 模型文件
├── classifier/       # 分类器
├── preprocessor/     # 图像预处理
└── config/           # 配置文件
EOF
)"
```

---

## 五、推送到远程仓库

```bash
# 首次推送（设置上游分支）
git push -u origin feature/image-recognition

# 后续推送
git push origin feature/image-recognition
```

---

## 六、日常开发流程

```bash
# 1. 确保在功能分支上
git checkout feature/image-recognition

# 2. 查看当前状态
git status

# 3. 查看修改内容
git diff

# 4. 添加修改的文件
git add <修改的文件路径>

# 5. 提交（按提交规范写明本次修改）
git commit -m "fix: 修复xxx问题"

# 6. 推送到远程
git push origin feature/image-recognition
```

---

## 七、分支管理命令

```bash
# 查看所有分支
git branch -a

# 查看当前分支
git branch

# 切换分支
git checkout feature/image-recognition

# 删除本地分支（谨慎操作）
git branch -d feature/image-recognition

# 查看提交历史
git log --oneline -10

# 查看远程仓库地址
git remote -v
```

---

## 八、常见问题处理

### 8.1 撤销修改

```bash
# 撤销工作区的修改（未add）
git checkout -- <文件名>

# 撤销暂存区的修改（已add但未commit）
git reset HEAD <文件名>

# 撤销提交（未push）
git reset --soft HEAD~1    # 保留修改
git reset --hard HEAD~1    # 丢弃修改
```

### 8.2 拉取最新代码

```bash
# 拉取远程更新（不合并）
git fetch origin

# 拉取并合并
git pull origin feature/image-recognition
```

### 8.3 合并分支

```bash
# 切换到目标分支（如main）
git checkout main

# 合并功能分支
git merge feature/image-recognition

# 解决冲突后提交
git add .
git commit -m "merge: 合并image-recognition功能"
```

---

## 九、提交信息规范

### 格式

```
<type>: <subject>

<body>

<footer>
```

### Type 类型

| Type | 说明 |
|------|------|
| feat | 新功能 |
| fix | Bug修复 |
| docs | 文档更新 |
| style | 代码格式（不影响功能） |
| refactor | 重构（不是新功能或修复） |
| test | 测试相关 |
| chore | 构建/工具相关 |

### 示例

```bash
# 功能提交
git commit -m "feat: 添加病虫害识别API接口"

# 修复提交
git commit -m "fix: 修复Base64识别时图片解码失败问题"

# 文档提交
git commit -m "docs: 更新字段规范对照表"
```

---

## 十、完整示例

```bash
# ========== 完整开发流程示例 ==========

# 1. 初始化（仅首次）
cd D:\病虫害项目\pest-disease-ai\ai_recognition
git init
git remote add origin https://your-gitlab.agriapp.com/AgriApp2.1.git

# 2. 创建分支
git checkout -b feature/image-recognition

# 3. 开发完成后，添加文件
git add .

# 4. 提交
git commit -m "feat: 完成病虫害识别模块初版开发"

# 5. 推送（首次）
git push -u origin feature/image-recognition

# 6. 后续更新
# ... 修改代码 ...
git add .
git commit -m "fix: 修正字段映射错误"
git push origin feature/image-recognition
```

---

## 注意事项

1. **禁止直接操作 main 分支**
2. **每次提交前先拉取最新代码**
3. **提交信息要清晰描述本次修改**
4. **推送前检查 .gitignore 是否正确**
5. **大文件（如模型、图片）不纳入版本控制**
