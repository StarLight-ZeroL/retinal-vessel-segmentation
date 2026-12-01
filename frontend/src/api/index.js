import axios from 'axios'
import { ElMessage } from 'element-plus'

const api = axios.create({
  baseURL: 'http://localhost:5000/api',
  timeout: 30000
})

// 延迟获取 userStore，避免循环引用
const getUserStore = () => {
  const { useUserStore } = require('../stores/user')
  return useUserStore()
}

api.interceptors.request.use(
  (config) => {
    try {
      const userStore = getUserStore()
      if (userStore.token) {
        config.headers.Authorization = `Bearer ${userStore.token}`
      }
    } catch (e) {
      // 如果 store 还没初始化，跳过
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

api.interceptors.response.use(
  (response) => {
    return response.data
  },
  (error) => {
    const message = error.response?.data?.message || '请求失败'
    ElMessage.error(message)
    if (error.response?.status === 401) {
      try {
        const userStore = getUserStore()
        userStore.logout()
        window.location.href = '/login'
      } catch (e) {
        window.location.href = '/login'
      }
    }
    return Promise.reject(error)
  }
)

// 认证相关
export const register = (data) => api.post('/register', data)
export const login = (data) => api.post('/login', data)
export const getProfile = () => api.get('/profile')
export const updateProfile = (data) => api.put('/profile', data)

// 预测相关
export const predict = (data) => api.post('/predict', data, {
  headers: { 'Content-Type': 'multipart/form-data' }
})
export const predictBatch = (data) => api.post('/predict_batch', data, {
  headers: { 'Content-Type': 'multipart/form-data' }
})

// 管理员相关
export const getAdminUsers = () => api.get('/admin/users')
export const addAdminUser = (data) => api.post('/admin/users', data)
export const updateAdminUser = (id, data) => api.put(`/admin/users/${id}`, data)
export const deleteAdminUser = (id) => api.delete(`/admin/users/${id}`)

// 历史记录
export const getHistory = (params) => api.get('/history', { params })
export const deleteRecord = (id) => api.delete(`/record/${id}`)

export default api