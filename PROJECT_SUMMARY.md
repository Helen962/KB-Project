# 项目文件清单

## 项目结构

```
KB-Project/
├── backend/                          # Django 后端
│   ├── config/                      # Django 配置
│   │   ├── __init__.py             # Celery 初始化
│   │   ├── settings.py             # 主配置文件
│   │   ├── urls.py                 # 路由配置
│   │   ├── wsgi.py                 # WSGI 配置
│   │   ├── asgi.py                 # ASGI 配置
│   │   └── celery.py               # Celery 配置
│   ├── knowledge/                   # 知识库应用
│   │   ├── __init__.py
│   │   ├── admin.py                # Django Admin 配置
│   │   ├── apps.py                 # 应用配置
│   │   ├── models.py               # 数据模型
│   │   ├── views.py                # API 视图
│   │   ├── serializers.py          # 序列化器
│   │   ├── urls.py                 # 路由配置
│   │   ├── tasks.py                # Celery 异步任务
│   │   ├── embedder.py             # 向量化模块
│   │   ├── vector_store.py         # 向量数据库
│   │   ├── llm_client.py           # LLM 客户端
│   │   ├── parsers/                # 文件解析器
│   │   │   ├── __init__.py
│   │   │   ├── pdf_parser.py      # PDF 解析
│   │   │   ├── docx_parser.py     # Word 解析
│   │   │   ├── excel_parser.py    # Excel 解析
│   │   │   ├── image_parser.py    # 图片 OCR
│   │   │   ├── url_parser.py      # URL 抓取
│   │   │   └── text_parser.py     # 文本解析
│   │   └── migrations/             # 数据库迁移
│   │       └── __init__.py
│   ├── manage.py                    # Django 管理脚本
│   └── requirements.txt             # Python 依赖
├── frontend/                         # Vue3 前端
│   ├── src/
│   │   ├── api/                    # API 调用
│   │   │   ├── request.ts          # Axios 配置
│   │   │   └── knowledge.ts        # 知识库 API
│   │   ├── router/                 # 路由配置
│   │   │   └── index.ts
│   │   ├── views/                  # 页面组件
│   │   │   ├── Upload.vue          # 上传页面
│   │   │   ├── Chat.vue            # 聊天页面
│   │   │   └── Knowledge.vue       # 知识管理页面
│   │   ├── App.vue                 # 根组件
│   │   └── main.ts                 # 入口文件
│   ├── index.html                   # HTML 模板
│   ├── package.json                 # Node 依赖
│   ├── vite.config.ts              # Vite 配置
│   ├── tsconfig.json               # TypeScript 配置
│   └── tsconfig.node.json          # Node TypeScript 配置
├── data/                            # 数据目录
│   ├── uploads/                    # 上传文件
│   │   └── .gitkeep
│   └── chroma_db/                  # Chroma 向量数据库
│       └── .gitkeep
├── .env                            # 环境变量（需配置）
├── .env.example                    # 环境变量示例
├── .gitignore                      # Git 忽略文件
├── start.bat                       # Windows 启动脚本
├── start.sh                        # Linux/Mac 启动脚本
├── README.md                       # 项目说明
└── QUICKSTART.md                   # 快速启动指南
```

## 核心功能模块

### 1. 文件解析模块 (backend/knowledge/parsers/)
- **PDF 解析**: 使用 pdfplumber 提取文本
- **Word 解析**: 使用 python-docx 提取文本和表格
- **Excel 解析**: 使用 pandas 和 openpyxl 提取数据
- **图片 OCR**: 使用 pytesseract 识别图片中的文字
- **URL 抓取**: 使用 BeautifulSoup 抓取网页内容
- **文本解析**: 支持多种编码的文本文件

### 2. 向量化模块 (backend/knowledge/embedder.py)
- 使用 Sentence Transformers 进行文本向量化
- 默认模型: paraphrase-multilingual-MiniLM-L12-v2（支持中文）
- 支持单个和批量向量化

### 3. 向量存储模块 (backend/knowledge/vector_store.py)
- 使用 Chroma 作为向量数据库
- 支持向量的增删改查
- 支持相似度检索和过滤

### 4. LLM 客户端 (backend/knowledge/llm_client.py)
- 使用 NVIDIA Nemotron API
- 支持 RAG（检索增强生成）
- 自动构建上下文和提示词

### 5. 异步任务 (backend/knowledge/tasks.py)
- 文件处理任务：解析、分块、向量化
- 文本处理任务：分块、向量化
- URL 处理任务：抓取、分块、向量化
- 向量删除任务：清理向量数据库

### 6. API 接口 (backend/knowledge/views.py)
- **文件管理**:
  - POST /api/files/upload/ - 文件上传
  - POST /api/files/submit_text/ - 提交文本
  - POST /api/files/import_url/ - 导入 URL
  - GET /api/files/ - 获取文件列表
  - DELETE /api/files/{id}/ - 删除文件
- **知识块查询**:
  - GET /api/chunks/ - 获取知识块列表
- **聊天对话**:
  - POST /api/chat/ask/ - 问答接口
  - GET /api/chat/sessions/ - 获取会话列表
  - GET /api/chat/session_messages/ - 获取会话消息

### 7. 前端页面
- **上传页面** (Upload.vue):
  - 文件上传（拖拽/选择）
  - 文本粘贴
  - URL 导入
  - 标签管理
  - 上传历史
- **聊天页面** (Chat.vue):
  - 会话管理
  - 实时对话
  - 引用来源显示
  - 消息历史
- **知识管理页面** (Knowledge.vue):
  - 文件列表
  - 知识块查看
  - 搜索和过滤
  - 删除管理

## 技术栈总结

### 后端
- **框架**: Django 5.0 + Django REST Framework
- **数据库**: MySQL 8.0
- **向量数据库**: Chroma
- **缓存/队列**: Redis
- **异步任务**: Celery
- **LLM**: NVIDIA Nemotron API
- **Embedding**: Sentence Transformers

### 前端
- **框架**: Vue 3 + TypeScript
- **UI 组件**: Element Plus
- **状态管理**: Pinia
- **路由**: Vue Router
- **HTTP 客户端**: Axios
- **构建工具**: Vite

### 文件处理
- **PDF**: pdfplumber
- **Word**: python-docx
- **Excel**: openpyxl, pandas
- **图片 OCR**: pytesseract
- **网页抓取**: BeautifulSoup4

## 数据库设计

### 1. files 表
- 存储文件元信息
- 字段: id, file_name, file_type, file_path, file_size, status, error_message, upload_time, processed_time

### 2. knowledge_chunks 表
- 存储知识块（文本分块）
- 字段: id, file_id, content, chunk_index, char_count, vector_id, page_number, tags, created_at

### 3. chat_sessions 表
- 存储聊天会话
- 字段: id, session_id, title, created_at, updated_at

### 4. chat_messages 表
- 存储聊天消息
- 字段: id, session_id, role, content, created_at
- 关联: referenced_chunks (多对多)

## 配置说明

### 环境变量 (.env)
```env
# Django 配置
SECRET_KEY=django-insecure-change-this-in-production
DEBUG=True

# MySQL 配置
DB_NAME=knowledge_base
DB_USER=root
DB_PASSWORD=kb_password
DB_HOST=localhost
DB_PORT=3306

# Redis 配置
REDIS_HOST=localhost
REDIS_PORT=6379

# NVIDIA API 配置
NVIDIA_API_KEY=your-nvidia-api-key-here
NVIDIA_API_BASE=https://integrate.api.nvidia.com/v1
NVIDIA_MODEL=nvidia/nemotron-4-340b-instruct

# Embedding 模型
EMBEDDING_MODEL=paraphrase-multilingual-MiniLM-L12-v2
```

## 启动流程

1. **安装依赖**
   - 后端: `pip install -r backend/requirements.txt`
   - 前端: `cd frontend && npm install`

2. **配置环境**
   - 复制 `.env.example` 到 `.env`
   - 修改数据库密码和 API Key

3. **启动服务**
   - MySQL: `docker run -d --name kb-mysql ...`
   - Redis: `docker run -d --name kb-redis ...`

4. **初始化数据库**
   - `python manage.py migrate`
   - `python manage.py createsuperuser`

5. **启动应用**
   - Windows: `start.bat`
   - Linux/Mac: `./start.sh`

## 访问地址

- 前端: http://localhost:5173
- 后端 API: http://localhost:8000/api
- Django Admin: http://localhost:8000/admin

## 项目特点

✅ **完整的 RAG 实现**: 检索增强生成，提高回答准确性
✅ **多格式支持**: PDF、Word、Excel、图片、文本、URL
✅ **异步处理**: Celery 异步处理大文件，不阻塞用户
✅ **向量检索**: 基于语义相似度的智能检索
✅ **本地部署**: 所有数据存储在本地，保护隐私
✅ **前后端分离**: 清晰的架构，易于维护和扩展
✅ **现代化 UI**: Element Plus 提供美观的用户界面
✅ **会话管理**: 支持多会话，保存对话历史

## 扩展建议

1. **添加用户认证**: 实现多用户支持
2. **优化检索算法**: 实现混合检索（向量+关键词）
3. **支持更多文件格式**: PPT、Markdown 等
4. **添加知识图谱**: 构建实体关系
5. **实现增量更新**: 支持文档更新而不是重新上传
6. **添加导出功能**: 导出对话记录、知识库
7. **实现权限管理**: 知识库访问控制
8. **添加统计分析**: 使用情况统计、热门问题

## 维护建议

1. **定期备份**: 备份 MySQL 数据库和 Chroma 向量库
2. **监控日志**: 定期查看 Django 和 Celery 日志
3. **更新依赖**: 定期更新 Python 和 Node 依赖
4. **清理数据**: 定期清理无用的文件和向量
5. **性能优化**: 根据使用情况调整分块和检索参数

## 许可证

MIT License
