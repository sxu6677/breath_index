# Market Breadth Docker 部署指南

## 📋 部署前准备

### 系统要求
- Docker Engine 20.10+
- Docker Compose 2.0+
- 至少 2GB 可用内存
- 至少 5GB 可用磁盘空间

### 端口要求
- `3000`: 前端Web服务
- 内部端口 `8000`: 后端API服务（仅容器间通信）

## 🚀 快速部署

### 1. 克隆项目
```bash
git clone <repository-url>
cd breath_claude
```

### 2. 一键启动
```bash
# 构建并启动所有服务
docker-compose up -d

# 查看启动日志
docker-compose logs -f
```

### 3. 访问应用
- 前端界面: http://localhost:3000
- API文档: http://localhost:3000/api (通过nginx代理)

## 📊 服务状态检查

### 检查服务状态
```bash
# 查看所有服务状态
docker-compose ps

# 查看服务健康状态
docker-compose ps --format "table {{.Name}}\t{{.Status}}\t{{.Health}}"
```

### 查看日志
```bash
# 查看所有服务日志
docker-compose logs

# 查看特定服务日志
docker-compose logs backend
docker-compose logs frontend

# 实时跟踪日志
docker-compose logs -f backend
```

## 🔧 服务管理

### 启动/停止服务
```bash
# 启动服务
docker-compose start

# 停止服务
docker-compose stop

# 重启服务
docker-compose restart

# 停止并删除容器
docker-compose down

# 停止并删除容器、网络、卷
docker-compose down -v
```

### 重新构建
```bash
# 重新构建所有服务
docker-compose build

# 重新构建特定服务
docker-compose build backend
docker-compose build frontend

# 强制重新构建（不使用缓存）
docker-compose build --no-cache
```

## 📁 数据持久化

### 数据卷
- `backend_data`: 后端SQLite数据库数据
- `./logs/backend`: 后端日志（可选挂载）
- `./logs/frontend`: 前端nginx日志（可选挂载）

### 备份数据
```bash
# 创建数据备份
docker run --rm -v breath_claude_backend_data:/data -v $(pwd):/backup alpine tar czf /backup/backup-$(date +%Y%m%d-%H%M%S).tar.gz -C /data .

# 恢复数据备份
docker run --rm -v breath_claude_backend_data:/data -v $(pwd):/backup alpine tar xzf /backup/backup-20240805-120000.tar.gz -C /data
```

## ⚙️ 环境配置

### 环境变量
可以在 `docker-compose.yml` 中修改以下环境变量：

#### 后端配置
```yaml
environment:
  - API_HOST=0.0.0.0          # API绑定地址
  - API_PORT=8000             # API端口
  - DEBUG=false               # 调试模式
```

### 自定义配置文件
```bash
# 创建环境配置文件
cp docker-compose.yml docker-compose.override.yml

# 在 docker-compose.override.yml 中添加自定义配置
```

## 🔍 故障排除

### 常见问题

#### 1. 端口被占用
```bash
# 检查端口占用
lsof -i :3000
netstat -tulpn | grep :3000

# 修改端口（在docker-compose.yml中）
ports:
  - "8080:80"  # 改为其他端口
```

#### 2. 内存不足
```bash
# 检查系统资源
docker system df
docker stats

# 清理未使用的资源
docker system prune -a
```

#### 3. 服务启动失败
```bash
# 查看详细错误日志
docker-compose logs --details

# 检查服务健康状态
docker-compose exec backend python -c "import requests; print(requests.get('http://localhost:8000/api/system/status').json())"
```

#### 4. 数据更新问题
```bash
# 手动触发数据更新
curl -X POST http://localhost:3000/api/data/update

# 进入后端容器调试
docker-compose exec backend bash
```

### 性能优化

#### 1. 调整内存限制
```yaml
services:
  backend:
    deploy:
      resources:
        limits:
          memory: 1G
        reservations:
          memory: 512M
```

#### 2. 启用nginx缓存
```nginx
# 在 frontend/nginx.conf 中添加
location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg)$ {
    expires 1y;
    add_header Cache-Control "public, immutable";
}
```

## 🔄 更新部署

### 更新应用
```bash
# 拉取最新代码
git pull

# 重新构建并启动
docker-compose up -d --build

# 检查更新状态
docker-compose ps
```

### 滚动更新
```bash
# 逐个重启服务（零停机时间）
docker-compose up -d --no-deps backend
docker-compose up -d --no-deps frontend
```

## 📈 监控和日志

### 健康检查
```bash
# 检查服务健康状态
curl http://localhost:3000/api/system/status

# 检查容器健康状态
docker inspect --format='{{.State.Health.Status}}' market-breadth-backend
docker inspect --format='{{.State.Health.Status}}' market-breadth-frontend
```

### 日志管理
```bash
# 设置日志轮转（在docker-compose.yml中）
logging:
  driver: "json-file"
  options:
    max-size: "10m"
    max-file: "3"
```

## 🔒 安全建议

### 1. 网络安全
- 仅暴露必要的端口
- 使用内部网络进行服务间通信
- 考虑添加反向代理（如Traefik、Nginx Proxy Manager）

### 2. 数据安全
- 定期备份数据
- 使用加密的数据卷
- 限制容器权限

### 3. 生产环境配置
```yaml
# 生产环境 docker-compose.prod.yml
version: '3.8'
services:
  backend:
    restart: always
    environment:
      - DEBUG=false
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"
```

## 📞 支持与反馈

如果遇到问题，请提供以下信息：
1. Docker版本: `docker --version`
2. Docker Compose版本: `docker-compose --version`
3. 系统信息: `uname -a`
4. 错误日志: `docker-compose logs`

---

**提示**: 首次启动可能需要几分钟来下载和构建镜像，请耐心等待。数据更新过程也需要一些时间来获取股票数据。