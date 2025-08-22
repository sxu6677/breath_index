# Market Breadth 交易指标展示系统部署指南

## 📋 项目概述

Market Breadth是一个基于S&P 500成分股的市场广度指标展示系统，提供实时的市场内部强弱分析。

### 技术栈
- **后端**: Python + FastAPI + SQLite + Yahoo Finance API
- **前端**: Vue.js 3 + Element Plus + ECharts
- **部署**: Docker + Nginx

### 主要功能
- 📊 市场广度指标计算和展示
- 🏭 行业分类广度分析
- 📈 历史趋势图表
- 🔄 自动数据更新
- 📱 响应式界面设计

---

## 🚀 部署方案一：本地开发部署

### 环境要求
- Python 3.8+
- Node.js 16+
- npm 或 yarn

### ⚠️ 首次启动重要提示
**首次启动时系统需要从Yahoo Finance下载大量数据，请注意：**
- 🕐 **预计耗时**: 2-10分钟（取决于网络速度）
- 📊 **数据量**: 需下载约500只S&P 500股票的历史价格数据
- 💾 **存储空间**: 约需50-100MB空间存储数据
- 🔄 **自动重试**: 系统会自动处理网络错误和重试机制
- ⏱️ **超时设置**: 前端已优化超时设置，最长等待10分钟

### 🎯 一键启动（推荐）

#### Linux/Mac 系统
```bash
# 克隆项目
git clone <repository-url>
cd breath_claude

# 一键启动所有服务
./start-dev.sh
```

#### Windows 系统
```batch
# 克隆项目
git clone <repository-url>
cd breath_claude

# 一键启动所有服务
start-dev.bat
```

### 🛑 一键停止

#### Linux/Mac 系统
```bash
# 停止所有服务
./stop-dev.sh

# 或者按 Ctrl+C（如果start-dev.sh仍在运行）
```

#### Windows 系统
```batch
# 停止所有服务
stop-dev.bat

# 或者关闭启动的终端窗口
```

### 📋 手动部署（可选）

如果需要分别启动服务，请按以下步骤：

#### 1. 准备项目
```bash
git clone <repository-url>
cd breath_claude
```

#### 2. 后端部署
```bash
cd backend

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或 venv\Scripts\activate  # Windows

# 安装依赖并启动
pip install -r requirements.txt
python -c "from app.main import app; import uvicorn; uvicorn.run(app, host='127.0.0.1', port=8000)"
```

#### 3. 前端部署
```bash
cd frontend
npm install
npm run dev
```

### 🌐 访问应用
- **前端界面**: http://localhost:3000
- **后端API**: http://127.0.0.1:8000
- **API文档**: http://127.0.0.1:8000/docs

### ✨ 首次使用
1. 访问前端界面 http://localhost:3000
2. 系统会自动开始初始化数据
3. 等待数据下载完成（2-10分钟）
4. 完成后即可使用所有功能

---

## 🐳 部署方案二：Docker容器化部署

### 环境要求
- Docker Engine 20.10+
- Docker Compose 2.0+
- 至少 2GB 可用内存
- 至少 5GB 可用磁盘空间

### ⚠️ 首次启动重要提示
**Docker首次部署时需要构建镜像和初始化数据：**
- 🏗️ **镜像构建**: 首次需要3-5分钟构建Docker镜像
- 📊 **数据初始化**: 需要2-10分钟下载和处理股票数据
- 🔍 **状态监控**: 可通过管理脚本查看详细进度
- 💾 **数据持久化**: 数据会自动保存到Docker卷中
- 🔄 **健康检查**: 系统包含自动健康检查，确保服务正常运行

### 🎯 一键部署（推荐）

```bash
# 克隆项目
git clone <repository-url>
cd breath_claude

# 使用Docker管理脚本一键启动（默认共享数据库模式）
./docker-manage.sh start

# 查看服务状态
./docker-manage.sh status

# 查看实时日志
./docker-manage.sh logs -f
```

### 🔧 数据库配置模式

Docker部署支持两种数据库配置模式：

#### 模式一：共享数据库模式（默认推荐）
```bash
# 默认模式：Docker和本地脚本共享相同的数据库
./docker-manage.sh start                    # 使用默认共享模式
./docker-manage.sh start --data-mode=shared # 明确指定共享模式

# 生成共享模式配置文件
./docker-manage.sh config shared
```

**特点**：
- ✅ Docker容器与本地脚本使用相同数据库文件（`./backend/data/market_data.db`）
- ✅ 数据完全同步，可随时切换运行方式
- ✅ 适合开发和测试环境
- ✅ 数据持久化且易于备份

#### 模式二：隔离数据库模式
```bash
# 隔离模式：Docker使用独立的数据卷
./docker-manage.sh start --data-mode=isolated

# 生成隔离模式配置文件
./docker-manage.sh config isolated
```

**特点**：
- 🔒 Docker使用独立的数据卷（`backend_data`）
- 🔒 与本地脚本数据完全隔离
- 🔒 适合生产环境或独立测试
- ⚠️  数据无法直接与本地脚本共享

### 🛑 Docker服务管理

#### 基础操作
```bash
# 启动所有服务（默认共享模式）
./docker-manage.sh start
./docker-manage.sh start --data-mode=shared   # 明确指定共享模式
./docker-manage.sh start --data-mode=isolated # 使用隔离模式

# 停止所有服务
./docker-manage.sh stop

# 重启所有服务
./docker-manage.sh restart
./docker-manage.sh restart --data-mode=isolated # 重启时可切换模式

# 查看服务状态
./docker-manage.sh status

# 检查健康状态
./docker-manage.sh health
```

#### 配置管理
```bash
# 生成Docker配置文件
./docker-manage.sh config                 # 使用默认共享模式
./docker-manage.sh config shared          # 生成共享模式配置
./docker-manage.sh config isolated        # 生成隔离模式配置

# 使用全局参数指定模式
./docker-manage.sh --data-mode=shared start
./docker-manage.sh --data-mode=isolated build
```

#### 日志管理
```bash
# 查看所有服务日志
./docker-manage.sh logs

# 实时跟踪日志
./docker-manage.sh logs -f

# 查看特定服务日志
./docker-manage.sh logs backend
./docker-manage.sh logs frontend
```

#### 构建和维护
```bash
# 重新构建镜像
./docker-manage.sh build

# 不使用缓存重新构建
./docker-manage.sh build --no-cache

# 清理资源（保留数据）
./docker-manage.sh clean

# 完全重置（删除所有数据）
./docker-manage.sh reset
```

#### 数据管理
```bash
# 备份数据
./docker-manage.sh backup

# 恢复数据
./docker-manage.sh restore
```

### 📋 传统Docker Compose命令（可选）

如果不使用管理脚本，也可以直接使用Docker Compose：

```bash
# 启动服务
docker-compose up -d

# 停止服务
docker-compose stop

# 查看状态
docker-compose ps

# 查看日志
docker-compose logs -f

# 停止并删除容器
docker-compose down
```

### 🌐 访问应用
- **前端界面**: http://localhost:3000
- **API接口**: http://localhost:3000/api（通过nginx代理）

### 🔧 管理脚本使用指南

Docker管理脚本 `./docker-manage.sh` 提供了完整的服务管理功能：

```bash
# 查看完整帮助信息
./docker-manage.sh --help

# 常用操作
./docker-manage.sh start                      # 启动服务（默认共享模式）
./docker-manage.sh start --data-mode=isolated # 启动服务（隔离模式）
./docker-manage.sh stop                       # 停止服务  
./docker-manage.sh status                     # 查看状态
./docker-manage.sh health                     # 健康检查
./docker-manage.sh logs -f                    # 实时日志
./docker-manage.sh config shared              # 生成共享模式配置
```

#### 完整命令列表
```bash
# 服务管理
./docker-manage.sh start [--data-mode=MODE]   # 启动所有服务
./docker-manage.sh stop                       # 停止所有服务
./docker-manage.sh restart [--data-mode=MODE] # 重启所有服务
./docker-manage.sh status                     # 查看服务状态
./docker-manage.sh health                     # 检查服务健康状态

# 配置管理
./docker-manage.sh config [shared|isolated]   # 生成Docker配置文件

# 构建管理
./docker-manage.sh build [--no-cache]         # 构建镜像
./docker-manage.sh clean                      # 清理资源（保留数据）
./docker-manage.sh reset                      # 完全重置（删除所有数据）

# 日志管理
./docker-manage.sh logs [-f] [backend|frontend] # 查看日志

# 数据管理
./docker-manage.sh backup                     # 备份数据
./docker-manage.sh restore                    # 恢复数据

# 全局选项
--data-mode=shared    # 共享数据库模式（默认）
--data-mode=isolated  # 隔离数据库模式
-h, --help           # 显示帮助信息
```

---

## ⚙️ 配置说明

### 环境变量配置

#### 后端配置
可以通过环境变量或修改 `backend/config.py` 来配置：

```python
# API配置
API_HOST = "127.0.0.1"  # API绑定地址
API_PORT = 8000         # API端口
DEBUG = True            # 调试模式

# 数据更新配置
UPDATE_INTERVAL_HOURS = 24  # 数据更新间隔（小时）
SMA_PERIOD = 20            # 移动平均线周期
```

#### Docker环境变量
在 `docker-compose.yml` 中可以修改：
```yaml
environment:
  - API_HOST=0.0.0.0
  - API_PORT=8000
  - DEBUG=false
```

### 端口配置
- 本地部署：前端3000，后端8000
- Docker部署：前端3000，后端内部8000（通过nginx代理）

---

## 🔧 功能使用指南

### 主要页面
1. **主面板**: 显示当前市场广度、最强行业、健康行业数等核心指标
2. **行业分析**: 各行业广度排名、分布图表、详细数据表格
3. **历史趋势**: 不同时间段的市场广度历史数据和趋势分析

### 数据更新
- **自动更新**: 系统会在启动时自动获取数据
- **手动更新**: 点击各页面的"刷新数据"按钮
- **API更新**: POST请求 `/api/data/update`

### 指标说明
- **市场广度**: 所有行业中股价高于20日均线的股票百分比的平均值
- **行业广度**: 特定行业中股价高于20日均线的股票百分比
- **健康行业**: 广度超过50%的行业数量

---

## 🔍 故障排除

### 常见问题

#### 1. 首次启动超时或加载缓慢
```bash
# 问题现象
- 前端显示"加载数据失败: timeout of 30000ms exceeded"
- 页面长时间显示加载状态
- 后端日志显示数据下载中

# 解决方案
1. 耐心等待：首次启动需要2-10分钟下载数据
2. 检查网络：确保能正常访问Yahoo Finance
3. 查看进度：
   # 本地部署 - 查看后端控制台日志
   # Docker部署 - 查看容器日志
   docker-compose logs -f backend
   
4. 重新启动：如果长时间无响应，可重启服务
   # 本地部署
   Ctrl+C 停止后重新启动
   
   # Docker部署  
   docker-compose restart
```

#### 2. 端口被占用
```bash
# 检查端口占用
lsof -i :3000
lsof -i :8000

# 停止占用端口的进程
kill -9 $(lsof -t -i:3000)  # 本地部署
kill -9 $(lsof -t -i:8000)

# Docker部署修改端口
# 在docker-compose.yml中修改端口映射：
ports:
  - "8080:80"  # 改为其他端口
```

#### 2. 服务无法正常停止
```bash
# 本地部署强制停止
ps aux | grep -E "(uvicorn|vite)"
kill -9 <进程ID>

# Docker部署强制停止
docker-compose kill
docker-compose down --timeout 0

# 系统级强制停止
sudo pkill -f "docker-compose"
sudo pkill -f "uvicorn" 
sudo pkill -f "node.*vite"
```

#### 3. 完全清理系统资源
```bash
# Docker环境完全清理
docker-compose down -v  # 停止并删除容器和数据卷
docker system prune -a  # 清理所有无用资源
docker volume prune     # 清理无用数据卷

# 本地部署清理
# 停止服务后无需额外清理，重新启动即可
```

#### 4. 数据获取失败
- 检查网络连接
- 确认Yahoo Finance API可访问
- 查看后端日志获取详细错误信息

#### 5. 前端无法连接后端
- 确认后端服务正常启动
- 检查API地址配置是否正确
- 查看浏览器控制台错误信息

#### 6. Docker相关问题
```bash
# 检查Docker服务状态
docker --version
docker-compose --version

# 清理Docker资源
docker system prune -a

# 查看容器状态
docker-compose ps --format "table {{.Name}}\t{{.Status}}\t{{.Health}}"
```

### 服务停止的常见场景

#### 场景1：临时停止服务
```bash
# Docker部署
docker-compose stop
# 需要时重新启动: docker-compose start

# 本地部署
# 在终端按 Ctrl+C 停止
```

#### 场景2：完全停止并清理
```bash
# Docker部署（保留数据）
docker-compose down

# Docker部署（删除数据，慎用！）
docker-compose down -v

# 本地部署
# Ctrl+C 停止服务，无需额外清理
```

#### 场景3：重启服务
```bash
# Docker部署
docker-compose restart

# 或者先停止再启动
docker-compose stop
docker-compose start

# 本地部署
# Ctrl+C 停止后重新运行启动命令
```

#### 场景4：更新代码后重启
```bash
# Docker部署（需要重新构建）
docker-compose down
docker-compose up -d --build

# 本地部署
# Ctrl+C 停止，拉取最新代码，重新启动
```

---

## 📈 性能优化建议

### 系统要求
- **最小配置**: 2核CPU, 2GB内存, 5GB磁盘
- **推荐配置**: 4核CPU, 4GB内存, 10GB磁盘

### 优化建议
1. **数据缓存**: 系统会自动缓存Yahoo Finance数据
2. **定期备份**: 建议定期备份SQLite数据库
3. **日志管理**: 配置日志轮转避免日志文件过大
4. **网络优化**: 使用CDN加速静态资源加载

---

## 🔒 安全注意事项

### 本地部署
- 仅绑定本地地址（127.0.0.1）
- 不要暴露到公网
- 定期更新依赖包

### Docker部署
- 使用内部网络进行服务间通信
- 仅暴露必要的端口
- 考虑添加反向代理（nginx、traefik等）
- 启用HTTPS（生产环境）

---

## 📞 技术支持

### 系统监控
```bash
# 检查系统状态
curl http://localhost:3000/api/system/status

# 检查服务健康状态（Docker）
docker-compose ps
```

### 获取帮助
如果遇到问题，请提供以下信息：
1. 部署方式（本地/Docker）
2. 系统信息（OS版本）
3. 错误日志
4. 服务状态

---

## 📚 详细文档

### Docker部署专题文档
- 📖 [Docker启动方式完整指南](./DOCKER_STARTUP_GUIDE.md) - 详细的Docker配置和使用说明
- 🔧 [数据库配置模式详解](./DOCKER_STARTUP_GUIDE.md#🔧-数据库配置模式详解) - 共享vs隔离模式对比
- 🔄 [模式切换指南](./DOCKER_STARTUP_GUIDE.md#🔄-模式切换指南) - 在不同模式间切换的完整步骤

### 其他技术文档
- 📋 [统一命令文档](./UNIFIED_COMMANDS.md) - 所有可用命令的参考
- 🐳 [Docker部署文档](./DOCKER_DEPLOY.md) - 基础Docker部署说明
- 🧪 [部署测试脚本](./test-deployment.sh) - Docker部署验证工具
- 📁 [历史文档归档](./archive/) - 旧版修复文档和历史记录

---

## 📝 更新日志

### v2.0.0 (最新)
- ✨ **新增**: 可配置数据库模式（共享/隔离）
- 🔧 **增强**: Docker管理脚本支持 `--data-mode` 参数
- 📝 **新增**: `config` 命令用于生成Docker配置
- 🛡️ **改进**: 防重复下载机制和10分钟数据完整性检查
- 📊 **优化**: 前端进度显示和错误处理
- 📖 **文档**: 完整的Docker启动方式指南

### v1.0.0
- 初始版本发布
- 支持市场广度指标计算
- 完整的前后端功能
- Docker容器化部署支持

---

**提示**: 首次启动需要下载S&P 500股票数据，可能需要几分钟时间。请在数据加载完成后再使用各项功能。