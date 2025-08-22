#!/bin/bash

# Market Breadth 开发环境停止脚本

echo "🛑 停止 Market Breadth 开发环境..."
echo "=============================================="

# 查找并停止进程
echo "🔍 查找运行中的服务..."

# 停止后端进程
BACKEND_PIDS=$(ps aux | grep -E "(uvicorn|python.*app.main)" | grep -v grep | awk '{print $2}')
if [ ! -z "$BACKEND_PIDS" ]; then
    echo "🔧 停止后端服务..."
    for pid in $BACKEND_PIDS; do
        kill -TERM $pid 2>/dev/null || true
    done
    sleep 2
    # 强制停止
    for pid in $BACKEND_PIDS; do
        kill -9 $pid 2>/dev/null || true
    done
    echo "✅ 后端服务已停止"
else
    echo "ℹ️ 未找到运行中的后端服务"
fi

# 停止前端进程
FRONTEND_PIDS=$(ps aux | grep -E "(vite|node.*vite)" | grep -v grep | awk '{print $2}')
if [ ! -z "$FRONTEND_PIDS" ]; then
    echo "🎨 停止前端服务..."
    for pid in $FRONTEND_PIDS; do
        kill -TERM $pid 2>/dev/null || true
    done
    sleep 2
    # 强制停止
    for pid in $FRONTEND_PIDS; do
        kill -9 $pid 2>/dev/null || true
    done
    echo "✅ 前端服务已停止"
else
    echo "ℹ️ 未找到运行中的前端服务"
fi

# 检查端口是否释放
echo "🔍 检查端口状态..."
if lsof -i :8000 > /dev/null 2>&1; then
    echo "⚠️ 端口 8000 仍被占用"
    lsof -i :8000
else
    echo "✅ 后端端口 8000 已释放"
fi

if lsof -i :3000 > /dev/null 2>&1; then
    echo "⚠️ 端口 3000 仍被占用"
    lsof -i :3000
else
    echo "✅ 前端端口 3000 已释放"
fi

echo "=============================================="
echo "🎉 开发环境已完全停止"
