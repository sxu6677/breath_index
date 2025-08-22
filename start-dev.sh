#!/bin/bash

# Market Breadth 开发环境启动脚本
# 一键启动前端和后端服务

set -e

echo "🚀 启动 Market Breadth 开发环境..."
echo "=============================================="

# 检查依赖是否已安装
check_dependencies() {
    echo "🔍 检查依赖..."
    
    # 检查Python
    if ! command -v python3 &> /dev/null; then
        echo "❌ Python3 未安装，请先安装 Python 3.8+"
        exit 1
    fi
    
    # 检查Node.js
    if ! command -v node &> /dev/null; then
        echo "❌ Node.js 未安装，请先安装 Node.js 16+"
        exit 1
    fi
    
    # 检查后端依赖
    if [ ! -f "backend/venv/bin/activate" ] && [ ! -f "backend/venv/Scripts/activate" ]; then
        echo "⚠️ 后端虚拟环境不存在，正在创建..."
        cd backend
        python3 -m venv venv
        cd ..
    fi
    
    # 检查前端依赖
    if [ ! -d "frontend/node_modules" ]; then
        echo "⚠️ 前端依赖未安装，正在安装..."
        cd frontend
        npm install
        cd ..
    fi
    
    echo "✅ 依赖检查完成"
}

# 启动后端服务
start_backend() {
    echo "🔧 启动后端服务..."
    cd backend
    
    # 激活虚拟环境
    if [ -f "venv/bin/activate" ]; then
        source venv/bin/activate
    elif [ -f "venv/Scripts/activate" ]; then
        source venv/Scripts/activate
    fi
    
    # 安装依赖（如果需要）
    pip install -r requirements.txt > /dev/null 2>&1
    
    # 启动后端
    echo "📡 后端API启动中... (http://127.0.0.1:8000)"
    python -c "from app.main import app; import uvicorn; uvicorn.run(app, host='127.0.0.1', port=8000)" &
    BACKEND_PID=$!
    
    cd ..
    
    # 等待后端启动
    echo "⏳ 等待后端服务启动..."
    sleep 3
    
    # 检查后端是否启动成功
    if curl -s http://127.0.0.1:8000/docs > /dev/null 2>&1; then
        echo "✅ 后端服务启动成功"
    else
        echo "⚠️ 后端服务可能需要更多时间启动"
    fi
}

# 启动前端服务
start_frontend() {
    echo "🎨 启动前端服务..."
    cd frontend
    
    # 启动前端
    echo "🌐 前端开发服务器启动中... (http://localhost:3000)"
    npm run dev &
    FRONTEND_PID=$!
    
    cd ..
    
    # 等待前端启动
    echo "⏳ 等待前端服务启动..."
    sleep 5
    
    echo "✅ 前端服务启动成功"
}

# 创建停止脚本
create_stop_script() {
    cat > stop-dev.sh << EOF
#!/bin/bash

# Market Breadth 开发环境停止脚本

echo "🛑 停止 Market Breadth 开发环境..."
echo "=============================================="

# 查找并停止进程
echo "🔍 查找运行中的服务..."

# 停止后端进程
BACKEND_PIDS=\$(ps aux | grep -E "(uvicorn|python.*app.main)" | grep -v grep | awk '{print \$2}')
if [ ! -z "\$BACKEND_PIDS" ]; then
    echo "🔧 停止后端服务..."
    for pid in \$BACKEND_PIDS; do
        kill -TERM \$pid 2>/dev/null || true
    done
    sleep 2
    # 强制停止
    for pid in \$BACKEND_PIDS; do
        kill -9 \$pid 2>/dev/null || true
    done
    echo "✅ 后端服务已停止"
else
    echo "ℹ️ 未找到运行中的后端服务"
fi

# 停止前端进程
FRONTEND_PIDS=\$(ps aux | grep -E "(vite|node.*vite)" | grep -v grep | awk '{print \$2}')
if [ ! -z "\$FRONTEND_PIDS" ]; then
    echo "🎨 停止前端服务..."
    for pid in \$FRONTEND_PIDS; do
        kill -TERM \$pid 2>/dev/null || true
    done
    sleep 2
    # 强制停止
    for pid in \$FRONTEND_PIDS; do
        kill -9 \$pid 2>/dev/null || true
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
EOF

    chmod +x stop-dev.sh
}

# 信号处理函数
cleanup() {
    echo ""
    echo "🛑 接收到停止信号，正在清理..."
    
    # 停止后台进程
    if [ ! -z "$BACKEND_PID" ]; then
        kill $BACKEND_PID 2>/dev/null || true
    fi
    if [ ! -z "$FRONTEND_PID" ]; then
        kill $FRONTEND_PID 2>/dev/null || true
    fi
    
    # 执行停止脚本
    ./stop-dev.sh
    exit 0
}

# 设置信号处理
trap cleanup SIGINT SIGTERM

# 主流程
main() {
    check_dependencies
    create_stop_script
    start_backend
    start_frontend
    
    echo "=============================================="
    echo "🎉 Market Breadth 开发环境启动完成！"
    echo ""
    echo "📱 访问地址:"
    echo "   前端界面: http://localhost:3000"
    echo "   后端API:  http://127.0.0.1:8000"
    echo "   API文档:  http://127.0.0.1:8000/docs"
    echo ""
    echo "💡 使用说明:"
    echo "   - 首次启动需要2-10分钟下载数据"
    echo "   - 按 Ctrl+C 停止所有服务"
    echo "   - 或运行 ./stop-dev.sh 停止服务"
    echo ""
    echo "📊 系统状态检查:"
    echo "   curl http://localhost:3000/api/system/status"
    echo ""
    echo "⏳ 服务运行中... 按 Ctrl+C 退出"
    
    # 保持脚本运行
    wait
}

# 运行主函数
main