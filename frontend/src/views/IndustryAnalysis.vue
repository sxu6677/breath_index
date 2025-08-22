<template>
  <div class="industry-analysis">
    <!-- 页面标题 -->
    <div class="page-header">
      <h2>行业广度分析</h2>
      <p>深入分析各行业内部强弱分布</p>
    </div>

    <div v-if="loading" class="loading-container">
      <el-skeleton :rows="8" animated />
    </div>

    <div v-else class="analysis-content">
      <!-- 控制面板 -->
      <el-card class="control-panel">
        <el-row :gutter="20" align="middle">
          <el-col :span="6">
            <el-date-picker
              v-model="selectedDate"
              type="date"
              placeholder="选择日期"
              format="YYYY-MM-DD"
              value-format="YYYY-MM-DD"
              @change="onDateChange"
              style="width: 100%"
            />
          </el-col>
          <el-col :span="6">
            <el-select
              v-model="sortBy"
              placeholder="排序方式"
              @change="onSortChange"
              style="width: 100%"
            >
              <el-option label="广度百分比" value="breadth_percentage" />
              <el-option label="行业名称" value="sector" />
              <el-option label="股票数量" value="total_stocks" />
            </el-select>
          </el-col>
          <el-col :span="6">
            <el-select
              v-model="filterType"
              placeholder="筛选条件"
              @change="onFilterChange"
              style="width: 100%"
            >
              <el-option label="全部行业" value="all" />
              <el-option label="健康行业(>50%)" value="healthy" />
              <el-option label="弱势行业(<50%)" value="weak" />
            </el-select>
          </el-col>
          <el-col :span="6">
            <el-button @click="refreshData" :loading="refreshing" type="primary" style="width: 100%">
              刷新数据
            </el-button>
          </el-col>
        </el-row>
      </el-card>

      <!-- 概览统计 -->
      <el-row :gutter="20" class="overview-stats">
        <el-col :span="6">
          <el-card class="stat-card healthy">
            <div class="stat-content">
              <div class="stat-value">{{ healthyCount }}</div>
              <div class="stat-label">健康行业</div>
              <div class="stat-desc">>50% 广度</div>
            </div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card class="stat-card average">
            <div class="stat-content">
              <div class="stat-value">{{ averageBreadth }}%</div>
              <div class="stat-label">平均广度</div>
              <div class="stat-desc">所有行业</div>
            </div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card class="stat-card strongest">
            <div class="stat-content">
              <div class="stat-value">{{ strongestBreadth }}%</div>
              <div class="stat-label">最强广度</div>
              <div class="stat-desc">{{ strongestSector }}</div>
            </div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card class="stat-card weakest">
            <div class="stat-content">
              <div class="stat-value">{{ weakestBreadth }}%</div>
              <div class="stat-label">最弱广度</div>
              <div class="stat-desc">{{ weakestSector }}</div>
            </div>
          </el-card>
        </el-col>
      </el-row>

      <!-- 图表展示 -->
      <el-row :gutter="20" class="charts-section">
        <el-col :span="12">
          <el-card>
            <template #header>
              <div class="card-header">
                <span>行业广度分布图</span>
              </div>
            </template>
            <div class="chart-container">
              <v-chart :option="barChartOption" style="height: 400px;" />
            </div>
          </el-card>
        </el-col>
        <el-col :span="12">
          <el-card>
            <template #header>
              <div class="card-header">
                <span>行业广度饼图</span>
              </div>
            </template>
            <div class="chart-container">
              <v-chart :option="pieChartOption" style="height: 400px;" />
            </div>
          </el-card>
        </el-col>
      </el-row>

      <!-- 详细数据表格 -->
      <el-card class="data-table">
        <template #header>
          <div class="card-header">
            <span>行业详细数据</span>
            <span class="data-date">数据日期: {{ selectedDate || currentDate }}</span>
          </div>
        </template>
        <el-table :data="filteredRankings" stripe style="width: 100%">
          <el-table-column prop="rank" label="排名" width="60" align="center">
            <template #default="scope">
              <el-tag 
                :type="getRankTagType(scope.row.rank)" 
                size="small"
                effect="plain"
              >
                {{ scope.row.rank }}
              </el-tag>
            </template>
          </el-table-column>
          
          <el-table-column prop="sector" label="行业" min-width="150">
            <template #default="scope">
              <div class="sector-cell">
                <span class="sector-name">{{ scope.row.sector }}</span>
              </div>
            </template>
          </el-table-column>
          
          <el-table-column prop="breadth_percentage" label="广度百分比" width="120" align="center">
            <template #default="scope">
              <div class="percentage-cell">
                <span :class="getPercentageClass(scope.row.breadth_percentage)">
                  {{ scope.row.breadth_percentage }}%
                </span>
              </div>
            </template>
          </el-table-column>
          
          <el-table-column label="进度条" width="150">
            <template #default="scope">
              <el-progress 
                :percentage="scope.row.breadth_percentage" 
                :color="getProgressColor(scope.row.breadth_percentage)"
                :show-text="false"
                :stroke-width="12"
              />
            </template>
          </el-table-column>
          
          <el-table-column prop="stocks_above_sma" label="强势股票" width="100" align="center">
            <template #default="scope">
              <span class="stocks-count">{{ scope.row.stocks_above_sma }}</span>
            </template>
          </el-table-column>
          
          <el-table-column prop="total_stocks" label="总股票数" width="100" align="center">
            <template #default="scope">
              <span class="stocks-count">{{ scope.row.total_stocks }}</span>
            </template>
          </el-table-column>
          
          <el-table-column label="比例" width="120" align="center">
            <template #default="scope">
              <span class="ratio-text">
                {{ scope.row.stocks_above_sma }} / {{ scope.row.total_stocks }}
              </span>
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
import { BarChart, PieChart } from 'echarts/charts'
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
  BarChart,
  PieChart,
  TitleComponent,
  TooltipComponent,
  LegendComponent,
  GridComponent
])

export default {
  name: 'IndustryAnalysis',
  components: {
    VChart
  },
  data() {
    return {
      loading: true,
      refreshing: false,
      selectedDate: '',
      currentDate: '',
      sortBy: 'breadth_percentage',
      filterType: 'all',
      rankings: [],
      barChartOption: {},
      pieChartOption: {}
    }
  },
  computed: {
    filteredRankings() {
      let filtered = [...this.rankings]
      
      // 应用筛选条件
      if (this.filterType === 'healthy') {
        filtered = filtered.filter(item => item.breadth_percentage > 50)
      } else if (this.filterType === 'weak') {
        filtered = filtered.filter(item => item.breadth_percentage <= 50)
      }
      
      // 应用排序
      filtered.sort((a, b) => {
        if (this.sortBy === 'breadth_percentage') {
          return b.breadth_percentage - a.breadth_percentage
        } else if (this.sortBy === 'sector') {
          return a.sector.localeCompare(b.sector)
        } else if (this.sortBy === 'total_stocks') {
          return b.total_stocks - a.total_stocks
        }
        return 0
      })
      
      // 重新分配排名
      filtered.forEach((item, index) => {
        item.rank = index + 1
      })
      
      return filtered
    },
    
    healthyCount() {
      return this.rankings.filter(item => item.breadth_percentage > 50).length
    },
    
    averageBreadth() {
      if (this.rankings.length === 0) return 0
      const sum = this.rankings.reduce((acc, item) => acc + item.breadth_percentage, 0)
      return Math.round(sum / this.rankings.length * 100) / 100
    },
    
    strongestBreadth() {
      if (this.rankings.length === 0) return 0
      return Math.max(...this.rankings.map(item => item.breadth_percentage))
    },
    
    strongestSector() {
      if (this.rankings.length === 0) return ''
      const strongest = this.rankings.reduce((prev, current) => 
        prev.breadth_percentage > current.breadth_percentage ? prev : current
      )
      return strongest.sector
    },
    
    weakestBreadth() {
      if (this.rankings.length === 0) return 0
      return Math.min(...this.rankings.map(item => item.breadth_percentage))
    },
    
    weakestSector() {
      if (this.rankings.length === 0) return ''
      const weakest = this.rankings.reduce((prev, current) => 
        prev.breadth_percentage < current.breadth_percentage ? prev : current
      )
      return weakest.sector
    }
  },
  async mounted() {
    this.currentDate = new Date().toISOString().split('T')[0]
    this.selectedDate = this.currentDate
    await this.loadData()
  },
  methods: {
    async loadData() {
      this.loading = true
      try {
        const response = await api.getIndustryRankings(this.selectedDate)
        if (response.success) {
          this.rankings = response.data.rankings
          this.updateCharts()
        }
      } catch (error) {
        this.$message.error(`加载数据失败: ${error.message}`)
      } finally {
        this.loading = false
      }
    },
    
    updateCharts() {
      this.updateBarChart()
      this.updatePieChart()
    },
    
    updateBarChart() {
      const sectors = this.rankings.map(item => item.sector)
      const values = this.rankings.map(item => item.breadth_percentage)
      
      this.barChartOption = {
        tooltip: {
          trigger: 'axis',
          axisPointer: {
            type: 'shadow'
          },
          formatter: function(params) {
            const point = params[0]
            return `${point.name}<br/>广度: ${point.data}%`
          }
        },
        grid: {
          left: '3%',
          right: '4%',
          bottom: '15%',
          containLabel: true
        },
        xAxis: {
          type: 'category',
          data: sectors,
          axisLabel: {
            interval: 0,
            rotate: 45,
            fontSize: 10
          }
        },
        yAxis: {
          type: 'value',
          axisLabel: {
            formatter: '{value}%'
          }
        },
        series: [{
          data: values.map((value, index) => ({
            value: value,
            itemStyle: {
              color: this.getBarColor(value)
            }
          })),
          type: 'bar',
          barWidth: '60%'
        }]
      }
    },
    
    updatePieChart() {
      const healthyCount = this.rankings.filter(item => item.breadth_percentage > 50).length
      const weakCount = this.rankings.length - healthyCount
      
      this.pieChartOption = {
        tooltip: {
          trigger: 'item',
          formatter: '{a} <br/>{b}: {c} ({d}%)'
        },
        legend: {
          orient: 'vertical',
          left: 'left'
        },
        series: [{
          name: '行业分布',
          type: 'pie',
          radius: '50%',
          data: [
            { value: healthyCount, name: '健康行业(>50%)', itemStyle: { color: '#67C23A' } },
            { value: weakCount, name: '弱势行业(≤50%)', itemStyle: { color: '#F56C6C' } }
          ],
          emphasis: {
            itemStyle: {
              shadowBlur: 10,
              shadowOffsetX: 0,
              shadowColor: 'rgba(0, 0, 0, 0.5)'
            }
          }
        }]
      }
    },
    
    getBarColor(value) {
      if (value >= 70) return '#67C23A'
      if (value >= 50) return '#E6A23C'
      if (value >= 30) return '#F56C6C'
      return '#909399'
    },
    
    getProgressColor(percentage) {
      if (percentage >= 70) return '#67C23A'
      if (percentage >= 50) return '#E6A23C'
      return '#F56C6C'
    },
    
    getPercentageClass(percentage) {
      if (percentage >= 70) return 'percentage-high'
      if (percentage >= 50) return 'percentage-medium'
      return 'percentage-low'
    },
    
    getRankTagType(rank) {
      if (rank <= 3) return 'success'
      if (rank <= 6) return 'warning'
      return 'info'
    },
    
    async onDateChange() {
      if (this.selectedDate) {
        await this.loadData()
      }
    },
    
    onSortChange() {
      // 触发计算属性重新计算
    },
    
    onFilterChange() {
      // 触发计算属性重新计算
    },
    
    async refreshData() {
      this.refreshing = true
      try {
        await api.updateData()
        this.$message.success('数据更新任务已启动')
        setTimeout(() => {
          this.loadData()
        }, 3000)
      } catch (error) {
        this.$message.error(`更新数据失败: ${error.message}`)
      } finally {
        this.refreshing = false
      }
    }
  }
}
</script>

<style scoped>
.industry-analysis {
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

.analysis-content {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.control-panel {
  margin-bottom: 20px;
}

.overview-stats {
  margin-bottom: 20px;
}

.stat-card {
  text-align: center;
  transition: transform 0.3s ease;
}

.stat-card:hover {
  transform: translateY(-3px);
}

.stat-card.healthy {
  border-left: 4px solid #67C23A;
}

.stat-card.average {
  border-left: 4px solid #409EFF;
}

.stat-card.strongest {
  border-left: 4px solid #E6A23C;
}

.stat-card.weakest {
  border-left: 4px solid #F56C6C;
}

.stat-content {
  padding: 15px 0;
}

.stat-value {
  font-size: 24px;
  font-weight: 700;
  color: #2c3e50;
  margin-bottom: 5px;
}

.stat-label {
  font-size: 14px;
  color: #606266;
  margin-bottom: 3px;
}

.stat-desc {
  font-size: 12px;
  color: #909399;
}

.charts-section {
  margin-bottom: 20px;
}

.chart-container {
  margin-top: 10px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 600;
}

.data-date {
  font-size: 12px;
  color: #909399;
}

.sector-cell {
  display: flex;
  align-items: center;
}

.sector-name {
  font-weight: 500;
  color: #2c3e50;
}

.percentage-cell {
  text-align: center;
}

.percentage-high {
  color: #67C23A;
  font-weight: 600;
}

.percentage-medium {
  color: #E6A23C;
  font-weight: 600;
}

.percentage-low {
  color: #F56C6C;
  font-weight: 600;
}

.stocks-count {
  font-weight: 500;
  color: #606266;
}

.ratio-text {
  font-size: 12px;
  color: #909399;
}

@media (max-width: 768px) {
  .overview-stats .el-col {
    margin-bottom: 15px;
  }
  
  .charts-section .el-col {
    margin-bottom: 20px;
  }
  
  .stat-value {
    font-size: 20px;
  }
}
</style>