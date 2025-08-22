# 🚀 Market Breadth 统一服务管理

## 📋 快速开始

### 本地开发环境

```bash
# 一键启动所有服务
./start-dev.sh

# 一键停止所有服务  
./stop-dev.sh
```

### Docker容器环境

```bash
# 一键启动所有服务
./docker-manage.sh start

# 一键停止所有服务
./docker-manage.sh stop

# 查看帮助
./docker-manage.sh --help
```

---

## 🎯 统一命令对照表

| 操作 | 本地开发 | Docker部署 | 说明 |
|------|----------|------------|------|
| **启动服务** | `./start-dev.sh` | `./docker-manage.sh start` | 一键启动前端+后端 |
| **停止服务** | `./stop-dev.sh` | `./docker-manage.sh stop` | 一键停止所有服务 |
| **重启服务** | 先停止再启动 | `./docker-manage.sh restart` | 完全重启 |
| **查看状态** | 检查端口占用 | `./docker-manage.sh status` | 服务运行状态 |
| **查看日志** | 终端输出 | `./docker-manage.sh logs -f` | 实时日志跟踪 |
| **健康检查** | API调用 | `./docker-manage.sh health` | 服务健康状态 |
| **数据备份** | 手动备份 | `./docker-manage.sh backup` | 备份数据库 |
| **数据恢复** | 手动恢复 | `./docker-manage.sh restore` | 恢复数据库 |

---

## ⚡ 常用操作示例

### 完全重启系统
```bash
# 本地开发
./stop-dev.sh && ./start-dev.sh

# Docker部署
./docker-manage.sh restart
```

### 查看系统状态
```bash
# 本地开发
curl http://localhost:3000/api/system/status

# Docker部署
./docker-manage.sh health
```

### 实时监控日志
```bash
# 本地开发
# 查看终端输出

# Docker部署
./docker-manage.sh logs -f
./docker-manage.sh logs -f backend  # 只看后端日志
```

---

## 🛠️ 管理脚本功能详解

### 本地开发脚本 (start-dev.sh)
- ✅ 自动检查依赖环境
- ✅ 自动创建虚拟环境
- ✅ 自动安装依赖包
- ✅ 并行启动前后端服务
- ✅ 智能错误处理
- ✅ 自动生成停止脚本

### Docker管理脚本 (docker-manage.sh)
- ✅ 完整的生命周期管理
- ✅ 智能健康检查
- ✅ 数据备份和恢复
- ✅ 彩色日志输出
- ✅ 详细的状态显示
- ✅ 安全的清理操作

---

## 🔧 自定义配置

### 修改端口配置
```bash
# 本地开发：编辑脚本内的端口变量
vi start-dev.sh

# Docker部署：编辑docker-compose.yml
vi docker-compose.yml
```

### 环境变量配置
```bash
# 本地开发：在启动脚本中设置
export DEBUG=true

# Docker部署：在docker-compose.yml中配置
environment:
  - DEBUG=true
```

---

## 📊 性能监控

### 系统资源监控
```bash
# 本地开发
htop
ps aux | grep -E "(uvicorn|vite)"

# Docker部署
docker stats
./docker-manage.sh status
```

### 服务健康检查
```bash
# 检查API是否响应
curl http://localhost:3000/api/system/status

# 检查初始化状态
curl http://localhost:3000/api/system/init-status
```

---

## 🚨 故障排除

### 常见问题快速解决

#### 端口被占用
```bash
# 本地开发
./stop-dev.sh  # 自动处理

# Docker部署
./docker-manage.sh stop
```

#### 服务无响应
```bash
# 本地开发
./stop-dev.sh
./start-dev.sh

# Docker部署
./docker-manage.sh restart
```

#### 数据异常
```bash
# Docker部署
./docker-manage.sh backup
./docker-manage.sh restore
```

---

## 💡 最佳实践

### 开发工作流
1. 启动开发环境：`./start-dev.sh`
2. 进行代码开发
3. 测试功能
4. 停止环境：`./stop-dev.sh`

### 生产部署流程
1. 部署服务：`./docker-manage.sh start`
2. 健康检查：`./docker-manage.sh health`
3. 监控日志：`./docker-manage.sh logs -f`
4. 定期备份：`./docker-manage.sh backup`

### 维护操作
- **日常检查**：`./docker-manage.sh status`
- **性能监控**：`./docker-manage.sh logs`
- **数据备份**：每日运行 `./docker-manage.sh backup`
- **系统更新**：重新构建 `./docker-manage.sh build --no-cache`

---

## 📞 技术支持

如需帮助，请提供以下信息：
1. 使用的部署方式（本地/Docker）
2. 执行的命令
3. 错误日志内容
4. 系统环境信息

运行健康检查命令获取系统状态：
```bash
# 本地开发
curl http://localhost:3000/api/system/status

# Docker部署
./docker-manage.sh health
```