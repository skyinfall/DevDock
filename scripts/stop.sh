#!/bin/bash
# DevDock 停止脚本

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
NGINX_DIR="$PROJECT_DIR/nginx"

echo "🛑 停止 DevDock..."

# 停止 Nginx
if [ -f "$PROJECT_DIR/data/nginx.pid" ]; then
    NGINX_PID=$(cat "$PROJECT_DIR/data/nginx.pid")
    if kill -0 "$NGINX_PID" 2>/dev/null; then
        echo "   停止 Nginx (PID: $NGINX_PID)..."
        nginx -s stop -e "$PROJECT_DIR/logs/nginx_error.log" -c "$NGINX_DIR/nginx.conf" -p "$PROJECT_DIR/" 2>/dev/null || kill "$NGINX_PID" 2>/dev/null || true
    fi
    rm -f "$PROJECT_DIR/data/nginx.pid"
fi

# 停止后端
if [ -f "$PROJECT_DIR/data/backend.pid" ]; then
    BACKEND_PID=$(cat "$PROJECT_DIR/data/backend.pid")
    if kill -0 "$BACKEND_PID" 2>/dev/null; then
        echo "   停止后端 (PID: $BACKEND_PID)..."
        kill "$BACKEND_PID" 2>/dev/null || true
    fi
    rm -f "$PROJECT_DIR/data/backend.pid"
fi

# 停止前端
if [ -f "$PROJECT_DIR/data/frontend.pid" ]; then
    FRONTEND_PID=$(cat "$PROJECT_DIR/data/frontend.pid")
    if kill -0 "$FRONTEND_PID" 2>/dev/null; then
        echo "   停止前端 (PID: $FRONTEND_PID)..."
        kill "$FRONTEND_PID" 2>/dev/null || true
    fi
    rm -f "$PROJECT_DIR/data/frontend.pid"
fi

# 清理可能残留的进程
pkill -f "uvicorn.*main:app" 2>/dev/null || true
pkill -f "vite.*3000" 2>/dev/null || true

echo "✅ DevDock 已停止"

