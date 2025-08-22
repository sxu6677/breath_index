import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 120000, // 增加到2分钟
  headers: {
    'Content-Type': 'application/json'
  }
})

// 请求拦截器
api.interceptors.request.use(
  config => {
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

// 响应拦截器
api.interceptors.response.use(
  response => {
    return response.data
  },
  error => {
    const message = error.response?.data?.detail || error.message || '请求失败'
    return Promise.reject(new Error(message))
  }
)

export default {
  // 获取当前市场广度
  getMarketBreadth() {
    return api.get('/market-breadth')
  },

  // 获取市场广度概要信息（可能需要长时间初始化）
  getMarketBreadthSummary() {
    return api.get('/market-breadth/summary', {
      timeout: 300000 // 5分钟超时，用于首次初始化
    })
  },

  // 获取历史市场广度数据
  getMarketBreadthHistory(days = 30) {
    return api.get('/market-breadth/history', { 
      params: { days },
      timeout: 180000 // 3分钟超时
    })
  },

  // 获取行业列表
  getIndustries() {
    return api.get('/industries')
  },

  // 获取行业广度排名
  getIndustryRankings(date = null) {
    const params = date ? { date } : {}
    return api.get('/industries/rankings', { params })
  },

  // 获取特定行业的广度
  getIndustryBreadth(industry, date = null) {
    const params = date ? { date } : {}
    return api.get(`/industries/${encodeURIComponent(industry)}/breadth`, { params })
  },

  // 获取股票列表
  getStocks() {
    return api.get('/stocks')
  },

  // 获取特定股票信息
  getStockInfo(symbol) {
    return api.get(`/stocks/${symbol}`)
  },

  // 更新数据（长时间操作）
  // 紧急修复股票价格数据
  fixStockPrices(limit = 10) {
    return api.post('/data/fix-prices', {}, {
      params: { limit },
      timeout: 300000 // 5分钟超时
    })
  },

  updateData(force = false) {
    return api.post('/data/update', {}, { 
      params: { force },
      timeout: 600000 // 10分钟超时，用于数据更新
    })
  },

  // 获取系统状态
  getSystemStatus() {
    return api.get('/system/status')
  },

  // 检查初始化状态（新增）
  checkInitializationStatus() {
    return api.get('/system/init-status')
  }
}