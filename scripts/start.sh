#!/bin/bash
# DevDock 启动脚本

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
NGINX_DIR="$PROJECT_DIR/nginx"

echo "🚀 启动 DevDock..."

# 检查 Python 环境
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误: 未找到 python3"
    exit 1
fi

# 检查 Node.js 环境
if ! command -v npm &> /dev/null; then
    echo "❌ 错误: 未找到 npm"
    exit 1
fi

# 检查 nginx 环境
NGINX_AVAILABLE=false
if command -v nginx &> /dev/null; then
    NGINX_AVAILABLE=true
    echo "✓ 检测到 nginx"
else
    echo "⚠️  未检测到 nginx，将跳过 nginx 启动（可通过端口 3000 直接访问前端）"
fi

# 创建必要的目录
mkdir -p "$PROJECT_DIR/logs"
mkdir -p "$PROJECT_DIR/data"

# 安装后端依赖
echo "📦 安装后端依赖..."
cd "$PROJECT_DIR/backend"
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi
source venv/bin/activate
pip install -r requirements.txt -q

# 安装前端依赖
echo "📦 安装前端依赖..."
cd "$PROJECT_DIR/frontend"
if [ ! -d "node_modules" ]; then
    npm install
fi

# 构建前端（可选，用于生产模式）
if [ "$1" = "--build" ]; then
    echo "🔨 构建前端..."
    npm run build
fi

# 启动后端服务
echo "🖥️  启动后端服务..."
cd "$PROJECT_DIR/backend"
source venv/bin/activate
nohup python main.py > "$PROJECT_DIR/logs/backend.log" 2>&1 &
BACKEND_PID=$!
echo $BACKEND_PID > "$PROJECT_DIR/data/backend.pid"
echo "   后端 PID: $BACKEND_PID"

# 等待后端启动
sleep 2

# 启动前端开发服务器（开发模式）
# 前端使用 3000 端口，8080 保留给 Nginx 统一入口
if [ "$1" != "--build" ]; then
    echo "🎨 启动前端开发服务..."
    cd "$PROJECT_DIR/frontend"
    nohup npm run dev -- --port 3000 --host > "$PROJECT_DIR/logs/frontend.log" 2>&1 &
    FRONTEND_PID=$!
    echo $FRONTEND_PID > "$PROJECT_DIR/data/frontend.pid"
    echo "   前端 PID: $FRONTEND_PID"
fi

# 等待前端启动
sleep 2

# 启动 Nginx（如果可用）
if [ "$NGINX_AVAILABLE" = true ]; then
    echo "🌐 启动 Nginx..."
    cd "$NGINX_DIR"
    
    # 测试配置
    if nginx -t -c "$NGINX_DIR/nginx.conf" -p "$NGINX_DIR" 2>/dev/null; then
        # 启动 nginx
        nginx -c "$NGINX_DIR/nginx.conf" -p "$NGINX_DIR" 2>/dev/null && \
            echo "   Nginx 已启动 (统一入口 :8080)" || \
            echo "⚠️  Nginx 启动失败，请检查端口 8080 是否被占用"
    else
        echo "⚠️  Nginx 配置验证失败，跳过启动"
    fi
fi

echo ""
echo "✅ DevDock 启动成功!"
echo ""
echo "📍 访问地址:"
if [ "$NGINX_AVAILABLE" = true ]; then
    echo "   统一入口: http://localhost:8080 (通过 Nginx)"
fi
echo "   管理界面: http://localhost:3000 (直连前端)"
echo "   API 文档: http://localhost:8081/docs"
echo ""
echo "📝 日志文件:"
echo "   后端: $PROJECT_DIR/logs/backend.log"
echo "   前端: $PROJECT_DIR/logs/frontend.log"
if [ "$NGINX_AVAILABLE" = true ]; then
    echo "   Nginx: $PROJECT_DIR/logs/nginx_error.log"
fi
echo ""
echo "💡 使用 ./scripts/stop.sh 停止服务"

