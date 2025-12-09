#!/bin/bash
# DevDock 停止脚本

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

echo "🛑 停止 DevDock..."

# 停止后端
if [ -f "$PROJECT_DIR/data/backend.pid" ]; then
    BACKEND_PID=$(cat "$PROJECT_DIR/data/backend.pid")
    if kill -0 "$BACKEND_PID" 2>/dev/null; then
        echo "   停止后端 (PID: $BACKEND_PID)..."
        kill "$BACKEND_PID" 2>/dev/null || true
    fi
    rm "$PROJECT_DIR/data/backend.pid"
fi

# 停止前端
if [ -f "$PROJECT_DIR/data/frontend.pid" ]; then
    FRONTEND_PID=$(cat "$PROJECT_DIR/data/frontend.pid")
    if kill -0 "$FRONTEND_PID" 2>/dev/null; then
        echo "   停止前端 (PID: $FRONTEND_PID)..."
        kill "$FRONTEND_PID" 2>/dev/null || true
    fi
    rm "$PROJECT_DIR/data/frontend.pid"
fi

# 清理可能残留的进程
pkill -f "uvicorn.*main:app" 2>/dev/null || true
pkill -f "vite.*8080" 2>/dev/null || true

echo "✅ DevDock 已停止"

