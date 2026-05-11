import { defineStore } from 'pinia'
import { authApi } from '../api/services'

// 解码JWT获取user_id
function parseJwt(token) {
  try {
    const base64Url = token.split('.')[1]
    const base64 = base64Url.replace(/-/g, '+').replace(/_/g, '/')
    const json = decodeURIComponent(atob(base64).split('').map(c =>
      '%' + ('00' + c.charCodeAt(0).toString(16)).slice(-2)
    ).join(''))
    return JSON.parse(json)
  } catch {
    return null
  }
}

export const useAuthStore = defineStore('auth', {
  state: () => ({
    user: null,
    token: localStorage.getItem('access_token') || null,
    userId: localStorage.getItem('user_id') || null
  }),

  getters: {
    isLoggedIn: state => !!state.token
  },

  actions: {
    async login(email, password) {
      const response = await authApi.login({ email, password })
      const { access_token } = response.data

      // 从token中解析user_id
      const payload = parseJwt(access_token)
      const userId = payload?.sub

      this.token = access_token
      this.userId = userId

      localStorage.setItem('access_token', access_token)
      if (userId) {
        localStorage.setItem('user_id', userId)
      }

      return response.data
    },

    async register(data) {
      const response = await authApi.register(data)
      return response.data
    },

    logout() {
      this.token = null
      this.user = null
      this.userId = null
      localStorage.removeItem('access_token')
      localStorage.removeItem('user_id')
    }
  }
})
