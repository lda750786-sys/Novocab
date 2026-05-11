import { createApp } from 'vue'
import { createPinia } from 'pinia'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import zhCn from 'element-plus/dist/locale/zh-cn.mjs'
import App from './App.vue'
import router from './router'
import './assets/theme.css'
import { checkForUpdate } from './utils/updateChecker'

const app = createApp(App)

app.use(createPinia())
app.use(router)
app.use(ElementPlus, { locale: zhCn })

// 启动后检查更新
app.mount('#app')

// 延迟检查更新，等 App 完全加载
setTimeout(async () => {
  const updateInfo = await checkForUpdate()
  if (updateInfo?.hasUpdate) {
    // 存储更新信息，在 Home 页面显示提示
    localStorage.setItem('pending_update', JSON.stringify(updateInfo))
    window.dispatchEvent(new CustomEvent('app-update-available'))
  }
}, 2000)
