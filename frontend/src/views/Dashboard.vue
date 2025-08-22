<template>
  <div class="dashboard">
    <!-- 页面标题 -->
    <div class="page-header">
      <h2>市场广度指标面板</h2>
      <p>实时监控S&P 500市场内部健康状况</p>
    </div>

    <!-- 加载状态 -->
    <div v-if="loading" class="loading-container">
      <div class="loading-content">
        <div class="loading-spinner">
          <el-icon class="is-loading" size="48px"><Loading /></el-icon>
        </div>
        <h3>正在加载市场数据</h3>
        <p class="loading-message">{{ loadingMessage }}</p>
        <div class="loading-tips">
          <p>💡 <strong>首次启动提示：</strong></p>
          <ul>
            <li>🔄 系统正在从Yahoo Finance获取S&P 500数据</li>
            <li>📊 需要处理约500只股票的历史价格数据</li>
            <li>⏱️ 预计需要2-5分钟，请耐心等待</li>
            <li>📈 完成后即可正常使用所有功能</li>
          </ul>
          <div v-if="showBackendRestartTip" class="restart-tip">
            <p>💡 <strong>温馨提示：</strong></p>
            <p>🔧 检测到后端服务可能需要重启以获得更好的初始化进度显示</p>
            <p>📝 如使用本地部署：运行 <code>./stop-dev.sh && ./start-dev.sh</code></p>
            <p>🐳 如使用Docker：运行 <code>./docker-manage.sh restart</code></p>
          </div>
        </div>
        <el-progress :percentage="loadingProgress" :show-text="true" />
      </div>
    </div>

    <!-- 主要内容 -->
    <div v-else class="dashboard-content">
      <!-- 核心指标卡片 -->
      <el-row :gutter="20" class="metrics-row">
        <el-col :span="8">
          <el-card class="metric-card primary-metric">
            <template #header>
              <div class="card-header">
                <span>当前市场广度</span>
                <el-tag :type="breadthTrendType" size="small">{{ breadthTrend }}</el-tag>
              </div>
            </template>
            <div class="metric-value">
              <span class="value">{{ marketBreadth }}%</span>
              <div class="metric-info">
                <span class="date">{{ breadthDate }}</span>
              </div>
            </div>
          </el-card>
        </el-col>

        <el-col :span="8">
          <el-card class="metric-card">
            <template #header>
              <div class="card-header">
                <span>最强行业</span>
                <el-icon><TrendCharts /></el-icon>
              </div>
            </template>
            <div class="metric-value">
              <span class="industry-name">{{ strongestSector }}</span>
              <div class="metric-info">
                <span class="percentage">{{ strongestPercentage }}%</span>
              </div>
            </div>
          </el-card>
        </el-col>

        <el-col :span="8">
          <el-card class="metric-card">
            <template #header>
              <div class="card-header">
                <span>健康行业数</span>
                <el-icon><PieChart /></el-icon>
              </div>
            </template>
            <div class="metric-value">
              <span class="value">{{ healthySectors }}</span>
              <div class="metric-info">
                <span class="total">/ {{ totalSectors }}</span>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>

      <!-- 图表区域 -->
      <el-row :gutter="20" class="charts-row">
        <el-col :span="16">
          <el-card>
            <template #header>
              <div class="card-header">
                <span>市场广度趋势（近30天）</span>
                <el-button @click="refreshData" :loading="refreshing" size="small" type="primary">
                  刷新数据
                </el-button>
              </div>
            </template>
            <div class="chart-container">
              <v-chart :option="trendChartOption" style="height: 300px;" />
            </div>
          </el-card>
        </el-col>

        <el-col :span="8">
          <el-card>
            <template #header>
              <div class="card-header">
                <span>行业分布</span>
              </div>
            </template>
            <div class="industry-list">
              <div 
                v-for="industry in topIndustries" 
                :key="industry.sector"
                class="industry-item"
              >
                <div class="industry-info">
                  <span class="industry-name">{{ industry.sector }}</span>
                  <span class="industry-percentage">{{ industry.breadth_percentage }}%</span>
                </div>
                <el-progress 
                  :percentage="industry.breadth_percentage" 
                  :color="getProgressColor(industry.breadth_percentage)"
                  :show-text="false"
                  :stroke-width="6"
                />
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>

      <!-- 系统状态 -->
      <el-row>
        <el-col :span="24">
          <el-card class="status-card">
            <template #header>
              <div class="card-header">
                <span>系统状态</span>
                <el-tag :type="systemStatus.success ? 'success' : 'danger'" size="small">
                  {{ systemStatus.success ? '正常' : '异常' }}
                </el-tag>
              </div>
            </template>
            <div class="status-content">
              <div class="status-item">
                <span class="label">总股票数：</span>
                <span class="value">{{ systemStatus.data?.total_stocks || 0 }}</span>
              </div>
              <div class="status-item">
                <span class="label">最新数据日期：</span>
                <span class="value">{{ systemStatus.data?.latest_breadth_date || '无数据' }}</span>
              </div>
              <div class="status-item">
                <span class="label">数据库状态：</span>
                <span class="value">{{ systemStatus.data?.database_status || '未知' }}</span>
              </div>
              <div class="status-item">
                <span class="label">最后更新：</span>
                <span class="value">{{ formatTime(systemStatus.data?.timestamp) }}</span>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>
  </div>
</template>

<script>
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { LineChart } from 'echarts/charts'
import {
  TitleComponent,
  TooltipComponent,
  LegendComponent,
  GridComponent
} from 'echarts/components'
import VChart from 'vue-echarts'
import api from '@/services/api'

use([
  CanvasRenderer,
  LineChart,
  TitleComponent,
  TooltipComponent,
  LegendComponent,
  GridComponent
])

export default {
  name: 'Dashboard',
  components: {
    VChart
  },
  data() {
    return {
      loading: true,
      refreshing: false,
      loadingMessage: '正在初始化系统...',
      loadingProgress: 0,
      showBackendRestartTip: false,
      marketBreadth: 0,
      breadthDate: '',
      breadthTrend: '稳定',
      breadthTrendType: 'info',
      strongestSector: '',
      strongestPercentage: 0,
      healthySectors: 0,
      totalSectors: 0,
      topIndustries: [],
      historyData: [],
      systemStatus: { success: false, data: {} },
      trendChartOption: {}
    }
  },
  async mounted() {
    await this.loadData()
  },
  methods: {
    async loadData() {
      this.loading = true
      this.loadingProgress = 0
      
      try {
        // 第1步：检查系统状态和初始化状态
        this.loadingMessage = '检查系统状态...'
        this.loadingProgress = 5
        
        const statusRes = await api.getSystemStatus()
        this.systemStatus = statusRes
        
        // 检查初始化状态（兼容旧版本）
        this.loadingMessage = '检查初始化状态...'
        this.loadingProgress = 10
        
        let initStatusRes
        try {
          initStatusRes = await api.checkInitializationStatus()
        } catch (error) {
          // 如果新接口不存在，使用系统状态判断
          console.warn('初始化状态接口不可用，使用备用方案:', error.message)
          
          // 显示用户友好的提示信息
          if (error.response && error.response.status === 404) {
            console.info('💡 提示：如需获得更好的初始化进度显示，请重启后端服务以激活新功能')
            this.showBackendRestartTip = true
          }
          
          initStatusRes = {
            success: true,
            data: {
              init_status: statusRes.data.total_stocks === 0 ? 'not_started' : 'completed',
              init_message: statusRes.data.total_stocks === 0 ? '系统尚未初始化' : '系统已初始化',
              progress: statusRes.data.total_stocks === 0 ? 0 : 100,
              stock_count: statusRes.data.total_stocks
            }
          }
        }
        
        if (initStatusRes.success) {
          const initData = initStatusRes.data
          this.loadingMessage = initData.init_message
          this.loadingProgress = Math.max(15, initData.progress * 0.3) // 最多占30%的进度
          
          // 如果系统未初始化，等待后端自动初始化完成
          if (initData.init_status !== 'completed') {
            // 如果是首次初始化且没有触发自动初始化，尝试手动触发
            if (initData.init_status === 'not_started') {
              this.loadingMessage = '正在启动初始化...'
              try {
                // 尝试手动触发初始化（备用方案）
                await api.updateData()
                this.loadingMessage = '初始化已启动，请耐心等待...'
              } catch (error) {
                console.warn('手动触发初始化失败，使用后端自动初始化:', error.message)
                this.loadingMessage = '系统正在自动初始化，请耐心等待...'
              }
            }
            
            // 检查是否是价格数据问题
            if (initData.init_status === 'stocks_loaded' && initData.price_data_sample === '0/10') {
              this.loadingMessage = '检测到价格数据缺失，正在修复...'
              try {
                await api.fixStockPrices(10)
                this.loadingMessage = '价格数据修复已启动，请稍候...'
              } catch (error) {
                console.warn('价格数据修复失败:', error.message)
                this.loadingMessage = '尝试通过完整更新修复数据...'
                try {
                  await api.updateData(true)
                } catch (updateError) {
                  console.error('完整更新也失败:', updateError.message)
                }
              }
            }
            
            await this.waitForInitialization()
          }
        }
        
        // 第2步：获取市场广度概要
        this.loadingMessage = '获取市场广度指标...'
        this.loadingProgress = 40
        
        const summaryRes = await this.loadDataWithRetry(
          () => api.getMarketBreadthSummary(), 
          '市场广度概要',
          2 // 减少重试次数，因为已经有了初始化检查
        )
        
        // 第3步：获取历史数据
        this.loadingMessage = '加载历史数据...'
        this.loadingProgress = 70
        
        const historyRes = await api.getMarketBreadthHistory(30)

        // 第4步：处理数据
        this.loadingMessage = '处理数据...'
        this.loadingProgress = 90

        if (summaryRes && summaryRes.success) {
          this.processSummaryData(summaryRes.data)
        }

        if (historyRes && historyRes.success) {
          this.processHistoryData(historyRes.data.history)
        }
        
        this.loadingMessage = '加载完成'
        this.loadingProgress = 100
        
      } catch (error) {
        console.error('加载数据失败:', error)
        
        // 友好的错误处理
        let errorMessage = '加载数据失败'
        if (error.message.includes('timeout')) {
          errorMessage = '数据加载超时，请检查网络连接或稍后重试'
        } else if (error.message.includes('Network Error')) {
          errorMessage = '网络连接失败，请检查后端服务是否启动'
        } else {
          errorMessage = `加载数据失败: ${error.message}`
        }
        
        this.$message.error(errorMessage)
        
        // 显示重试按钮
        this.showRetryOption()
        
      } finally {
        // 稍微延迟隐藏加载状态
        setTimeout(() => {
          this.loading = false
        }, 500)
      }
    },

    async waitForInitialization() {
      let attempts = 0
      const maxAttempts = 120 // 最多等待20分钟（每10秒检查一次）
      
      while (attempts < maxAttempts) {
        try {
          await this.delay(10000) // 等待10秒
          attempts++
          
          let initStatusRes
          try {
            initStatusRes = await api.checkInitializationStatus()
          } catch (error) {
            // 如果新接口不可用，使用系统状态接口作为备用
            console.warn('初始化状态接口不可用，使用备用方案:', error.message)
            
            // 显示用户友好的提示信息
            if (error.response && error.response.status === 404) {
              console.info('💡 提示：如需获得更好的初始化进度显示，请重启后端服务以激活新功能')
              this.showBackendRestartTip = true
            }
            
            const statusRes = await api.getSystemStatus()
            initStatusRes = {
              success: true,
              data: {
                init_status: statusRes.data.total_stocks > 0 && statusRes.data.latest_breadth_date ? 'completed' : 'in_progress',
                init_message: statusRes.data.total_stocks > 0 ? '数据加载中...' : '正在初始化股票数据...',
                progress: statusRes.data.total_stocks > 0 ? 50 : 20,
                stock_count: statusRes.data.total_stocks
              }
            }
          }
          
          if (initStatusRes.success) {
            const initData = initStatusRes.data
            
            // 更新详细的进度信息
            let detailedMessage = initData.init_message
            if (initData.stock_count > 0) {
              detailedMessage += ` (已处理 ${initData.stock_count} 只股票)`
            }
            if (initData.price_data_sample) {
              detailedMessage += ` [价格数据: ${initData.price_data_sample}]`
            }
            
            this.loadingMessage = detailedMessage
            this.loadingProgress = Math.min(35, 15 + (initData.progress * 0.2)) // 最多到35%
            
            if (initData.init_status === 'completed') {
              this.loadingMessage = '初始化完成，正在加载数据...'
              return // 初始化完成，继续后续流程
            }
            
            // 如果进度停滞且尝试次数较多，给出提示
            if (attempts > 30 && initData.progress <= 30) {
              this.loadingMessage = `${detailedMessage} (${Math.floor(attempts * 10 / 60)}分钟)`
            }
          }
        } catch (error) {
          console.warn('检查初始化状态失败:', error)
          this.loadingMessage = `等待初始化中... (第${attempts}次检查)`
        }
      }
      
      // 如果等待超时，抛出错误
      throw new Error('系统初始化超时，请检查网络连接或重新启动服务')
    },

    async loadDataWithRetry(apiCall, description, maxRetries = 2) {
      let retries = 0
      while (retries < maxRetries) {
        try {
          if (retries > 0) {
            this.loadingMessage = `${description} (尝试 ${retries + 1}/${maxRetries})...`
          }
          return await apiCall()
        } catch (error) {
          retries++
          if (retries >= maxRetries) {
            throw error
          }
          
          this.loadingMessage = `${description} 失败，3秒后重试...`
          await this.delay(3000)
        }
      }
    },

    showRetryOption() {
      this.$confirm('数据加载失败，是否重新尝试？', '加载失败', {
        confirmButtonText: '重试',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(() => {
        this.loadData()
      }).catch(() => {
        // 用户取消，显示基本界面
        this.loading = false
      })
    },

    delay(ms) {
      return new Promise(resolve => setTimeout(resolve, ms))
    },

    processSummaryData(data) {
      const { current_breadth, trend, industry_rankings, summary } = data
      
      this.marketBreadth = current_breadth.market_breadth_value
      this.breadthDate = current_breadth.date
      this.breadthTrend = this.getTrendText(trend)
      this.breadthTrendType = this.getTrendType(trend)
      
      if (industry_rankings && industry_rankings.length > 0) {
        this.strongestSector = industry_rankings[0].sector
        this.strongestPercentage = industry_rankings[0].breadth_percentage
        this.topIndustries = industry_rankings.slice(0, 8) // 显示前8个行业
      }
      
      this.healthySectors = summary.above_50_percent || 0
      this.totalSectors = summary.total_sectors || 0
    },

    processHistoryData(history) {
      this.historyData = history
      this.updateTrendChart()
    },

    updateTrendChart() {
      const dates = this.historyData.map(item => item.date)
      const values = this.historyData.map(item => item.market_breadth_value)

      this.trendChartOption = {
        tooltip: {
          trigger: 'axis',
          formatter: function(params) {
            const point = params[0]
            return `日期: ${point.axisValue}<br/>市场广度: ${point.data}%`
          }
        },
        grid: {
          left: '3%',
          right: '4%',
          bottom: '3%',
          containLabel: true
        },
        xAxis: {
          type: 'category',
          data: dates,
          axisLine: {
            lineStyle: { color: '#E4E7ED' }
          },
          axisLabel: {
            color: '#606266',
            formatter: function(value) {
              return value.slice(5) // 只显示月日
            }
          }
        },
        yAxis: {
          type: 'value',
          axisLine: {
            lineStyle: { color: '#E4E7ED' }
          },
          axisLabel: {
            color: '#606266',
            formatter: '{value}%'
          },
          splitLine: {
            lineStyle: { color: '#F2F6FC' }
          }
        },
        series: [{
          data: values,
          type: 'line',
          smooth: true,
          lineStyle: {
            color: '#667eea',
            width: 3
          },
          itemStyle: {
            color: '#667eea'
          },
          areaStyle: {
            color: {
              type: 'linear',
              x: 0,
              y: 0,
              x2: 0,
              y2: 1,
              colorStops: [{
                offset: 0, color: 'rgba(102, 126, 234, 0.3)'
              }, {
                offset: 1, color: 'rgba(102, 126, 234, 0.1)'
              }]
            }
          }
        }]
      }
    },

    getTrendText(trend) {
      const trendMap = {
        'improving': '上升',
        'declining': '下降',
        'stable': '稳定'
      }
      return trendMap[trend] || '稳定'
    },

    getTrendType(trend) {
      const typeMap = {
        'improving': 'success',
        'declining': 'danger',
        'stable': 'info'
      }
      return typeMap[trend] || 'info'
    },

    getProgressColor(percentage) {
      if (percentage >= 70) return '#67C23A'
      if (percentage >= 50) return '#E6A23C'
      return '#F56C6C'
    },

    async refreshData() {
      this.refreshing = true
      try {
        // 显示更新进度通知
        const loadingInstance = this.$loading({
          lock: true,
          text: '正在触发数据更新任务...',
          background: 'rgba(0, 0, 0, 0.7)'
        })

        const result = await api.updateData(true) // 强制更新
        
        loadingInstance.close()
        
        // 根据返回结果显示不同消息
        if (result.data.task_status === 'already_running') {
          this.$message.info({
            message: '数据更新任务已在运行中，请耐心等待完成！您可以继续使用现有数据。',
            duration: 6000,
            showClose: true
          })
          
          this.$notify({
            title: '重复更新提示',
            message: '检测到数据更新任务正在进行中。为避免重复下载，系统已拒绝新的更新请求。请等待当前任务完成。',
            type: 'warning',
            duration: 8000,
            position: 'bottom-right'
          })
        } else {
          // 显示成功消息
          this.$message.success({
            message: '数据更新任务已启动！正在后台处理120只股票的数据，预计需要2-5分钟完成。',
            duration: 8000,
            showClose: true
          })
          
          // 显示详细进度提示
          this.$notify({
            title: '数据更新进度提示',
            message: '系统正在下载股票价格数据，完成后将自动计算市场广度指标。您可以：\n1. 等待2-5分钟后手动刷新\n2. 观察后端控制台输出进度\n3. 查看浏览器开发者工具了解详情',
            type: 'info',
            duration: 10000,
            position: 'bottom-right'
          })
        }
        
        // 5秒后自动刷新数据
        setTimeout(() => {
          this.loadData()
        }, 5000)
      } catch (error) {
        this.$message.error(`更新数据失败: ${error.message}`)
      } finally {
        this.refreshing = false
      }
    },

    formatTime(timestamp) {
      if (!timestamp) return '未知'
      return new Date(timestamp).toLocaleString('zh-CN')
    }
  }
}
</script>

<style scoped>
.dashboard {
  padding: 0;
}

.page-header {
  text-align: center;
  margin-bottom: 30px;
  color: white;
}

.page-header h2 {
  font-size: 28px;
  font-weight: 700;
  margin-bottom: 8px;
}

.page-header p {
  font-size: 14px;
  opacity: 0.8;
}

.loading-container {
  background: rgba(255, 255, 255, 0.95);
  padding: 40px;
  border-radius: 12px;
  text-align: center;
  max-width: 600px;
  margin: 0 auto;
}

.loading-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 20px;
}

.loading-spinner {
  color: #667eea;
}

.loading-content h3 {
  color: #2c3e50;
  margin: 0;
  font-size: 24px;
}

.loading-message {
  color: #606266;
  font-size: 16px;
  margin: 0;
  min-height: 24px;
}

.loading-tips {
  background: rgba(102, 126, 234, 0.1);
  padding: 20px;
  border-radius: 8px;
  text-align: left;
  max-width: 500px;
}

.loading-tips p {
  margin: 0 0 10px 0;
  color: #2c3e50;
  font-weight: 500;
}

.loading-tips ul {
  margin: 0;
  padding-left: 20px;
}

.loading-tips li {
  color: #606266;
  margin: 8px 0;
  line-height: 1.5;
}

.restart-tip {
  background: rgba(255, 193, 7, 0.1);
  border: 1px solid rgba(255, 193, 7, 0.3);
  border-radius: 6px;
  padding: 15px;
  margin-top: 15px;
}

.restart-tip p {
  margin: 5px 0;
  color: #856404;
  font-size: 13px;
}

.restart-tip code {
  background: rgba(255, 193, 7, 0.2);
  padding: 2px 6px;
  border-radius: 3px;
  font-family: 'Courier New', monospace;
  font-size: 12px;
  font-weight: bold;
}

.el-progress {
  width: 100%;
  max-width: 400px;
}

.dashboard-content {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.metrics-row {
  margin-bottom: 20px;
}

.metric-card {
  text-align: center;
  transition: transform 0.3s ease;
}

.metric-card:hover {
  transform: translateY(-5px);
}

.primary-metric {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.primary-metric .el-card__header {
  background: rgba(255, 255, 255, 0.1);
  border-bottom-color: rgba(255, 255, 255, 0.2);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 600;
}

.metric-value {
  padding: 20px 0;
}

.metric-value .value {
  font-size: 36px;
  font-weight: 700;
  display: block;
  margin-bottom: 5px;
}

.primary-metric .metric-value .value {
  color: white;
}

.industry-name {
  font-size: 18px;
  font-weight: 600;
  color: #2c3e50;
  display: block;
  margin-bottom: 5px;
}

.metric-info {
  font-size: 12px;
  color: #7f8c8d;
}

.primary-metric .metric-info {
  color: rgba(255, 255, 255, 0.8);
}

.percentage {
  color: #67C23A;
  font-weight: 600;
}

.chart-container {
  margin-top: 10px;
}

.industry-list {
  padding: 10px 0;
}

.industry-item {
  margin-bottom: 15px;
}

.industry-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 5px;
}

.industry-info .industry-name {
  font-size: 13px;
  color: #2c3e50;
  font-weight: 500;
}

.industry-info .industry-percentage {
  font-size: 12px;
  font-weight: 600;
  color: #667eea;
}

.status-card {
  margin-top: 10px;
}

.status-content {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 15px;
}

.status-item {
  display: flex;
  align-items: center;
  gap: 5px;
}

.status-item .label {
  font-size: 13px;
  color: #7f8c8d;
  min-width: 80px;
}

.status-item .value {
  font-size: 13px;
  font-weight: 500;
  color: #2c3e50;
}

@media (max-width: 768px) {
  .metrics-row .el-col {
    margin-bottom: 20px;
  }
  
  .charts-row .el-col {
    margin-bottom: 20px;
  }
  
  .metric-value .value {
    font-size: 28px;
  }
  
  .status-content {
    grid-template-columns: 1fr;
  }
}
</style>