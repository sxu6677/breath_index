@echo off
REM Market Breadth 开发环境启动脚本 (Windows)
REM 一键启动前端和后端服务

echo 🚀 启动 Market Breadth 开发环境...
echo ==============================================

REM 检查依赖
echo 🔍 检查依赖...

REM 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python 未安装，请先安装 Python 3.8+
    pause
    exit /b 1
)

REM 检查Node.js
node --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Node.js 未安装，请先安装 Node.js 16+
    pause
    exit /b 1
)

REM 检查后端虚拟环境
if not exist "backend\venv\Scripts\activate.bat" (
    echo ⚠️ 后端虚拟环境不存在，正在创建...
    cd backend
    python -m venv venv
    cd ..
)

REM 检查前端依赖
if not exist "frontend\node_modules" (
    echo ⚠️ 前端依赖未安装，正在安装...
    cd frontend
    npm install
    cd ..
)

echo ✅ 依赖检查完成

REM 创建停止脚本
echo 📝 创建停止脚本...
(
echo @echo off
echo REM Market Breadth 开发环境停止脚本
echo.
echo echo 🛑 停止 Market Breadth 开发环境...
echo echo ==============================================
echo.
echo echo 🔍 查找运行中的服务...
echo.
echo REM 停止后端进程
echo echo 🔧 停止后端服务...
echo taskkill /f /im python.exe /fi "WINDOWTITLE eq *uvicorn*" ^>nul 2^>^&1
echo taskkill /f /im python.exe /fi "COMMANDLINE eq *app.main*" ^>nul 2^>^&1
echo.
echo REM 停止前端进程  
echo echo 🎨 停止前端服务...
echo taskkill /f /im node.exe /fi "COMMANDLINE eq *vite*" ^>nul 2^>^&1
echo.
echo echo ✅ 服务已停止
echo echo ==============================================
echo echo 🎉 开发环境已完全停止
echo pause
) > stop-dev.bat

REM 启动后端服务
echo 🔧 启动后端服务...
cd backend

REM 激活虚拟环境并安装依赖
call venv\Scripts\activate.bat
pip install -r requirements.txt >nul 2>&1

REM 启动后端
echo 📡 后端API启动中... (http://127.0.0.1:8000)
start "Backend Server" cmd /k "python -c \"from app.main import app; import uvicorn; uvicorn.run(app, host='127.0.0.1', port=8000)\""

cd ..

REM 等待后端启动
echo ⏳ 等待后端服务启动...
timeout /t 3 /nobreak >nul

REM 启动前端服务
echo 🎨 启动前端服务...
cd frontend

REM 启动前端
echo 🌐 前端开发服务器启动中... (http://localhost:3000)
start "Frontend Server" cmd /k "npm run dev"

cd ..

REM 等待前端启动
echo ⏳ 等待前端服务启动...
timeout /t 5 /nobreak >nul

echo ==============================================
echo 🎉 Market Breadth 开发环境启动完成！
echo.
echo 📱 访问地址:
echo    前端界面: http://localhost:3000
echo    后端API:  http://127.0.0.1:8000
echo    API文档:  http://127.0.0.1:8000/docs
echo.
echo 💡 使用说明:
echo    - 首次启动需要2-10分钟下载数据
echo    - 运行 stop-dev.bat 停止所有服务
echo    - 或直接关闭终端窗口
echo.
echo 📊 系统状态检查:
echo    curl http://localhost:3000/api/system/status
echo.
echo ⏳ 服务已在新窗口中启动
pause