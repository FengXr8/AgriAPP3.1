# AgriApp 项目状态报告

**生成日期**: 2026-06-28  
**项目阶段**: MVP 开发中  
**当前分支**: main + 本地未提交改动

---

## 一、项目概览

### 1.1 项目名称
农业智能辅助系统 (AgriApp)

### 1.2 目标
为农户提供智能农业辅助服务，包括作物管理、农事记录、AI 问答、病虫害识别等功能。

### 1.3 技术架构

| 层级 | 技术 | 版本 |
|------|------|------|
| 前端 | React Native (Expo) | 56.0.12 |
| 前端语言 | TypeScript | 6.0.3 |
| 前端导航 | React Navigation | 7.x |
| 后端框架 | Spring Boot | 3.2.x |
| 后端语言 | Java | 21 |
| 数据库 | MySQL | 8.0+ |
| 数据库迁移 | Flyway | - |
| AI 服务 | 火山方舟 (Doubao) | - |
| 天气服务 | 和风天气 API | - |

---

## 二、项目结构

### 2.1 目录结构

```
AgriApp2.1_clean/
├── backend/                              # Spring Boot 后端
│   ├── src/main/java/com/agriapp/
│   │   ├── chat/                         # AI 问答模块
│   │   ├── crop/                         # 作物管理模块
│   │   ├── plantinglog/                  # 农事记录模块
│   │   ├── climate/                      # 气候/天气模块
│   │   ├── recognition/                  # 病虫害识别模块
│   │   ├── user/                         # 用户模块
│   │   ├── farm/                         # 农场模块
│   │   └── common/                       # 公共组件
│   ├── src/main/resources/
│   │   ├── db/migration/                 # Flyway 数据库迁移
│   │   ├── prompts/                      # AI Prompt 模板
│   │   └── application*.yml              # 配置文件
│   └── pom.xml
├── frontend/                             # React Native 前端
│   ├── src/
│   │   ├── domain/services/              # API 服务层
│   │   ├── domain/types/                 # 类型定义
│   │   ├── modules/                      # 业务模块
│   │   │   ├── ai/                       # AI 问答界面
│   │   │   ├── crop/                     # 作物管理界面
│   │   │   ├── planting-log/             # 农事记录界面
│   │   │   ├── home/                     # 首页
│   │   │   ├── disease/                  # 病虫害识别界面
│   │   │   └── profile/                  # 个人中心
│   │   └── navigation/                   # 导航配置
│   └── package.json
└── 文档/                                 # 项目文档
```

### 2.2 数据库迁移文件

| 文件 | 日期 | 内容 |
|------|------|------|
| V20260618_001 | 2026-06-18 | 创建核心公共表 (crop, farm, plot) |
| V20260623_001 | 2026-06-23 | 创建农事记录表 (planting_log) |
| V20260626_001 | 2026-06-26 | 创建 AI 对话表 (dialog, message) |
| V20260627_001 | 2026-06-27 | 创建气候表 (climate_cache, city) |

---

## 三、已完成功能

### 3.1 后端功能

| 模块 | 功能 | 状态 |
|------|------|------|
| Crop | CRUD 操作 | ✅ |
| PlantingLog | 查询/新增/编辑/删除 | ✅ |
| AI Chat | 对话管理、消息发送 | ✅ |
| AI Chat | Mock Provider | ✅ |
| AI Chat | Doubao Provider | ⚠️ |
| Climate | 天气查询、节气信息 | ✅ |
| Recognition | Mock 识别接口 | ✅ |

### 3.2 前端功能

| 模块 | 功能 | 状态 |
|------|------|------|
| 首页 | 农事记录入口、气候信息 | ✅ |
| 作物管理 | 列表、新增、编辑、删除 | ✅ |
| 农事记录 | 列表、新增、编辑、删除 | ✅ |
| AI 问答 | 聊天界面、消息发送 | ✅ |
| 病虫害识别 | 上传图片、显示结果 | ✅ |
| 个人中心 | 用户信息、统计 | ✅ |

### 3.3 底部导航 Tab (5个)

1. 首页
2. AI 问答
3. 病虫害识别
4. 作物管理
5. 个人中心

---

## 四、当前阻塞 (Critical Blockers)

### 4.0 网络连接问题

**问题**: 无法通过 SSH/SCP 连接到云服务器 `139.199.73.178`，连接超时

**影响**:
- ❌ 无法部署带诊断日志的新 JAR
- ❌ 无法查看服务器日志分析 AI_RESPONSE_INVALID 原因
- ❌ 无法进行任何服务器端操作

**替代部署方案**:
1. **用户手动部署**: 用户在本地执行 `scp` 命令上传 JAR
2. **GitHub Actions**: 配置 CI/CD 自动部署
3. **服务器端构建**: 在服务器上拉取代码直接构建

---

## 五、当前问题与风险

### 5.1 AI 问答模块 - 核心问题

**问题描述**: AI 问答接口返回 `AI_RESPONSE_INVALID`，前端显示"AI 问答请求失败，请稍后重试"

**错误链路**:
```
前端发送消息 → ChatController → DiagnosisOrchestrator 
→ DoubaoChatProvider.generate() → 调用火山方舟 API 
→ 异常发生 → ChatException(502, "AI_RESPONSE_INVALID") → 前端显示错误
```

**已添加的诊断日志**:
- `DiagnosisOrchestrator.java`: `AI response parse failed` / `AI response repair failed`
- `DoubaoChatProvider.java`: HTTP 错误 status + body、响应结构异常

**待确认**: 需要部署到云服务器查看诊断日志，确认是：
- 火山方舟 API 拒绝请求 (400)
- 响应结构不符合预期
- JSON 解析失败

### 5.2 前端未提交改动

**警告**: 这些改动包含重要的 PlantingLogScreen Bug 修复，建议尽快提交

当前本地 `main` 分支存在未提交改动：

| 文件 | 改动内容 |
|------|----------|
| `frontend/src/modules/home/screens/HomeScreen.tsx` | 农事记录快捷入口 |
| `frontend/src/navigation/AppNavigator.tsx` | 注册 PlantingLogScreen |
| `frontend/src/modules/planting-log/` | 新增农事记录模块 |

### 5.3 PlantingLogScreen 已修复问题

| 问题 | 修复状态 |
|------|----------|
| 编辑时保留 images | ✅ |
| 删除后刷新列表 | ✅ |
| 删除后不关闭弹窗 | ✅ |
| fetchCrops 重复请求 | ✅ |

---

## 六、配置说明

### 6.1 后端配置文件

| 文件 | 用途 |
|------|------|
| `application.yml` | 默认配置，默认 profile 为 mock |
| `application-local.yml` | 本地 MySQL 配置 |
| `application-mock.yml` | Mock 模式配置 |

### 6.2 AI 服务配置

```yaml
agri:
  ai:
    provider: ${AGRI_AI_PROVIDER:mock}  # mock | doubao
    diagnosis-mode: ${AGRI_AI_DIAGNOSIS_MODE:two-pass}
    doubao:
      api-key: ${ARK_API_KEY:}
      base-url: ${ARK_BASE_URL:https://ark.cn-beijing.volces.com/api/v3}
      text-model: ${ARK_TEXT_MODEL:}
      vision-model: ${ARK_VISION_MODEL:}
```

### 6.3 环境变量

| 变量 | 用途 |
|------|------|
| `AGRI_AI_PROVIDER` | AI 提供商 (mock/doubao) |
| `ARK_API_KEY` | 火山方舟 API Key |
| `ARK_TEXT_MODEL` | 文本模型 ID |
| `ARK_VISION_MODEL` | 视觉模型 ID |

---

## 七、云服务器信息

### 7.1 服务器地址
- IP: `139.199.73.178`
- 用户: `ubuntu`
- SSH 端口: 默认 (22)

### 7.2 部署路径

- JAR: `/home/ubuntu/agriapp-backend.jar`
- Systemd 服务: `agriapp`

### 7.3 服务管理命令

```bash
# 停止服务
sudo systemctl stop agriapp

# 启动服务
sudo systemctl start agriapp

# 重启服务
sudo systemctl restart agriapp

# 查看状态
sudo systemctl status agriapp

# 查看日志
journalctl -u agriapp -n 80 --no-pager
```

### 7.4 数据库
- 类型: MySQL
- 配置在 `application-local.yml` 中

---

## 八、构建与验证

### 8.1 后端构建

```bash
cd backend

# 编译
mvn compile

# 运行测试
mvn test

# 打包 (跳过测试)
mvn -DskipTests package

# 运行 (mock 模式)
mvn spring-boot:run

# 运行 (local MySQL 模式)
mvn spring-boot:run -Dspring-boot.run.profiles=local
```

### 8.2 前端构建

```bash
cd frontend

# 安装依赖
npm install

# TypeScript 检查
npx tsc --noEmit

# Expo Doctor
npx expo-doctor

# 启动开发服务器
npm start

# 构建 Android
npm run android
```

---

## 九、待办事项

### 9.1 紧急任务

| 任务 | 描述 | 优先级 |
|------|------|--------|
| 修复 AI 问答 | 部署带诊断日志的 jar，分析火山方舟返回 | **高** |

### 9.2 后续任务

| 任务 | 描述 | 优先级 |
|------|------|--------|
| 提交 A 改动 | 首页农事记录快捷入口 | 中 |
| PR #1 验收 | AI 问答 PR 合并 | 中 |
| 病虫害识别 | 接入真实识别 API | 低 |
| 气候模块 | 完善天气预报功能 | 低 |

---

## 十、代码质量与安全

### 10.1 安全措施

- API Key 通过环境变量配置，不硬编码
- ResponseGuard 校验 AI 响应的安全规则
- 禁止输出具体农药剂量、浓度等敏感信息
- AI 回答自动追加安全提示

### 10.2 测试覆盖

| 测试文件 | 覆盖内容 |
|----------|----------|
| `ChatControllerTest.java` | 对话控制器测试 |
| `MockChatProviderTest.java` | Mock Provider 测试 |
| `ResponseGuardTest.java` | 响应校验测试 |
| `DoubaoProviderConfigTest.java` | Doubao 配置测试 |
| `LocalMysqlChatPersistenceTest.java` | MySQL 持久化测试 |

---

## 十一、文档清单

| 文档 | 描述 |
|------|------|
| `农业智能辅助系统PRD.md` | 产品需求文档 |
| `农业智能辅助系统领域模型.md` | 领域模型设计 |
| `AgriApp 数据库统一规范 V1.0.md` | 数据库规范 |
| `AI_CHAT_EXECUTION_PLAN.md` | AI 模块执行计划 |
| `FINAL_AI_CHAT_ACCEPTANCE_REPORT.md` | AI 模块验收报告 |
| `FINAL_AI_CHAT_DATABASE_REPORT.md` | AI 数据库报告 |
| `MVP0_MOCK_API_ACCEPTANCE_REPORT.md` | MVP0 验收报告 |
| `农业智能辅助系统风险审计报告.md` | 风险审计报告 |
| `和风天气接口.md` | 天气 API 文档 |

---

## 十二、注意事项

1. **不要直接运行中覆盖 jar**，请先 `systemctl stop`，上传后再 `systemctl start`
2. **AI 问答当前使用 mock 模式**，切换到 doubao 需要配置环境变量
3. **前端 API_BASE_URL** 配置在 `frontend/src/domain/services/config.ts`
4. **数据库使用 Flyway 迁移**，启动时自动执行 `db/migration/` 下的脚本
5. **本地开发使用 mock 模式**，无需配置真实 API Key

---

**报告结束**