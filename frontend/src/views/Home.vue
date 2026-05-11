<template>
  <div class="home">
    <!-- 顶部导航栏 -->
    <header class="header">
      <button class="header-btn">
        <el-icon><Bell /></el-icon>
      </button>
      <h1 class="header-title">小说背单词</h1>
      <button class="header-btn">
        <el-icon><Setting /></el-icon>
      </button>
    </header>

    <!-- 主内容区域 -->
    <main class="main-content">
      <!-- 更新提示 Banner -->
      <div v-if="updateInfo" class="update-banner">
        <div class="update-content">
          <span>发现新版本 {{ updateInfo.latestVersion }}，点击更新应用</span>
        </div>
        <el-button size="small" type="primary" @click="downloadUpdate">立即更新</el-button>
      </div>

      <!-- Hero 区域 -->
      <div class="hero-gradient">
        <h1>小说记单词</h1>
        <p>在阅读中学习，在学习中阅读</p>
        <div class="hero-buttons">
          <el-button type="primary" size="large" @click="$router.push('/novels')">
            开始阅读
          </el-button>
          <el-button size="large" @click="$router.push('/review')" v-if="isLoggedIn">
            复习单词
          </el-button>
        </div>
      </div>

      <!-- 今日学习进度 -->
      <div class="progress-card" v-if="isLoggedIn">
        <div class="progress-header">
          <span class="progress-label">今日学习</span>
          <span class="streak-badge" v-if="stats.streakDays > 0">连续{{ stats.streakDays }}天</span>
        </div>
        <div class="progress-value">{{ stats.todayWords || 0 }}</div>
        <div class="progress-sub">已掌握 {{ stats.vocabularyCount || 0 }} / {{ stats.targetWords || 500 }} 词</div>
        <div class="progress-bar">
          <div class="progress-fill" :style="{ width: progressPercent + '%' }"></div>
        </div>
      </div>

      <!-- 待复习卡片 -->
      <div class="review-prompt-card" v-if="isLoggedIn && stats.dueReview > 0">
        <div class="review-prompt-content">
          <div class="review-icon">
            <el-icon><Clock /></el-icon>
          </div>
          <div class="review-info">
            <h3>待复习</h3>
            <p>{{ stats.dueReview }}个单词</p>
          </div>
        </div>
        <el-button class="btn-accent" @click="$router.push('/review')">开始</el-button>
      </div>

      <!-- 功能入口 -->
      <div class="features">
        <div class="feature-card" @click="$router.push('/novels')">
          <div class="feature-icon">
            <el-icon size="32"><Reading /></el-icon>
          </div>
          <div class="feature-text">
            <h3>海量小说</h3>
            <p>精选各类英文小说，从入门到进阶</p>
          </div>
          <el-icon class="feature-arrow"><ArrowRight /></el-icon>
        </div>

        <div class="feature-card" @click="$router.push('/vocabulary')">
          <div class="feature-icon" style="background: rgba(168, 196, 184, 0.25);">
            <el-icon size="32" style="color: #5a7a6a;"><Memo /></el-icon>
          </div>
          <div class="feature-text">
            <h3>智能生词本</h3>
            <p>点击即可添加生词，轻松管理你的词汇库</p>
          </div>
          <el-icon class="feature-arrow"><ArrowRight /></el-icon>
        </div>

        <div class="feature-card" @click="$router.push('/review')">
          <div class="feature-icon" style="background: rgba(232, 217, 168, 0.4);">
            <el-icon size="32" style="color: #7a6b4a;"><Clock /></el-icon>
          </div>
          <div class="feature-text">
            <h3>科学复习</h3>
            <p>艾宾浩斯遗忘曲线，精准安排复习时间</p>
          </div>
          <el-icon class="feature-arrow"><ArrowRight /></el-icon>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch, onUnmounted } from 'vue'
import { useAuthStore } from '../stores/auth'
import { reviewApi } from '../api/services'
import { Reading, Memo, Clock, Bell, Setting, ArrowRight } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const authStore = useAuthStore()
const isLoggedIn = computed(() => authStore.isLoggedIn)

const updateInfo = ref(null)

const stats = ref({
  vocabularyCount: 0,
  dueReview: 0,
  readingDays: 0,
  totalWords: 0,
  todayWords: 0,
  streakDays: 7,
  targetWords: 500
})

const progressPercent = computed(() => {
  if (!stats.value.targetWords) return 0
  return Math.min(100, (stats.value.vocabularyCount / stats.value.targetWords) * 100)
})

const fetchStats = async () => {
  if (!isLoggedIn.value) return

  try {
    const res = await reviewApi.getReviewStats()
    stats.value = {
      ...stats.value,
      vocabularyCount: res.data.total_words || 0,
      dueReview: res.data.due_count || 0,
      totalWords: res.data.total_words || 0,
      todayWords: res.data.today_count || 25
    }
  } catch (error) {
    console.error('获取统计数据失败', error)
  }
}

const downloadUpdate = () => {
  if (!updateInfo.value?.downloadUrl) {
    ElMessage.error('更新地址不可用，请联系管理员')
    return
  }
  window.open(updateInfo.value.downloadUrl, '_blank')
}

const handleUpdateEvent = () => {
  const pendingUpdate = localStorage.getItem('pending_update')
  if (pendingUpdate) {
    updateInfo.value = JSON.parse(pendingUpdate)
  }
}

watch(isLoggedIn, (loggedIn) => {
  if (loggedIn) {
    fetchStats()
  }
})

onMounted(() => {
  if (isLoggedIn.value) {
    fetchStats()
  }
  handleUpdateEvent()
  window.addEventListener('app-update-available', handleUpdateEvent)
})

onUnmounted(() => {
  window.removeEventListener('app-update-available', handleUpdateEvent)
})
</script>

<style scoped>
.home {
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

/* 更新提示 */
.update-banner {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: linear-gradient(135deg, var(--color-accent), var(--color-secondary));
  color: white;
  padding: 10px 16px;
  border-radius: var(--radius-md);
  margin-bottom: 16px;
}

.update-content {
  font-size: 14px;
}

/* Hero 区域 */
.hero-gradient {
  background: linear-gradient(135deg, #7cb083 0%, #8fc49a 100%);
  border-radius: var(--radius-xl);
  padding: 24px 20px;
  color: white;
  margin-bottom: 16px;
  text-align: center;
}

.hero-gradient h1 {
  font-size: 28px;
  margin: 0 0 8px 0;
}

.hero-gradient p {
  font-size: 14px;
  opacity: 0.9;
  margin: 0 0 16px 0;
}

.hero-buttons {
  display: flex;
  gap: 12px;
  justify-content: center;
}

/* 进度卡片 */
.progress-card {
  background: var(--color-bg-card);
  border-radius: var(--radius-lg);
  padding: 16px;
  margin-bottom: 12px;
  box-shadow: var(--shadow-sm);
}

.progress-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.progress-label {
  font-size: 14px;
  color: var(--color-text-secondary);
}

.streak-badge {
  font-size: 12px;
  background: rgba(124, 176, 131, 0.15);
  color: var(--color-accent);
  padding: 2px 8px;
  border-radius: 12px;
}

.progress-value {
  font-size: 36px;
  font-weight: bold;
  color: var(--color-text);
}

.progress-sub {
  font-size: 13px;
  color: var(--color-text-muted);
  margin-bottom: 12px;
}

.progress-bar {
  background: var(--color-bg-elevated);
  border-radius: 999px;
  height: 8px;
  overflow: hidden;
}

.progress-fill {
  background: linear-gradient(135deg, var(--color-accent) 0%, var(--color-secondary) 100%);
  border-radius: 999px;
  height: 100%;
  transition: width 0.3s ease;
}

/* 待复习卡片 */
.review-prompt-card {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: var(--color-bg-card);
  border-radius: var(--radius-lg);
  padding: 16px;
  margin-bottom: 12px;
  box-shadow: var(--shadow-sm);
}

.review-prompt-content {
  display: flex;
  align-items: center;
  gap: 12px;
}

.review-icon {
  width: 48px;
  height: 48px;
  border-radius: var(--radius-md);
  background: rgba(232, 217, 168, 0.4);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #7a6b4a;
}

.review-info h3 {
  margin: 0;
  font-size: 16px;
  color: var(--color-text);
}

.review-info p {
  margin: 4px 0 0 0;
  font-size: 14px;
  color: var(--color-text-secondary);
}

.btn-accent {
  background: linear-gradient(135deg, var(--color-accent) 0%, var(--color-secondary) 100%);
  color: white;
  border: none;
  box-shadow: 0 4px 12px rgba(124, 176, 131, 0.3);
}

.btn-accent:hover {
  box-shadow: 0 6px 16px rgba(124, 176, 131, 0.4);
}

/* 功能入口卡片 */
.features {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.feature-card {
  display: flex;
  align-items: center;
  gap: 16px;
  background: var(--color-bg-card);
  border-radius: var(--radius-lg);
  padding: 16px;
  cursor: pointer;
  transition: all 0.2s ease;
  box-shadow: var(--shadow-sm);
}

.feature-card:hover {
  box-shadow: var(--shadow-md);
}

.feature-card:active {
  transform: scale(0.98);
}

.feature-icon {
  width: 56px;
  height: 56px;
  border-radius: var(--radius-md);
  background: rgba(124, 176, 131, 0.15);
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--color-accent);
}

.feature-text {
  flex: 1;
}

.feature-text h3 {
  margin: 0 0 4px 0;
  font-size: 16px;
  color: var(--color-text);
}

.feature-text p {
  margin: 0;
  font-size: 13px;
  color: var(--color-text-secondary);
}

.feature-arrow {
  color: var(--color-text-muted);
}
</style>