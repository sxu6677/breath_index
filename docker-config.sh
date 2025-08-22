#!/bin/bash

# Docker 配置管理脚本
# 用于动态生成 docker-compose 配置文件

set -e

# 默认配置
DEFAULT_DATA_MODE="shared"  # shared: 共享本地数据库, isolated: 使用独立Docker volume
DATA_MODE="${1:-$DEFAULT_DATA_MODE}"

# 颜色定义
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}🔧 Docker 配置管理器${NC}"
echo "=============================================="

generate_docker_compose() {
    local mode=$1
    local compose_file="docker-compose.generated.yml"
    
    echo -e "${BLUE}📝 生成 Docker Compose 配置...${NC}"
    echo "   模式: $mode"
    
    if [ "$mode" = "shared" ]; then
        # 共享模式：挂载本地数据目录
        cat > "$compose_file" << 'EOF'
version: '3.8'

services:
  # 后端API服务
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    container_name: breath_backend
    restart: unless-stopped
    environment:
      - API_HOST=0.0.0.0
      - API_PORT=8000
      - DEBUG=false
    volumes:
      # 共享本地数据库（直接挂载）
      - ./backend/data:/app/data
      # 可选：挂载日志目录
      - ./logs/backend:/app/logs
    networks:
      - market-breadth-network
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 60s

  # 前端Web服务
  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    container_name: breath_frontend
    restart: unless-stopped
    ports:
      - "3000:80"
    depends_on:
      backend:
        condition: service_started
    volumes:
      # 可选：挂载nginx日志
      - ./logs/frontend:/var/log/nginx
    networks:
      - market-breadth-network
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost/"]
      interval: 30s
      timeout: 3s
      retries: 3
      start_period: 10s

networks:
  # 内部网络
  market-breadth-network:
    driver: bridge
EOF
        echo -e "${GREEN}✅ 生成共享数据库配置${NC}"
        echo "   数据库位置: ./backend/data/market_data.db (与本地脚本共享)"
        
    else
        # 隔离模式：使用Docker volume
        cat > "$compose_file" << 'EOF'
version: '3.8'

services:
  # 后端API服务
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    container_name: breath_backend
    restart: unless-stopped
    environment:
      - API_HOST=0.0.0.0
      - API_PORT=8000
      - DEBUG=false
    volumes:
      # 独立数据库（Docker Volume）
      - backend_data:/app/data
      # 可选：挂载日志目录
      - ./logs/backend:/app/logs
    networks:
      - market-breadth-network
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 60s

  # 前端Web服务
  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    container_name: breath_frontend
    restart: unless-stopped
    ports:
      - "3000:80"
    depends_on:
      backend:
        condition: service_started
    volumes:
      # 可选：挂载nginx日志
      - ./logs/frontend:/var/log/nginx
    networks:
      - market-breadth-network
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost/"]
      interval: 30s
      timeout: 3s
      retries: 3
      start_period: 10s

volumes:
  # 后端数据持久化（独立Volume）
  backend_data:
    driver: local

networks:
  # 内部网络
  market-breadth-network:
    driver: bridge
EOF
        echo -e "${YELLOW}⚠️  生成隔离数据库配置${NC}"
        echo "   数据库位置: Docker Volume (与本地脚本隔离)"
    fi
    
    echo "   配置文件: $compose_file"
}

show_usage() {
    echo ""
    echo "使用方法:"
    echo "  $0 [shared|isolated]"
    echo ""
    echo "模式说明:"
    echo "  shared   - 共享本地数据库 (默认)"
    echo "  isolated - 使用独立Docker volume"
    echo ""
    echo "示例:"
    echo "  $0                # 使用默认模式 (shared)"
    echo "  $0 shared         # 明确指定共享模式"
    echo "  $0 isolated       # 使用隔离模式"
}

# 参数验证
if [ "$DATA_MODE" != "shared" ] && [ "$DATA_MODE" != "isolated" ]; then
    echo -e "${YELLOW}❌ 无效的模式: $DATA_MODE${NC}"
    show_usage
    exit 1
fi

# 生成配置
generate_docker_compose "$DATA_MODE"

echo "=============================================="
echo -e "${GREEN}🎉 Docker 配置生成完成！${NC}"
echo ""
echo "下一步操作:"
echo "  docker-compose -f docker-compose.generated.yml up -d"
echo ""

if [ "$DATA_MODE" = "shared" ]; then
    echo "💡 提示："
    echo "  - Docker容器将使用与本地脚本相同的数据库"
    echo "  - 数据在两种启动方式间完全同步"
    echo "  - 适合开发和测试环境"
else
    echo "⚠️  注意："
    echo "  - Docker容器使用独立的数据库"
    echo "  - 与本地脚本的数据完全隔离"
    echo "  - 适合生产环境或独立测试"
fi
echo ""