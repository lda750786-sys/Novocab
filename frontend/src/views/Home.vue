<template>
  <div class="home">
    <!-- 顶部导航栏 -->
    <header class="header">
      <button class="header-btn">
        <el-icon><Bell /></el-icon>
      </button>
      <h1 class="header-title">小说背单词</h1>
      <div class="header-spacer"></div>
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

      <!-- 简洁进度区域 -->
      <div class="progress-section">
        <div class="progress-header">
          <span class="progress-label">今日学习</span>
          <span class="streak-badge" v-if="stats.streakDays > 0">连续{{ stats.streakDays }}天</span>
        </div>
        <div class="progress-value">{{ stats.todayWords || 0 }} <span class="progress-unit">词</span></div>
        <div class="progress-bar">
          <div class="progress-fill" :style="{ width: progressPercent + '%' }"></div>
        </div>
        <div class="progress-sub">已掌握 {{ stats.vocabularyCount || 0 }} / {{ stats.targetWords || 500 }} 词</div>
      </div>

      <!-- 开始学习按钮 -->
      <button class="start-btn" @click="$router.push('/novels')">
        开始学习
      </button>

      <!-- 分隔标题 -->
      <div class="section-divider">
        <span>按考试筛选</span>
      </div>

      <!-- 考试级别筛选 -->
      <div class="filter-chips">
        <span
          v-for="exam in examFilters"
          :key="exam.value"
          class="chip"
          :class="{ active: selectedExam === exam.value }"
          @click="selectedExam = exam.value"
        >
          {{ exam.label }}
        </span>
      </div>

      <!-- 分隔标题 -->
      <div class="section-divider">
        <span>按题材筛选</span>
      </div>

      <!-- 题材筛选 -->
      <div class="filter-chips">
        <span
          v-for="genre in genreFilters"
          :key="genre.value"
          class="chip"
          :class="{ active: selectedGenre === genre.value }"
          @click="selectedGenre = genre.value"
        >
          {{ genre.label }}
        </span>
      </div>

      <!-- 待复习提示 -->
      <div class="review-hint" v-if="isLoggedIn && stats.dueReview > 0" @click="$router.push('/review')">
        <span class="review-count">{{ stats.dueReview }} 个单词待复习</span>
        <el-icon><ArrowRight /></el-icon>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch, onUnmounted } from 'vue'
import { useAuthStore } from '../stores/auth'
import { reviewApi } from '../api/services'
import { examFilters, genreFilters } from '../constants/filters'
import { Bell, ArrowRight } from '@element-plus/icons-vue'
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
}, { immediate: false })

onMounted(() => {
  if (isLoggedIn.value) {
    fetchStats()
  }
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
}

.header-title {
  font-size: 18px;
  font-weight: 600;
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

.header-spacer {
  width: 36px;
}

/* 主内容区域 */
.main-content {
  padding: 24px 20px;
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
  margin-bottom: 24px;
}

.update-content {
  font-size: 14px;
}

/* 进度区域 */
.progress-section {
  margin-bottom: 24px;
}

.progress-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.progress-label {
  font-size: 13px;
  color: var(--color-text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.streak-badge {
  font-size: 12px;
  background: var(--color-accent-light);
  color: var(--color-accent);
  padding: 4px 10px;
  border-radius: 12px;
}

.progress-value {
  font-size: 48px;
  font-weight: 700;
  color: var(--color-text);
  line-height: 1.1;
  margin-bottom: 12px;
}

.progress-unit {
  font-size: 20px;
  font-weight: 400;
  color: var(--color-text-secondary);
}

.progress-bar {
  height: 4px;
  background: var(--color-bg-elevated);
  border-radius: 2px;
  overflow: hidden;
  margin-bottom: 8px;
}

.progress-fill {
  height: 100%;
  background: var(--color-accent);
  border-radius: 2px;
  transition: width 0.6s ease-out;
}

.progress-sub {
  font-size: 13px;
  color: var(--color-text-muted);
}

/* 开始学习按钮 */
.start-btn {
  width: 100%;
  padding: 16px;
  background: var(--color-accent);
  color: white;
  border: none;
  border-radius: var(--radius-lg);
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  margin-bottom: 32px;
  transition: all 0.2s ease;
}

.start-btn:active {
  transform: scale(0.98);
  opacity: 0.9;
}

/* 分隔标题 */
.section-divider {
  margin-bottom: 12px;
}

.section-divider span {
  font-size: 12px;
  color: var(--color-text-muted);
  text-transform: uppercase;
  letter-spacing: 1px;
}

/* 筛选标签 */
.filter-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 24px;
}

.chip {
  padding: 8px 16px;
  background: var(--color-bg-card);
  color: var(--color-text-secondary);
  border-radius: 20px;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.2s ease;
  border: 1px solid transparent;
}

.chip:active {
  transform: scale(0.95);
}

.chip.active {
  background: var(--color-accent);
  color: white;
}

/* 待复习提示 */
.review-hint {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px;
  background: var(--color-bg-card);
  border-radius: var(--radius-lg);
  cursor: pointer;
  margin-top: 16px;
}

.review-count {
  font-size: 14px;
  color: var(--color-text);
}

.review-hint .el-icon {
  color: var(--color-text-muted);
}
</style>