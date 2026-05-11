<template>
  <div class="profile-page">
    <!-- 顶部导航栏 -->
    <header class="header">
      <button class="header-btn">
        <el-icon><Bell /></el-icon>
      </button>
      <h1 class="header-title">我的</h1>
      <button class="header-btn">
        <el-icon><Setting /></el-icon>
      </button>
    </header>

    <!-- 主内容区域 -->
    <main class="main-content">
      <!-- 用户信息卡片 -->
      <div class="user-card hero-gradient">
        <div class="user-info">
          <div class="user-avatar">
            <el-icon size="32"><User /></el-icon>
          </div>
          <div class="user-text">
            <h2>{{ userName }}</h2>
            <p>高级学习者</p>
          </div>
        </div>
        <div class="user-stats">
          <div class="stat-item">
            <div class="stat-value">{{ stats.masteredCount || 128 }}</div>
            <div class="stat-label">已掌握</div>
          </div>
          <div class="stat-item">
            <div class="stat-value">{{ stats.streakDays || 7 }}</div>
            <div class="stat-label">连续天数</div>
          </div>
          <div class="stat-item">
            <div class="stat-value">{{ stats.todayWords || 25 }}</div>
            <div class="stat-label">今日学习</div>
          </div>
        </div>
      </div>

      <!-- 设置列表 -->
      <div class="settings-list">
        <div class="settings-item" @click="$router.push('/profile')">
          <div class="settings-left">
            <div class="settings-icon" style="background: rgba(124, 176, 131, 0.15);">
              <el-icon style="color: var(--color-accent);"><User /></el-icon>
            </div>
            <span class="settings-text">个人资料</span>
          </div>
          <el-icon class="settings-arrow"><ArrowRight /></el-icon>
        </div>

        <div class="settings-item">
          <div class="settings-left">
            <div class="settings-icon" style="background: rgba(168, 196, 184, 0.25);">
              <el-icon style="color: #5a7a6a;"><Memo /></el-icon>
            </div>
            <span class="settings-text">学习目标</span>
          </div>
          <el-icon class="settings-arrow"><ArrowRight /></el-icon>
        </div>

        <div class="settings-item">
          <div class="settings-left">
            <div class="settings-icon" style="background: rgba(124, 176, 131, 0.15);">
              <el-icon style="color: var(--color-accent);"><Bell /></el-icon>
            </div>
            <span class="settings-text">提醒设置</span>
          </div>
          <el-icon class="settings-arrow"><ArrowRight /></el-icon>
        </div>

        <div class="settings-item">
          <div class="settings-left">
            <div class="settings-icon" style="background: var(--color-bg-elevated);">
              <el-icon style="color: var(--color-text-muted);"><Moon /></el-icon>
            </div>
            <span class="settings-text">夜间模式</span>
          </div>
          <el-icon class="settings-arrow"><ArrowRight /></el-icon>
        </div>

        <div class="settings-item" @click="handleLogout">
          <div class="settings-left">
            <div class="settings-icon" style="background: rgba(212, 165, 165, 0.2);">
              <el-icon style="color: var(--color-error);"><SwitchButton /></el-icon>
            </div>
            <span class="settings-text" style="color: var(--color-error);">退出登录</span>
          </div>
          <el-icon class="settings-arrow"><ArrowRight /></el-icon>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { reviewApi } from '../api/services'
import { User, Bell, Setting, ArrowRight, Moon, SwitchButton, Memo } from '@element-plus/icons-vue'
import { ElMessageBox, ElMessage } from 'element-plus'

const router = useRouter()
const authStore = useAuthStore()

const userName = computed(() => authStore.user?.name || '用户')

const stats = ref({
  masteredCount: 128,
  streakDays: 7,
  todayWords: 25
})

const fetchStats = async () => {
  try {
    const res = await reviewApi.getReviewStats()
    stats.value = {
      masteredCount: res.data.total_words || 128,
      streakDays: 7,
      todayWords: res.data.today_count || 25
    }
  } catch (error) {
    console.error('获取统计数据失败')
  }
}

const handleLogout = async () => {
  try {
    await ElMessageBox.confirm('确定要退出登录吗？', '确认退出', {
      confirmButtonText: '退出',
      cancelButtonText: '取消',
      type: 'warning'
    })
    authStore.logout()
    ElMessage.success('已退出登录')
    router.push('/login')
  } catch (error) {
    // 用户取消
  }
}

onMounted(() => {
  fetchStats()
})
</script>

<style scoped>
.profile-page {
  min-height: 100vh;
  background: var(--color-bg);
}

/* 顶部导航栏 */
.header {
  position: sticky;
  top: 0;
  z-index: 40;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  background: var(--color-bg-card);
  box-shadow: 0 2px 8px rgba(74, 86, 66, 0.08);
}

.header-title {
  font-size: 18px;
  font-weight: bold;
  color: var(--color-text);
  margin: 0;
}

.header-btn {
  background: none;
  border: none;
  padding: 8px;
  cursor: pointer;
  color: var(--color-text-secondary);
}

/* 主内容区域 */
.main-content {
  padding: 16px;
  padding-bottom: 100px;
}

/* 用户信息卡片 */
.user-card {
  border-radius: var(--radius-xl);
  padding: 20px;
  color: white;
  margin-bottom: 16px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 16px;
}

.user-avatar {
  width: 64px;
  height: 64px;
  background: rgba(255,255,255,0.2);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.user-text h2 {
  margin: 0;
  font-size: 20px;
}

.user-text p {
  margin: 4px 0 0 0;
  font-size: 14px;
  opacity: 0.8;
}

.user-stats {
  display: flex;
  justify-content: space-around;
}

.stat-item {
  text-align: center;
}

.stat-value {
  font-size: 24px;
  font-weight: bold;
}

.stat-label {
  font-size: 12px;
  opacity: 0.8;
}

/* 设置列表 */
.settings-list {
  background: var(--color-bg-card);
  border-radius: var(--radius-lg);
  overflow: hidden;
  box-shadow: var(--shadow-sm);
}

.settings-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px;
  border-bottom: 1px solid var(--color-bg-elevated);
  cursor: pointer;
  transition: background-color 0.2s ease;
}

.settings-item:last-child {
  border-bottom: none;
}

.settings-item:active {
  background-color: var(--color-bg-elevated);
}

.settings-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.settings-icon {
  width: 40px;
  height: 40px;
  border-radius: var(--radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
}

.settings-text {
  font-size: 16px;
  color: var(--color-text);
}

.settings-arrow {
  color: var(--color-text-muted);
}
</style>