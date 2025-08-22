<template>
  <div class="history-view">
    <!-- 页面标题 -->
    <div class="page-header">
      <h2>历史趋势分析</h2>
      <p>查看市场广度的历史变化趋势</p>
    </div>

    <!-- 时间范围选择 -->
    <el-card class="control-card">
      <template #header>
        <div class="card-header">
          <span>时间范围设置</span>
        </div>
      </template>
      <div class="controls">
        <el-radio-group v-model="selectedPeriod" @change="onPeriodChange">
          <el-radio-button label="7">7天</el-radio-button>
          <el-radio-button label="30">30天</el-radio-button>
          <el-radio-button label="90">90天</el-radio-button>
          <el-radio-button label="180">180天</el-radio-button>
          <el-radio-button label="365">1年</el-radio-button>
        </el-radio-group>
        <el-button 
          @click="refreshData" 
          :loading="loading" 
          type="primary" 
          size="small"
        >
          刷新数据
        </el-button>
      </div>
    </el-card>

    <!-- 加载状态 -->
    <div v-if="loading" class="loading-container">
      <el-skeleton :rows="8" animated />
    </div>

    <!-- 主要内容 -->
    <div v-else class="history-content">
      <!-- 统计概览 -->
      <el-row :gutter="20" class="stats-row">
        <el-col :span="6">
          <el-card class="stat-card">
            <div class="stat-content">
              <div class="stat-value">{{ statisticsSummary.average }}%</div>
              <div class="stat-label">平均广度</div>
            </div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card class="stat-card">
            <div class="stat-content">
              <div class="stat-value">{{ statisticsSummary.highest }}%</div>
              <div class="stat-label">最高广度</div>
            </div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card class="stat-card">
            <div class="stat-content">
              <div class="stat-value">{{ statisticsSummary.lowest }}%</div>
              <div class="stat-label">最低广度</div>
            </div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card class="stat-card">
            <div class="stat-content">
              <div class="stat-value">{{ statisticsSummary.volatility }}%</div>
              <div class="stat-label">波动率</div>
            </div>
          </el-card>
        </el-col>
      </el-row>

      <!-- 历史趋势图表 -->
      <el-card class="chart-card">
        <template #header>
          <div class="card-header">
            <span>市场广度历史趋势</span>
            <div class="chart-controls">
              <el-switch
                v-model="showMovingAverage"
                @change="updateChart"
                active-text="显示均线"
                inactive-text="隐藏均线"
              />
            </div>
          </div>
        </template>
        <div class="chart-container">
          <v-chart :option="chartOption" style="height: 400px;" />
        </div>
      </el-card>

      <!-- 趋势分析 -->
      <el-row :gutter="20" class="analysis-row">
        <el-col :span="12">
          <el-card>
            <template #header>
              <div class="card-header">
                <span>趋势分析</span>
                <el-icon><TrendCharts /></el-icon>
              </div>
            </template>
            <div class="analysis-content">
              <div class="analysis-item">
                <span class="label">当前趋势：</span>
                <el-tag :type="trendAnalysis.current.type" size="small">
                  {{ trendAnalysis.current.text }}
                </el-tag>
              </div>
              <div class="analysis-item">
                <span class="label">短期趋势（7天）：</span>
                <el-tag :type="trendAnalysis.shortTerm.type" size="small">
                  {{ trendAnalysis.shortTerm.text }}
                </el-tag>
              </div>
              <div class="analysis-item">
                <span class="label">中期趋势（30天）：</span>
                <el-tag :type="trendAnalysis.mediumTerm.type" size="small">
                  {{ trendAnalysis.mediumTerm.text }}
                </el-tag>
              </div>
              <div class="analysis-item">
                <span class="label">长期趋势（90天）：</span>
                <el-tag :type="trendAnalysis.longTerm.type" size="small">
                  {{ trendAnalysis.longTerm.text }}
                </el-tag>
              </div>
            </div>
          </el-card>
        </el-col>

        <el-col :span="12">
          <el-card>
            <template #header>
              <div class="card-header">
                <span>关键水平</span>
                <el-icon><DataLine /></el-icon>
              </div>
            </template>
            <div class="levels-content">
              <div class="level-item">
                <span class="level-label">强势区间：</span>
                <span class="level-value strong">≥ 70%</span>
              </div>
              <div class="level-item">
                <span class="level-label">中性区间：</span>
                <span class="level-value neutral">50% - 70%</span>
              </div>
              <div class="level-item">
                <span class="level-label">弱势区间：</span>
                <span class="level-value weak">< 50%</span>
              </div>
              <div class="level-item">
                <span class="level-label">当前位置：</span>
                <span class="level-value" :class="getCurrentLevelClass()">
                  {{ getCurrentLevel() }}
                </span>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>

      <!-- 数据表格 -->
      <el-card class="table-card">
        <template #header>
          <div class="card-header">
            <span>历史数据详情</span>
            <el-button @click="exportData" size="small" type="primary" plain>
              导出数据
            </el-button>
          </div>
        </template>
        <el-table :data="historyData" stripe style="width: 100%" max-height="300">
          <el-table-column prop="date" label="日期" width="120" />
          <el-table-column prop="market_breadth_value" label="市场广度" width="120">
            <template #default="scope">
              <span :class="getValueClass(scope.row.market_breadth_value)">
                {{ scope.row.market_breadth_value }}%
              </span>
            </template>
          </el-table-column>
          <el-table-column label="趋势" width="80">
            <template #default="scope">
              <el-icon v-if="getTrendIcon(scope.$index)" :class="getTrendIconClass(scope.$index)">
                <component :is="getTrendIcon(scope.$index)" />
              </el-icon>
            </template>
          </el-table-column>
          <el-table-column label="水平" width="100">
            <template #default="scope">
              <el-tag :type="getLevelType(scope.row.market_breadth_value)" size="small">
                {{ getLevelText(scope.row.market_breadth_value) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="created_at" label="计算时间" min-width="180">
            <template #default="scope">
              {{ formatTime(scope.row.created_at) }}
            </template>
          </el-table-column>
        </el-table>
      </el-card>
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
  GridComponent,
  MarkLineComponent
} from 'echarts/components'
import VChart from 'vue-echarts'
import api from '@/services/api'

use([
  CanvasRenderer,
  LineChart,
  TitleComponent,
  TooltipComponent,
  LegendComponent,
  GridComponent,
  MarkLineComponent
])

export default {
  name: 'HistoryView',
  components: {
    VChart
  },
  data() {
    return {
      loading: true,
      selectedPeriod: '30',
      showMovingAverage: true,
      historyData: [],
      chartOption: {},
      statisticsSummary: {
        average: 0,
        highest: 0,
        lowest: 0,
        volatility: 0
      },
      trendAnalysis: {
        current: { text: '稳定', type: 'info' },
        shortTerm: { text: '稳定', type: 'info' },
        mediumTerm: { text: '稳定', type: 'info' },
        longTerm: { text: '稳定', type: 'info' }
      }
    }
  },
  async mounted() {
    await this.loadData()
  },
  methods: {
    async loadData() {
      this.loading = true
      try {
        const response = await api.getMarketBreadthHistory(parseInt(this.selectedPeriod))
        if (response.success) {
          this.historyData = response.data.history.reverse() // 按时间倒序显示
          this.calculateStatistics()
          this.analyzeTrends()
          this.updateChart()
        }
      } catch (error) {
        this.$message.error(`加载历史数据失败: ${error.message}`)
      } finally {
        this.loading = false
      }
    },

    async onPeriodChange() {
      await this.loadData()
    },

    async refreshData() {
      await this.loadData()
      this.$message.success('数据已刷新')
    },

    calculateStatistics() {
      if (this.historyData.length === 0) return

      const values = this.historyData.map(item => item.market_breadth_value)
      const sum = values.reduce((a, b) => a + b, 0)
      
      this.statisticsSummary = {
        average: Math.round(sum / values.length * 100) / 100,
        highest: Math.max(...values),
        lowest: Math.min(...values),
        volatility: Math.round(this.calculateVolatility(values) * 100) / 100
      }
    },

    calculateVolatility(values) {
      if (values.length < 2) return 0
      const mean = values.reduce((a, b) => a + b, 0) / values.length
      const variance = values.reduce((sum, value) => sum + Math.pow(value - mean, 2), 0) / values.length
      return Math.sqrt(variance)
    },

    analyzeTrends() {
      if (this.historyData.length < 7) return

      const values = this.historyData.map(item => item.market_breadth_value)
      const currentValue = values[values.length - 1]
      
      // 分析不同时间段的趋势
      this.trendAnalysis = {
        current: this.getTrendForPeriod(values, 1),
        shortTerm: this.getTrendForPeriod(values, 7),
        mediumTerm: this.getTrendForPeriod(values, Math.min(30, values.length)),
        longTerm: this.getTrendForPeriod(values, Math.min(90, values.length))
      }
    },

    getTrendForPeriod(values, days) {
      if (values.length < days + 1) return { text: '数据不足', type: 'info' }
      
      const recent = values.slice(-days)
      const older = values.slice(-days * 2, -days)
      
      if (older.length === 0) return { text: '稳定', type: 'info' }
      
      const recentAvg = recent.reduce((a, b) => a + b, 0) / recent.length
      const olderAvg = older.reduce((a, b) => a + b, 0) / older.length
      
      const change = recentAvg - olderAvg
      
      if (change > 5) return { text: '上升', type: 'success' }
      if (change < -5) return { text: '下降', type: 'danger' }
      return { text: '稳定', type: 'info' }
    },

    updateChart() {
      const dates = this.historyData.map(item => item.date)
      const values = this.historyData.map(item => item.market_breadth_value)
      
      const series = [{
        name: '市场广度',
        data: values,
        type: 'line',
        smooth: true,
        lineStyle: {
          color: '#667eea',
          width: 2
        },
        itemStyle: {
          color: '#667eea'
        },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0, y: 0, x2: 0, y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(102, 126, 234, 0.3)' },
              { offset: 1, color: 'rgba(102, 126, 234, 0.1)' }
            ]
          }
        }
      }]

      // 添加移动平均线
      if (this.showMovingAverage && values.length > 5) {
        const ma5 = this.calculateMovingAverage(values, 5)
        const ma10 = this.calculateMovingAverage(values, 10)
        
        series.push({
          name: '5日均线',
          data: ma5,
          type: 'line',
          smooth: true,
          lineStyle: { color: '#E6A23C', width: 1 },
          itemStyle: { color: '#E6A23C' },
          symbol: 'none'
        })
        
        if (values.length > 10) {
          series.push({
            name: '10日均线',
            data: ma10,
            type: 'line',
            smooth: true,
            lineStyle: { color: '#F56C6C', width: 1 },
            itemStyle: { color: '#F56C6C' },
            symbol: 'none'
          })
        }
      }

      this.chartOption = {
        tooltip: {
          trigger: 'axis',
          formatter: function(params) {
            let result = `日期: ${params[0].axisValue}<br/>`
            params.forEach(param => {
              result += `${param.seriesName}: ${param.data}%<br/>`
            })
            return result
          }
        },
        legend: {
          data: series.map(s => s.name),
          bottom: 0
        },
        grid: {
          left: '3%',
          right: '4%',
          bottom: '10%',
          containLabel: true
        },
        xAxis: {
          type: 'category',
          data: dates,
          axisLine: { lineStyle: { color: '#E4E7ED' } },
          axisLabel: {
            color: '#606266',
            formatter: function(value) {
              return value.slice(5)
            }
          }
        },
        yAxis: {
          type: 'value',
          axisLine: { lineStyle: { color: '#E4E7ED' } },
          axisLabel: {
            color: '#606266',
            formatter: '{value}%'
          },
          splitLine: { lineStyle: { color: '#F2F6FC' } }
        },
        markLine: {
          data: [
            { yAxis: 50, name: '中性线', lineStyle: { color: '#909399', type: 'dashed' } },
            { yAxis: 70, name: '强势线', lineStyle: { color: '#67C23A', type: 'dashed' } }
          ]
        },
        series
      }
    },

    calculateMovingAverage(data, period) {
      const result = []
      for (let i = 0; i < data.length; i++) {
        if (i < period - 1) {
          result.push(null)
        } else {
          const sum = data.slice(i - period + 1, i + 1).reduce((a, b) => a + b, 0)
          result.push(Math.round(sum / period * 100) / 100)
        }
      }
      return result
    },

    getCurrentLevel() {
      if (this.historyData.length === 0) return '无数据'
      const currentValue = this.historyData[this.historyData.length - 1].market_breadth_value
      return this.getLevelText(currentValue)
    },

    getCurrentLevelClass() {
      if (this.historyData.length === 0) return ''
      const currentValue = this.historyData[this.historyData.length - 1].market_breadth_value
      if (currentValue >= 70) return 'strong'
      if (currentValue >= 50) return 'neutral'
      return 'weak'
    },

    getLevelText(value) {
      if (value >= 70) return '强势'
      if (value >= 50) return '中性'
      return '弱势'
    },

    getLevelType(value) {
      if (value >= 70) return 'success'
      if (value >= 50) return 'warning'
      return 'danger'
    },

    getValueClass(value) {
      if (value >= 70) return 'value-strong'
      if (value >= 50) return 'value-neutral'
      return 'value-weak'
    },

    getTrendIcon(index) {
      if (index === 0) return null
      const current = this.historyData[index].market_breadth_value
      const previous = this.historyData[index - 1].market_breadth_value
      const diff = current - previous
      
      if (diff > 1) return 'ArrowUp'
      if (diff < -1) return 'ArrowDown'
      return 'Minus'
    },

    getTrendIconClass(index) {
      if (index === 0) return ''
      const current = this.historyData[index].market_breadth_value
      const previous = this.historyData[index - 1].market_breadth_value
      const diff = current - previous
      
      if (diff > 1) return 'trend-up'
      if (diff < -1) return 'trend-down'
      return 'trend-stable'
    },

    exportData() {
      const csvContent = [
        ['日期', '市场广度', '计算时间'].join(','),
        ...this.historyData.map(item => [
          item.date,
          item.market_breadth_value,
          this.formatTime(item.created_at)
        ].join(','))
      ].join('\n')
      
      const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' })
      const link = document.createElement('a')
      const url = URL.createObjectURL(blob)
      link.setAttribute('href', url)
      link.setAttribute('download', `market_breadth_history_${this.selectedPeriod}days.csv`)
      link.style.visibility = 'hidden'
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      
      this.$message.success('数据导出成功')
    },

    formatTime(timestamp) {
      if (!timestamp) return '未知'
      return new Date(timestamp).toLocaleString('zh-CN')
    }
  }
}
</script>

<style scoped>
.history-view {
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
  padding: 30px;
  border-radius: 12px;
}

.history-content {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.control-card {
  margin-bottom: 20px;
}

.controls {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 15px;
}

.stats-row {
  margin-bottom: 20px;
}

.stat-card {
  text-align: center;
  transition: transform 0.3s ease;
}

.stat-card:hover {
  transform: translateY(-3px);
}

.stat-content {
  padding: 15px 0;
}

.stat-value {
  font-size: 24px;
  font-weight: 700;
  color: #667eea;
  margin-bottom: 5px;
}

.stat-label {
  font-size: 12px;
  color: #7f8c8d;
}

.chart-card {
  margin-bottom: 20px;
}

.chart-controls {
  display: flex;
  gap: 10px;
  align-items: center;
}

.chart-container {
  margin-top: 15px;
}

.analysis-row, .levels-row {
  margin-bottom: 20px;
}

.analysis-content, .levels-content {
  padding: 10px 0;
}

.analysis-item, .level-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
  padding: 8px 0;
  border-bottom: 1px solid #f0f2f5;
}

.analysis-item:last-child, .level-item:last-child {
  border-bottom: none;
  margin-bottom: 0;
}

.label, .level-label {
  font-size: 13px;
  color: #606266;
  font-weight: 500;
}

.level-value {
  font-weight: 600;
  font-size: 13px;
}

.level-value.strong {
  color: #67C23A;
}

.level-value.neutral {
  color: #E6A23C;
}

.level-value.weak {
  color: #F56C6C;
}

.table-card {
  margin-top: 20px;
}

.value-strong {
  color: #67C23A;
  font-weight: 600;
}

.value-neutral {
  color: #E6A23C;
  font-weight: 600;
}

.value-weak {
  color: #F56C6C;
  font-weight: 600;
}

.trend-up {
  color: #67C23A;
}

.trend-down {
  color: #F56C6C;
}

.trend-stable {
  color: #909399;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 600;
}

@media (max-width: 768px) {
  .stats-row .el-col {
    margin-bottom: 15px;
  }
  
  .analysis-row .el-col {
    margin-bottom: 15px;
  }
  
  .controls {
    flex-direction: column;
    align-items: stretch;
  }
  
  .stat-value {
    font-size: 20px;
  }
}
</style>