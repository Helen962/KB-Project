#!/bin/bash

echo "========================================"
echo "个人知识库系统启动脚本"
echo "========================================"
echo ""

# 检查 .env 文件
if [ ! -f .env ]; then
    echo "[错误] 未找到 .env 文件"
    echo "请复制 .env.example 到 .env 并配置"
    exit 1
fi

echo "[1/5] 检查 MySQL 连接..."
mysql -h localhost -u root -pMeatball-passw0rd! -e "SELECT 1;" > /dev/null 2>&1
if [ $? -ne 0 ]; then
    echo "[警告] MySQL 连接失败，请确保 MySQL 服务已启动"
    echo "你可以使用 Docker: docker run -d --name kb-mysql -e MYSQL_ROOT_PASSWORD=kb_password -e MYSQL_DATABASE=knowledge_base -p 3306:3306 mysql:8.0"
fi

echo "[2/5] 检查 Redis 连接..."
redis-cli ping > /dev/null 2>&1
if [ $? -ne 0 ]; then
    echo "[警告] Redis 连接失败，请确保 Redis 服务已启动"
    echo "你可以使用 Docker: docker run -d --name kb-redis -p 6379:6379 redis:7-alpine"
fi

export HF_ENDPOINT=https://hf-mirror.com
echo "[3/5] 启动 Django 后端..."
cd backend
python manage.py runserver --traceback 8000 &
DJANGO_PID=$!
cd ..

sleep 3

echo "[4/5] 启动 Celery Worker..."
cd backend
celery -A config worker -l info &
CELERY_PID=$!
cd ..

sleep 3

echo "[5/5] 启动 Vue 前端..."
cd frontend
npm run dev &
FRONTEND_PID=$!
cd ..

echo ""
echo "========================================"
echo "启动完成！"
echo "========================================"
echo "前端地址: http://localhost:5173"
echo "后端地址: http://localhost:8000"
echo "Django Admin: http://localhost:8000/admin"
echo "========================================"
echo ""
echo "按 Ctrl+C 停止所有服务"

# 等待用户中断
trap "kill $DJANGO_PID $CELERY_PID $FRONTEND_PID; exit" INT
wait
