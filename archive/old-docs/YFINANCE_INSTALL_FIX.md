# 🔧 yfinance未安装问题快速修复

## 🚨 问题现象
日志显示：`⚠️ yfinance未安装，跳过备用方法`

## ✅ 解决方案

### 🎯 方案1：重新构建环境（推荐）

#### 本地部署
```bash
# 停止服务
./stop-dev.sh

# 重新安装依赖
cd backend
pip install -r requirements.txt

# 重新启动
cd ..
./start-dev.sh
```

#### Docker部署
```bash
# 重新构建镜像（这会安装新依赖）
./docker-manage.sh build --no-cache

# 重启服务
./docker-manage.sh restart
```

### 🎯 方案2：手动安装yfinance

#### 本地部署
```bash
cd backend

# 激活虚拟环境
source venv/bin/activate  # Linux/Mac
# 或 venv\Scripts\activate  # Windows

# 安装yfinance
pip install yfinance==0.2.28

# 验证安装
python -c "import yfinance; print('yfinance安装成功')"
```

#### Docker部署
```bash
# 进入容器安装
docker-compose exec backend pip install yfinance==0.2.28

# 或重新构建（推荐）
./docker-manage.sh build
```

### 🎯 方案3：验证修复

安装完成后测试：

```bash
# 测试数据获取
curl -X POST http://localhost:3000/api/data/fix-prices?limit=5

# 查看日志
./docker-manage.sh logs -f backend
```

应该看到：
```
🔄 获取 AAPL 数据... ✅ yahooquery成功(252条)  
# 或者
🔄 获取 AAPL 数据... ❌ yahooquery错误
   🔄 AAPL 尝试yfinance备用... ✅ yfinance成功(252条)
```

## 📊 预期改进

安装yfinance后：
- ✅ **双重保障**：yahooquery失败时自动使用yfinance
- ✅ **提高成功率**：不同数据源的股票数据获取
- ✅ **更好的容错**：单一数据源问题不会导致完全失败

## 🚀 一键修复命令

```bash
# 本地部署一键修复
cd backend && pip install yfinance==0.2.28 && cd .. && ./stop-dev.sh && ./start-dev.sh

# Docker部署一键修复  
./docker-manage.sh build --no-cache && ./docker-manage.sh restart
```

---

**说明**：yfinance是Yahoo Finance数据获取的备用库，提供额外的数据获取可靠性。安装后系统会自动在主要方法失败时使用备用方法。