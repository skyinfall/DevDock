#!/bin/bash
# DevDock 开发模式脚本 - 前后端分开运行，方便调试

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

echo "🔧 DevDock 开发模式"
echo ""

# 创建必要的目录
mkdir -p "$PROJECT_DIR/logs"
mkdir -p "$PROJECT_DIR/data"

# 启动后端
start_backend() {
    echo "🖥️  启动后端服务..."
    cd "$PROJECT_DIR/backend"
    
    if [ ! -d "venv" ]; then
        python3 -m venv venv
    fi
    
    source venv/bin/activate
    pip install -r requirements.txt -q
    
    echo "   后端运行在 http://localhost:8081"
    echo "   API 文档: http://localhost:8081/docs"
    python main.py
}

# 启动前端
# 前端使用 3000 端口，8080 保留给 Nginx 统一入口
start_frontend() {
    echo "🎨 启动前端服务..."
    cd "$PROJECT_DIR/frontend"
    
    if [ ! -d "node_modules" ]; then
        npm install
    fi
    
    echo "   前端运行在 http://localhost:3000"
    echo "   (8080 端口保留给 Nginx 统一入口)"
    npm run dev -- --port 3000 --host
}

# 根据参数选择启动
case "$1" in
    backend|be)
        start_backend
        ;;
    frontend|fe)
        start_frontend
        ;;
    *)
        echo "用法: $0 [backend|frontend]"
        echo ""
        echo "  backend (be) - 启动后端服务"
        echo "  frontend (fe) - 启动前端服务"
        echo ""
        echo "💡 提示: 建议开两个终端分别运行前后端"
        ;;
esac

