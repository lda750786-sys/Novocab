# NovelVocab Backend API

小说背单词应用的 Python + FastAPI 后端。

## 功能特性

- 📚 小说管理 (创建、读取、删除)
- 📖 章节管理
- 📝 单词管理和查询
- 👤 用户认证 (JWT)
- 📚 生词本管理 (添加、删除、更新学习状态)
- 📊 阅读进度追踪

## 项目结构

```
backend/
├── app/
│   ├── main.py              # FastAPI 应用入口
│   ├── config.py            # 配置管理
│   ├── models/              # SQLAlchemy ORM 模型
│   ├── schemas/             # Pydantic 数据验证模型
│   ├── routes/              # API 路由
│   ├── services/            # 业务逻辑
│   ├── db/                  # 数据库配置
│   └── utils/               # 工具函数
├── data/                    # 样本数据
├── migrations/              # 数据库迁移 (Alembic)
├── tests/                   # 测试
├── requirements.txt         # 依赖包
├── .env                     # 环境变量 (开发)
└── README.md
```

## 快速开始

### 1. 创建虚拟环境

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 运行服务器

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

服务器将在 `http://localhost:8000` 启动

### 4. 导入演示数据

在另一个终端:

```bash
python data/import_sample_data.py
```

这将导入"小王子"小说的样本数据。

## API 文档

启动服务器后，访问以下地址查看交互式 API 文档:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API 端点概览

### 认证 (Authentication)
- `POST /api/auth/register` - 注册新用户
- `POST /api/auth/login` - 用户登录
- `POST /api/auth/refresh` - 刷新令牌

### 小说 (Novels)
- `GET /api/novels` - 获取小说列表
- `POST /api/novels` - 创建小说
- `GET /api/novels/{novel_id}` - 获取小说详情
- `POST /api/novels/{novel_id}/chapters` - 添加章节
- `GET /api/novels/{novel_id}/chapters` - 获取章节列表
- `GET /api/novels/{novel_id}/chapters/{chapter_id}` - 获取章节内容

### 单词 (Words)
- `GET /api/words/search?q={query}` - 搜索单词
- `GET /api/words/{word_id}` - 获取单词详情

### 生词本 (Vocabulary)
- `POST /api/users/{user_id}/vocabulary` - 添加单词到生词本
- `GET /api/users/{user_id}/vocabulary` - 获取用户生词本
- `PATCH /api/users/{user_id}/vocabulary/{vocab_id}` - 更新生词
- `DELETE /api/users/{user_id}/vocabulary/{vocab_id}` - 删除生词

### 阅读进度 (Reading Progress)
- `GET /api/users/{user_id}/reading-progress/{novel_id}` - 获取阅读进度
- `PATCH /api/users/{user_id}/reading-progress/{novel_id}` - 更新阅读进度

## 使用示例

### 1. 注册用户

```bash
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "username": "testuser",
    "password": "password123"
  }'
```

响应:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### 2. 获取小说列表

```bash
curl -X GET "http://localhost:8000/api/novels"
```

### 3. 添加单词到生词本

```bash
curl -X POST "http://localhost:8000/api/users/1/vocabulary" \
  -H "Authorization: Bearer {access_token}" \
  -H "Content-Type: application/json" \
  -d '{
    "word_id": 1,
    "status": "learning"
  }'
```

## 环境变量

查看 `.env.example` 了解所有可用的环境变量。主要变量:

- `DATABASE_URL` - 数据库连接字符串
- `SECRET_KEY` - JWT 签名密钥
- `DEBUG` - 调试模式

## 数据库

项目使用 SQLite 进行开发。生产环境建议使用 PostgreSQL。

切换到 PostgreSQL:
```
DATABASE_URL=postgresql://user:password@localhost:5432/novel_vocab
```

## 测试

```bash
pytest tests/
```

## 部署

### 使用 Gunicorn (生产环境)

```bash
pip install gunicorn
gunicorn app.main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker
```

### 使用 Docker

```bash
docker build -t novel-vocab-api .
docker run -p 8000:8000 novel-vocab-api
```

## 许可证

MIT
