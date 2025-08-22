<template>
  <div id="app">
    <el-container>
      <!-- 顶部导航栏 -->
      <el-header class="app-header">
        <div class="header-content">
          <div class="logo">
            <h1>📈 Market Breadth</h1>
            <span class="subtitle">交易指标展示平台</span>
          </div>
          <el-menu
            :default-active="$route.path"
            mode="horizontal"
            @select="handleMenuSelect"
            class="header-menu"
          >
            <el-menu-item index="/dashboard">
              <el-icon><Odometer /></el-icon>
              <span>主面板</span>
            </el-menu-item>
            <el-menu-item index="/industry">
              <el-icon><PieChart /></el-icon>
              <span>行业分析</span>
            </el-menu-item>
            <el-menu-item index="/history">
              <el-icon><TrendCharts /></el-icon>
              <span>历史趋势</span>
            </el-menu-item>
          </el-menu>
        </div>
      </el-header>

      <!-- 主要内容区域 -->
      <el-main class="app-main">
        <router-view />
      </el-main>

      <!-- 底部 -->
      <el-footer class="app-footer">
        <div class="footer-content">
          <span>© 2024 Market Breadth Dashboard | 个人使用</span>
          <span>数据来源: Yahoo Finance</span>
        </div>
      </el-footer>
    </el-container>
  </div>
</template>

<script>
export default {
  name: 'App',
  methods: {
    handleMenuSelect(key) {
      this.$router.push(key)
    }
  }
}
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

#app {
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.el-container {
  min-height: 100vh;
}

.app-header {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  border-bottom: 1px solid rgba(0, 0, 0, 0.1);
  padding: 0;
  height: 70px !important;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  height: 100%;
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}

.logo h1 {
  font-size: 24px;
  font-weight: 700;
  color: #2c3e50;
  margin: 0;
}

.logo .subtitle {
  font-size: 12px;
  color: #7f8c8d;
  display: block;
  margin-top: -5px;
}

.header-menu {
  border-bottom: none;
  background: transparent;
}

.header-menu .el-menu-item {
  color: #2c3e50;
  font-weight: 500;
}

.header-menu .el-menu-item:hover,
.header-menu .el-menu-item.is-active {
  color: #667eea;
  background: rgba(102, 126, 234, 0.1);
}

.app-main {
  padding: 20px;
  background: transparent;
  max-width: 1200px;
  margin: 0 auto;
  width: 100%;
}

.app-footer {
  background: rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(10px);
  border-top: 1px solid rgba(0, 0, 0, 0.1);
  height: 50px !important;
  padding: 0;
}

.footer-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  height: 100%;
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
  font-size: 12px;
  color: #7f8c8d;
}

/* 全局卡片样式 */
.el-card {
  border: none;
  border-radius: 12px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
}

.el-card .el-card__header {
  border-bottom: 1px solid rgba(0, 0, 0, 0.05);
  background: rgba(102, 126, 234, 0.05);
}

/* 响应式设计 */
@media (max-width: 768px) {
  .header-content {
    flex-direction: column;
    height: auto;
    padding: 10px;
  }
  
  .logo {
    margin-bottom: 10px;
  }
  
  .app-header {
    height: auto !important;
    padding: 10px 0;
  }
  
  .app-main {
    padding: 10px;
  }
  
  .footer-content {
    flex-direction: column;
    text-align: center;
    gap: 5px;
  }
}
</style>