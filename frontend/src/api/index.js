import axios from 'axios'
import { ElMessage } from 'element-plus'

// 获取 API 地址 - 优先使用用户配置的地址
function getApiBaseURL() {
  // 1. 检查 localStorage 中用户配置的地址
  const savedUrl = localStorage.getItem('api_base_url')
  if (savedUrl) return savedUrl

  // 2. 检查环境变量
  const envUrl = import.meta.env.VITE_API_URL
  if (envUrl) return envUrl

  // 3. 开发环境使用 localhost
  const currentHost = window.location.hostname
  if (currentHost === 'localhost' || currentHost === '127.0.0.1') {
    return 'http://localhost:8000/api'
  }
  // 生产环境使用当前主机
  return `http://${currentHost}:8000/api`
}

export function setApiBaseURL(url) {
  localStorage.setItem('api_base_url', url)
  window.location.reload()
}

export function getSavedApiURL() {
  return localStorage.getItem('api_base_url') || ''
}

const api = axios.create({
  baseURL: getApiBaseURL(),
  timeout: 30000
})

api.interceptors.request.use(config => {
  const token = localStorage.getItem('access_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  response => response,
  error => {
    console.log('API Error:', error.response?.status, error.config?.url)
    if (error.response?.status === 401) {
      console.log('401 Error - removing token and redirecting')
      localStorage.removeItem('access_token')
      localStorage.removeItem('user_id')
      window.location.href = '/login'
    }
    // 不显示网络错误的 toast，避免刷屏
    if (error.code === 'ERR_NETWORK' || error.message.includes('Network Error')) {
      console.log('Network error - server may be unreachable')
      return Promise.reject(error)
    }
    const message = error.response?.data?.detail || error.message || '请求失败'
    ElMessage.error(message)
    return Promise.reject(error)
  }
)

export default api
