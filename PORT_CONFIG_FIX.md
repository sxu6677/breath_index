# 🔧 端口配置错误修复

## 🚨 问题现象
```
13:16:06 [vite] http proxy error at /api/system/status:
Error: connect ECONNREFUSED 127.0.0.1:8001
    at TCPConnectWrap.afterConnect [as oncomplete] (node:net:637:16) (x6)
```

## 🔍 问题原因
前端 Vite 配置中的 API 代理端口设置错误：
- **错误配置**：`http://127.0.0.1:8001` 
- **正确配置**：`http://127.0.0.1:8000`

后端实际运行在 8000 端口，但前端试图连接 8001 端口。

## ✅ 修复方案

### 文件：`frontend/vite.config.js`

**修复前：**
```javascript
server: {
  port: 3000,
  proxy: {
    '/api': {
      target: 'http://127.0.0.1:8001',  // ❌ 错误端口
      changeOrigin: true
    }
  }
}
```

**修复后：**
```javascript
server: {
  port: 3000,
  proxy: {
    '/api': {
      target: 'http://127.0.0.1:8000',  // ✅ 正确端口
      changeOrigin: true
    }
  }
}
```

## 🚀 应用修复

修复配置后需要**重启前端服务**：

### 本地开发
```bash
# 停止前端服务 (Ctrl+C)
# 然后重新启动
npm run dev

# 或使用统一脚本
./stop-dev.sh && ./start-dev.sh
```

### Docker部署  
```bash
# 重启前端容器
docker-compose restart frontend

# 或使用管理脚本
./docker-manage.sh restart
```

## 🎯 端口配置总结

| 服务 | 端口 | 说明 |
|------|------|------|
| 前端开发服务器 | 3000 | Vite dev server |
| 后端 API 服务 | 8000 | FastAPI server |
| 前端代理配置 | → 8000 | 代理到后端 |

## ✅ 验证修复

修复后，以下请求应该正常工作：

```bash
# 通过前端代理访问API
curl http://localhost:3000/api/system/status

# 直接访问后端API  
curl http://127.0.0.1:8000/api/system/status
```

## 🔍 排查类似问题

如果遇到类似的连接错误：

1. **检查端口配置**：
   ```bash
   # 检查哪些进程在使用端口
   lsof -i :8000
   lsof -i :8001
   
   # 检查配置文件
   grep -r "8001" frontend/
   ```

2. **验证服务状态**：
   ```bash
   # 检查后端是否在正确端口运行
   curl http://127.0.0.1:8000/docs
   
   # 检查前端代理配置
   cat frontend/vite.config.js
   ```

3. **重启服务**：
   ```bash
   # 本地开发
   ./stop-dev.sh && ./start-dev.sh
   
   # Docker
   ./docker-manage.sh restart
   ```

---

**总结**：端口配置错误已修复，前端现在正确代理到后端的 8000 端口。重启前端服务后问题即可解决。