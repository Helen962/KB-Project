# 快速启动指南

## 第一次运行前的准备

### 1. 安装 Python 依赖

```bash
cd backend
pip install -r requirements.txt
```

### 2. 安装前端依赖

```bash
cd frontend
npm install
```

### 3. 配置环境变量

编辑项目根目录的 `.env` 文件：

```env
# 必须配置的项目
DB_PASSWORD=kb_password          # MySQL 密码
NVIDIA_API_KEY=your-api-key      # NVIDIA API Key（从 https://build.nvidia.com/ 获取）

# 可选配置
DB_NAME=knowledge_base
DB_USER=root
DB_HOST=localhost
DB_PORT=3306
```

### 4. 启动 MySQL

**使用 Docker（推荐）：**
```bash
docker run -d --name kb-mysql \
  -e MYSQL_ROOT_PASSWORD=kb_password \
  -e MYSQL_DATABASE=knowledge_base \
  -p 3306:3306 \
  mysql:8.0
```

**或者使用本地 MySQL：**
- 确保 MySQL 服务已启动
- 创建数据库：`CREATE DATABASE knowledge_base CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;`

### 5. 启动 Redis

**使用 Docker（推荐）：**
```bash
docker run -d --name kb-redis -p 6379:6379 redis:7-alpine
```

**或者使用本地 Redis：**
- Windows: 下载并启动 Redis
- Linux/Mac: `redis-server`

### 6. 初始化数据库

```bash
cd backend
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser  # 创建管理员账号（可选）
```

### 7. 下载 Embedding 模型（首次运行会自动下载）

首次运行时，系统会自动下载 `paraphrase-multilingual-MiniLM-L12-v2` 模型（约 400MB）。

如果下载速度慢，可以手动下载：
```bash
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')"
```

## 启动项目

### 方式一：使用启动脚本（推荐）

**Windows:**
```bash
start.bat
```

**Linux/Mac:**
```bash
chmod +x start.sh
./start.sh
```

### 方式二：手动启动

**终端 1 - Django 后端:**
```bash
cd backend
python manage.py runserver 8000
```

**终端 2 - Celery Worker:**
```bash
cd backend
celery -A config worker -l info -P eventlet
```

**终端 3 - Vue 前端:**
```bash
cd frontend
npm run dev
```

## 访问应用

- **前端界面**: http://localhost:5173
- **后端 API**: http://localhost:8000/api
- **Django Admin**: http://localhost:8000/admin

## 常见问题

### 1. MySQL 连接失败

**错误信息**: `Can't connect to MySQL server`

**解决方法**:
- 检查 MySQL 是否启动：`mysql -h localhost -u root -p`
- 检查 `.env` 中的数据库配置是否正确
- 如果使用 Docker，检查容器是否运行：`docker ps`

### 2. Redis 连接失败

**错误信息**: `Error connecting to Redis`

**解决方法**:
- 检查 Redis 是否启动：`redis-cli ping`（应返回 PONG）
- 如果使用 Docker，检查容器是否运行：`docker ps`

### 3. Celery 任务不执行

**问题**: 文件上传后一直显示"待处理"状态

**解决方法**:
- 确保 Celery Worker 正在运行
- 检查 Celery 日志是否有错误
- 重启 Celery Worker

### 4. 图片 OCR 失败

**错误信息**: `TesseractNotFoundError`

**解决方法**:
安装 Tesseract OCR：
- **Windows**: 下载安装 https://github.com/UB-Mannheim/tesseract/wiki
- **Linux**: `sudo apt-get install tesseract-ocr tesseract-ocr-chi-sim`
- **Mac**: `brew install tesseract tesseract-lang`

### 5. NVIDIA API 调用失败

**错误信息**: `Invalid API key`

**解决方法**:
1. 访问 https://build.nvidia.com/
2. 注册账号并获取 API Key
3. 在 `.env` 文件中配置 `NVIDIA_API_KEY`

### 6. 前端无法连接后端

**错误信息**: `Network Error` 或 `CORS error`

**解决方法**:
- 确保后端在 8000 端口运行
- 检查 `backend/config/settings.py` 中的 CORS 配置
- 清除浏览器缓存

### 7. 端口被占用

**错误信息**: `Address already in use`

**解决方法**:
- 修改端口号：
  - 后端：`python manage.py runserver 8001`
  - 前端：修改 `frontend/vite.config.ts` 中的 `server.port`

## 测试功能

### 1. 测试文件上传

1. 访问 http://localhost:5173/upload
2. 上传一个 PDF 或 TXT 文件
3. 等待处理完成（状态变为"已完成"）

### 2. 测试聊天问答

1. 访问 http://localhost:5173/chat
2. 输入问题，例如："文档中提到了什么？"
3. 查看 AI 回答和引用来源

### 3. 测试知识管理

1. 访问 http://localhost:5173/knowledge
2. 查看已上传的文件和知识块
3. 点击"查看"按钮查看详细内容

## 性能优化建议

### 1. 使用 GPU 加速（可选）

如果有 NVIDIA GPU，可以安装 GPU 版本的依赖：
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### 2. 调整文本分块参数

编辑 `backend/knowledge/tasks.py`：
```python
splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,        # 增大可减少块数量
    chunk_overlap=50,      # 增大可提高检索准确度
)
```

### 3. 调整检索数量

编辑前端代码或在聊天时指定 `top_k` 参数：
```javascript
await askQuestion({
  question: userQuestion,
  top_k: 10  // 增大可获取更多上下文
})
```

## 下一步

- 阅读 [README.md](README.md) 了解更多功能
- 访问 Django Admin 管理后台数据
- 自定义 Embedding 模型或 LLM 模型
- 添加更多文件类型支持

## 获取帮助

如有问题，请：
1. 检查日志输出
2. 查看 [README.md](README.md) 中的常见问题
3. 提交 Issue

祝使用愉快！🎉
