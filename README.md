# 每日论文搜索与总结系统

一个自动化的论文研究助手系统，每天早上自动搜索arXiv最新论文，并提供AI总结、中文翻译和个人管理功能。

## 功能特点

- 🤖 **智能搜索**: 基于研究主题自动生成关键词搜索最新论文
- 📊 **AI总结**: 使用Claude Code CLI生成中文论文摘要和关键要点
- 📚 **个人收藏**: 收藏感兴趣的论文，支持标签和笔记
- 📈 **周报生成**: 自动生成个人研究周报
- 👥 **用户管理**: 支持多用户，适合团队和导师使用
- ⏰ **定时抓取**: 每日北京时间10点自动更新

## 技术栈

### 后端
- **框架**: FastAPI
- **数据库**: PostgreSQL
- **任务调度**: APScheduler
- **AI服务**: Claude Code CLI
- **论文数据**: arXiv API

### 前端
- **框架**: Vue 3 + TypeScript
- **UI库**: Naive UI
- **状态管理**: Pinia
- **构建工具**: Vite

### 部署
- **容器化**: Docker + Docker Compose
- **反向代理**: Nginx
- **缓存**: Redis

## 快速开始

### 环境要求
- Python 3.11+
- Node.js 18+
- Docker & Docker Compose
- PostgreSQL 15+
- **Claude Code CLI** (必需)

### 安装步骤

1. **克隆项目**
```bash
git clone <repository-url>
cd everyday-paper
```

2. **配置环境变量**
```bash
cp .env.example .env
# 编辑.env文件，填入必要的配置
```

3. **启动服务**
```bash
# 开发环境
docker-compose up -d

# 生产环境
docker-compose -f docker-compose.prod.yml up -d
```

4. **初始化数据库**
```bash
# 运行数据库迁移
docker-compose exec backend alembic upgrade head

# 创建超级用户
docker-compose exec backend python -m app.init_db
```

5. **访问应用**
- 前端界面: http://localhost:3000
- API文档: http://localhost:8000/docs

## 配置说明

### 必需配置项
- `DATABASE_URL`: PostgreSQL数据库连接字符串
- `JWT_SECRET_KEY`: JWT令牌加密密钥
- **Claude Code CLI**: 确保`claude`命令在系统PATH中可用

### 可选配置项
- `REDIS_URL`: Redis缓存连接字符串
- `SMTP_*`: 邮件通知配置
- `FETCH_SCHEDULE`: 论文抓取时间安排
- `CLAUDE_CODE_COMMAND`: Claude Code命令路径（默认: `claude`）

## Claude Code集成

本项目使用Claude Code CLI而不是Claude API来实现AI功能，这样可以：

- 🔧 **本地化**: 无需管理API密钥
- 💰 **成本效率**: 避免API调用费用
- 🚀 **性能**: 本地命令执行更快
- 🔒 **隐私**: 数据在本地处理

### 确保Claude Code可用

在部署前，请确保系统中已安装Claude Code CLI：

```bash
# 检查Claude Code是否可用
claude --version

# 如果未安装，请按照Claude Code官方文档进行安装
```

### 测试Claude Code集成

```bash
# 进入后端目录
cd backend

# 运行集成测试
python test_claude_integration.py
```

测试将验证：
- 关键词生成功能
- 论文摘要生成
- 周报生成功能


### 后端开发
```bash
cd backend

# 安装依赖
pip install -r requirements.txt

# 运行开发服务器
uvicorn app.main:app --reload --port 8000

# 运行测试
pytest
```

### 前端开发
```bash
cd frontend

# 安装依赖
npm install

# 运行开发服务器
npm run dev

# 构建生产版本
npm run build
```

### 数据库迁移
```bash
# 创建新迁移
alembic revision --autogenerate -m "描述"

# 应用迁移
alembic upgrade head

# 回滚迁移
alembic downgrade -1
```

## API文档

后端API提供RESTful接口，主要包括：

- `/api/v1/auth/*` - 用户认证
- `/api/v1/papers/*` - 论文管理
- `/api/v1/topics/*` - 研究主题
- `/api/v1/collections/*` - 个人收藏
- `/api/v1/reports/*` - 报告生成

详细API文档请访问 `/docs` 页面查看Swagger文档。

## 系统架构

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Frontend  │◄──►│   Backend   │◄──►│  Database   │
│  (Vue 3)    │    │ (FastAPI)   │    │(PostgreSQL) │
└─────────────┘    └─────────────┘    └─────────────┘
                           │
                           ▼
                   ┌─────────────┐
                   │  Scheduler  │
                   │ (APScheduler)│
                   └─────────────┘
                           │
                           ▼
              ┌─────────────┬─────────────┐
              │   arXiv     │   Claude    │
              │     API     │   CLI       │
              └─────────────┴─────────────┘
```

## 贡献指南

1. Fork 项目
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开 Pull Request

## 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 联系方式

如有问题或建议，请提出Issue或联系项目维护者。

---

**注意**: 本项目仅用于学术研究和个人学习，请遵守arXiv的使用条款和相关法律法规。