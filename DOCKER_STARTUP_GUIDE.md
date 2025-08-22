# Docker 启动方式完整指南

## 📋 概述

本文档详细说明了Market Breadth应用的所有Docker启动方式和配置选项，包括最新的数据库配置模式功能。

---

## 🚀 快速启动

### 默认启动（推荐）
```bash
# 使用默认共享数据库模式启动
./docker-manage.sh start
```

### 指定模式启动
```bash
# 共享数据库模式（与本地脚本共享数据）
./docker-manage.sh start --data-mode=shared

# 隔离数据库模式（独立Docker数据卷）
./docker-manage.sh start --data-mode=isolated
```

---

## 🔧 数据库配置模式详解

### 模式对比

| 特性 | 共享模式 (shared) | 隔离模式 (isolated) |
|------|------------------|-------------------|
| 数据库位置 | `./backend/data/market_data.db` | Docker Volume `backend_data` |
| 数据同步 | ✅ 与本地脚本完全同步 | ❌ 完全隔离 |
| 适用场景 | 开发、测试环境 | 生产、独立测试环境 |
| 数据备份 | 📁 直接访问文件 | 🐳 需要Docker命令 |
| 切换成本 | 🔄 无缝切换 | ⚠️ 需要数据迁移 |

### 共享模式 (shared) - 默认推荐

**特点：**
- Docker容器直接挂载本地数据库文件
- 本地脚本和Docker容器使用相同数据
- 可以随时在两种启动方式间切换
- 数据持久化在本地文件系统

**配置示例：**
```yaml
services:
  backend:
    volumes:
      - ./backend/data:/app/data  # 直接挂载本地目录
```

**使用场景：**
- 🛠️ 开发环境：需要频繁切换运行方式
- 🧪 测试环境：需要检查数据一致性
- 🔄 迁移场景：从本地部署迁移到Docker

### 隔离模式 (isolated)

**特点：**
- Docker容器使用独立的数据卷
- 与本地脚本数据完全隔离
- 更符合容器化最佳实践
- 数据安全性更高

**配置示例：**
```yaml
services:
  backend:
    volumes:
      - backend_data:/app/data  # 使用Docker数据卷
volumes:
  backend_data:
    driver: local
```

**使用场景：**
- 🏭 生产环境：需要数据隔离和安全性
- 🔒 独立测试：需要干净的测试环境
- 📦 纯容器化：完全基于Docker的部署

---

## 📝 完整命令参考

### 服务管理命令

```bash
# 启动服务
./docker-manage.sh start                      # 默认共享模式
./docker-manage.sh start --data-mode=shared   # 明确指定共享模式
./docker-manage.sh start --data-mode=isolated # 隔离模式

# 停止服务
./docker-manage.sh stop

# 重启服务（可切换模式）
./docker-manage.sh restart
./docker-manage.sh restart --data-mode=isolated

# 查看状态
./docker-manage.sh status
./docker-manage.sh health
```

### 配置管理命令

```bash
# 生成配置文件
./docker-manage.sh config                 # 默认共享模式
./docker-manage.sh config shared          # 共享模式
./docker-manage.sh config isolated        # 隔离模式

# 使用全局参数
./docker-manage.sh --data-mode=shared config
./docker-manage.sh --data-mode=isolated build --no-cache
```

### 构建和维护命令

```bash
# 构建镜像
./docker-manage.sh build                  # 使用当前模式
./docker-manage.sh build --no-cache       # 不使用缓存
./docker-manage.sh --data-mode=isolated build

# 清理和重置
./docker-manage.sh clean                  # 清理容器（保留数据）
./docker-manage.sh reset                  # 完全重置（删除数据）
```

### 日志和监控命令

```bash
# 查看日志
./docker-manage.sh logs                   # 所有服务日志
./docker-manage.sh logs -f                # 实时跟踪
./docker-manage.sh logs backend           # 后端服务日志
./docker-manage.sh logs frontend          # 前端服务日志
```

### 数据管理命令

```bash
# 数据备份和恢复
./docker-manage.sh backup                 # 创建数据备份
./docker-manage.sh restore                # 从备份恢复数据
```

---

## 🔄 模式切换指南

### 从共享模式切换到隔离模式

1. **停止当前服务**
   ```bash
   ./docker-manage.sh stop
   ```

2. **备份数据（可选）**
   ```bash
   cp -r backend/data backend/data.backup
   ```

3. **切换到隔离模式启动**
   ```bash
   ./docker-manage.sh start --data-mode=isolated
   ```

4. **数据迁移（如需要）**
   ```bash
   # 将本地数据导入到Docker卷
   docker run --rm \
     -v $(pwd)/backend/data:/source \
     -v breath_claude_backend_data:/dest \
     alpine cp -r /source/. /dest/
   ```

### 从隔离模式切换到共享模式

1. **停止当前服务**
   ```bash
   ./docker-manage.sh stop
   ```

2. **导出Docker卷数据（如需要）**
   ```bash
   docker run --rm \
     -v breath_claude_backend_data:/source \
     -v $(pwd)/backend/data:/dest \
     alpine cp -r /source/. /dest/
   ```

3. **切换到共享模式启动**
   ```bash
   ./docker-manage.sh start --data-mode=shared
   ```

---

## 🛠️ 配置文件详解

### 自动生成的配置文件

运行Docker命令时，系统会自动生成 `docker-compose.generated.yml` 配置文件：

```bash
./docker-manage.sh start --data-mode=shared
# 生成: docker-compose.generated.yml (共享模式配置)

./docker-manage.sh config isolated
# 生成: docker-compose.generated.yml (隔离模式配置)
```

### 配置文件结构

**共享模式配置：**
```yaml
version: '3.8'
services:
  backend:
    volumes:
      - ./backend/data:/app/data        # 挂载本地目录
```

**隔离模式配置：**
```yaml
version: '3.8'
services:
  backend:
    volumes:
      - backend_data:/app/data          # 使用Docker卷
volumes:
  backend_data:
    driver: local
```

---

## 📊 使用建议

### 开发环境建议
- ✅ 使用 **共享模式**
- 🔄 便于在Docker和本地间切换调试
- 📁 直接访问数据库文件进行分析
- 🛠️ 支持热重载和快速迭代

### 生产环境建议
- ✅ 使用 **隔离模式**
- 🔒 数据安全性和隔离性更好
- 📦 符合容器化最佳实践
- 🏭 便于集群部署和管理

### 测试环境建议
- 🧪 **功能测试**：使用共享模式，便于验证数据
- 🔍 **集成测试**：使用隔离模式，确保环境干净
- ⚡ **性能测试**：使用隔离模式，避免外部干扰

---

## 🔍 故障排除

### 常见问题

#### 1. 配置文件生成失败
```bash
# 检查docker-config.sh权限
chmod +x docker-config.sh

# 手动运行配置脚本
./docker-config.sh shared
```

#### 2. 数据模式参数无效
```bash
# 错误示例
./docker-manage.sh start --data-mode=custom  # 报错：无效模式

# 正确用法
./docker-manage.sh start --data-mode=shared    # ✓
./docker-manage.sh start --data-mode=isolated  # ✓
```

#### 3. Docker卷数据丢失
```bash
# 检查数据卷是否存在
docker volume ls | grep backend_data

# 恢复数据卷（如果有备份）
./docker-manage.sh restore
```

#### 4. 权限问题
```bash
# 确保脚本有执行权限
chmod +x docker-manage.sh docker-config.sh

# 检查数据目录权限
ls -la backend/data/
```

### 调试模式

启用详细日志输出：
```bash
# 查看详细构建过程
./docker-manage.sh build --no-cache

# 查看服务启动日志
./docker-manage.sh logs -f

# 检查容器健康状态
docker-compose ps --format "table {{.Name}}\t{{.Status}}\t{{.Health}}"
```

---

## 📚 示例场景

### 场景1：开发者日常工作
```bash
# 早上启动开发环境（共享模式）
./docker-manage.sh start

# 中午切换到本地运行调试
./docker-manage.sh stop
./start-dev.sh

# 下午继续Docker开发
./stop-dev.sh  
./docker-manage.sh start

# 晚上停止所有服务
./docker-manage.sh stop
```

### 场景2：生产部署
```bash
# 构建生产镜像
./docker-manage.sh build --no-cache

# 启动生产服务（隔离模式）
./docker-manage.sh start --data-mode=isolated

# 检查服务状态
./docker-manage.sh health

# 创建定期备份
crontab -e
# 添加: 0 2 * * * /path/to/docker-manage.sh backup
```

### 场景3：测试环境搭建
```bash
# 创建干净的测试环境
./docker-manage.sh config isolated
./docker-manage.sh build
./docker-manage.sh start --data-mode=isolated

# 运行测试
./docker-manage.sh logs -f &
# 执行测试脚本...

# 清理测试环境
./docker-manage.sh reset
```

---

## 🎯 最佳实践

### 1. 版本控制
- ✅ 将 `docker-compose.override.yml` 加入版本控制
- ❌ 不要提交 `docker-compose.generated.yml`（自动生成）
- 📝 在README中记录当前使用的启动方式

### 2. 数据管理
```bash
# 定期备份数据（共享模式）
cp backend/data/market_data.db backups/market_data_$(date +%Y%m%d).db

# 备份Docker卷数据（隔离模式）
./docker-manage.sh backup
```

### 3. 监控和维护
```bash
# 定期检查服务健康状态
./docker-manage.sh health

# 清理旧的Docker资源
./docker-manage.sh clean
docker system prune -f
```

### 4. 环境隔离
- 🏠 本地开发：共享模式 + 本地脚本灵活切换
- 🧪 测试环境：隔离模式确保数据干净
- 🏭 生产环境：隔离模式确保稳定性

---

## 📞 技术支持

如果遇到问题，请提供以下信息：
1. 使用的启动命令
2. 数据库模式（shared/isolated）
3. 错误日志输出
4. 系统环境信息

```bash
# 收集诊断信息
./docker-manage.sh --help > debug_info.txt
./docker-manage.sh status >> debug_info.txt
docker-compose ps >> debug_info.txt
```

---

**更新时间**: 2024-08-22  
**版本**: v2.0.0 - 支持可配置数据库模式