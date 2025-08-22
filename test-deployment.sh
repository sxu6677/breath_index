#!/bin/bash

# Docker Deployment Test Script
# 用于验证Docker配置文件的正确性

echo "🐳 Market Breadth Docker部署测试脚本"
echo "========================================"

# 检查Docker和Docker Compose是否安装
echo "1. 检查Docker环境..."
if ! command -v docker &> /dev/null; then
    echo "❌ Docker未安装，请先安装Docker"
    echo "   安装指南: https://docs.docker.com/get-docker/"
    exit 1
else
    echo "✅ Docker已安装: $(docker --version)"
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose未安装，请先安装Docker Compose"
    echo "   安装指南: https://docs.docker.com/compose/install/"
    exit 1
else
    echo "✅ Docker Compose已安装: $(docker-compose --version)"
fi

# 检查必要文件是否存在
echo ""
echo "2. 检查配置文件..."
required_files=(
    "docker-compose.yml"
    "backend/Dockerfile"
    "backend/.dockerignore"
    "frontend/Dockerfile"
    "frontend/.dockerignore"
    "frontend/nginx.conf"
)

for file in "${required_files[@]}"; do
    if [ -f "$file" ]; then
        echo "✅ $file 存在"
    else
        echo "❌ $file 不存在"
        exit 1
    fi
done

# 验证docker-compose.yml语法
echo ""
echo "3. 验证Docker Compose配置..."
if docker-compose config > /dev/null 2>&1; then
    echo "✅ docker-compose.yml 语法正确"
else
    echo "❌ docker-compose.yml 语法错误:"
    docker-compose config
    exit 1
fi

# 检查端口是否被占用
echo ""
echo "4. 检查端口占用..."
if lsof -i :3000 &> /dev/null; then
    echo "⚠️  端口3000已被占用，可能需要停止其他服务或修改端口"
    lsof -i :3000
else
    echo "✅ 端口3000可用"
fi

# 构建测试
echo ""
echo "5. 开始构建镜像..."
echo "提示: 首次构建可能需要几分钟，请耐心等待..."

if docker-compose build; then
    echo "✅ 镜像构建成功"
else
    echo "❌ 镜像构建失败"
    exit 1
fi

# 启动服务
echo ""
echo "6. 启动服务..."
if docker-compose up -d; then
    echo "✅ 服务启动成功"
    
    # 等待服务启动
    echo "等待服务启动完成..."
    sleep 30
    
    # 检查服务状态
    echo ""
    echo "7. 检查服务状态..."
    docker-compose ps
    
    # 测试API连接
    echo ""
    echo "8. 测试服务连接..."
    
    # 等待后端健康检查通过
    echo "等待后端服务就绪..."
    timeout=120
    while [ $timeout -gt 0 ]; do
        if curl -s -f http://localhost:3000/api/system/status > /dev/null 2>&1; then
            echo "✅ 后端服务连接成功"
            break
        fi
        sleep 5
        timeout=$((timeout-5))
        echo "等待中... ($timeout 秒)"
    done
    
    if [ $timeout -le 0 ]; then
        echo "❌ 后端服务连接超时"
        echo "查看日志:"
        docker-compose logs backend
        exit 1
    fi
    
    # 测试前端
    if curl -s -f http://localhost:3000/ > /dev/null 2>&1; then
        echo "✅ 前端服务连接成功"
    else
        echo "❌ 前端服务连接失败"
        echo "查看日志:"
        docker-compose logs frontend
        exit 1
    fi
    
    echo ""
    echo "🎉 部署测试完成！"
    echo "=========================================="
    echo "✅ 所有服务正常运行"
    echo "🌐 前端地址: http://localhost:3000"
    echo "📊 API地址: http://localhost:3000/api"
    echo ""
    echo "管理命令:"
    echo "  查看状态: docker-compose ps"
    echo "  查看日志: docker-compose logs -f"
    echo "  停止服务: docker-compose down"
    echo "  重启服务: docker-compose restart"
    
else
    echo "❌ 服务启动失败"
    docker-compose logs
    exit 1
fi