<template>
  <div class="vocabulary-page">
    <!-- 顶部导航栏 -->
    <header class="header">
      <button class="header-btn" @click="goBack">
        <el-icon><ArrowLeft /></el-icon>
      </button>
      <h1 class="header-title">我的词汇本</h1>
      <button class="header-btn" @click="$router.push('/review')">
        <el-icon><RefreshRight /></el-icon>
      </button>
    </header>

    <!-- 主内容区域 -->
    <main class="main-content">
      <!-- 学习进度卡片 -->
      <div class="progress-card hero-gradient">
        <div class="progress-header">
          <span class="progress-label">今日学习</span>
          <span class="streak-badge">连续7天</span>
        </div>
        <div class="progress-value">{{ stats.todayWords || 25 }}</div>
        <div class="progress-sub">已掌握 {{ stats.masteredCount || 128 }} / {{ stats.targetWords || 500 }} 词</div>
        <div class="progress-bar">
          <div class="progress-fill" :style="{ width: progressPercent + '%' }"></div>
        </div>
      </div>

      <!-- 待复习卡片 -->
      <div class="review-prompt-card" v-if="stats.dueReview > 0">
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

      <!-- 搜索栏 -->
      <div class="search-bar">
        <el-icon><Search /></el-icon>
        <input
          v-model="searchQuery"
          type="text"
          placeholder="搜索单词..."
          class="search-input"
          @input="handleSearch"
        />
      </div>

      <!-- 状态筛选 -->
      <div class="filter-tabs">
        <span
          v-for="filter in filters"
          :key="filter.value"
          class="filter-tab"
          :class="{ active: statusFilter === filter.value }"
          @click="statusFilter = filter.value; fetchVocabulary()"
        >
          {{ filter.label }}
        </span>
      </div>

      <!-- 加载状态 -->
      <div v-if="loading" class="loading-state">
        <el-icon class="is-loading" size="32"><Loading /></el-icon>
      </div>

      <!-- 词汇列表 -->
      <div v-else-if="vocabularyList.length > 0" class="word-list">
        <div
          v-for="item in vocabularyList"
          :key="item.id"
          class="word-item"
        >
          <div class="word-main">
            <span class="word-text">{{ item.word?.word }}</span>
            <span class="word-pronunciation">{{ item.word?.pronunciation }}</span>
          </div>
          <div class="word-status">
            <span class="status-tag" :class="'status-' + item.status">
              {{ getStatusText(item.status) }}
            </span>
            <el-icon class="word-arrow"><ArrowRight /></el-icon>
          </div>
        </div>
      </div>

      <!-- 空状态 -->
      <el-empty v-else description="词汇本为空">
        <el-button type="primary" @click="$router.push('/novels')">去读书</el-button>
      </el-empty>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { vocabularyApi, reviewApi } from '../api/services'
import { ElMessage } from 'element-plus'
import { Search, ArrowLeft, RefreshRight, Clock, Loading, ArrowRight } from '@element-plus/icons-vue'

const router = useRouter()

const loading = ref(false)
const vocabularyList = ref([])
const searchQuery = ref('')
const statusFilter = ref('')

const stats = ref({
  todayWords: 25,
  masteredCount: 128,
  dueReview: 15,
  targetWords: 500
})

const filters = [
  { label: '全部', value: '' },
  { label: '学习中', value: 'learning' },
  { label: '熟悉', value: 'familiar' },
  { label: '已掌握', value: 'mastered' }
]

const progressPercent = computed(() => {
  if (!stats.value.targetWords) return 0
  return Math.min(100, (stats.value.masteredCount / stats.value.targetWords) * 100)
})

const goBack = () => {
  router.push('/')
}

const getStatusText = (status) => {
  const texts = {
    learning: '学习中',
    familiar: '熟悉',
    mastered: '已掌握'
  }
  return texts[status] || status
}

let searchTimer = null
const handleSearch = () => {
  clearTimeout(searchTimer)
  searchTimer = setTimeout(() => {
    fetchVocabulary()
  }, 300)
}

const fetchStats = async () => {
  try {
    const res = await reviewApi.getReviewStats()
    stats.value = {
      ...stats.value,
      masteredCount: res.data.total_words || 128,
      dueReview: res.data.due_count || 15
    }
  } catch (error) {
    console.error('获取统计数据失败')
  }
}

const fetchVocabulary = async () => {
  loading.value = true
  try {
    const userId = localStorage.getItem('user_id')
    const params = { limit: 100 }

    if (statusFilter.value) {
      params.status = statusFilter.value
    }

    const res = await vocabularyApi.getVocabulary(userId, params)
    vocabularyList.value = res.data
  } catch (error) {
    console.error('获取词汇列表失败')
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchStats()
  fetchVocabulary()
})
</script>

<style scoped>
.vocabulary-page {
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

/* 进度卡片 */
.progress-card {
  border-radius: var(--radius-xl);
  padding: 20px;
  color: white;
  margin-bottom: 16px;
}

.progress-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.progress-label {
  font-size: 14px;
  opacity: 0.8;
}

.streak-badge {
  font-size: 12px;
  background: rgba(255,255,255,0.2);
  padding: 2px 8px;
  border-radius: 12px;
}

.progress-value {
  font-size: 40px;
  font-weight: bold;
}

.progress-sub {
  font-size: 13px;
  opacity: 0.8;
  margin-bottom: 12px;
}

.progress-bar {
  background: rgba(255,255,255,0.2);
  border-radius: 999px;
  height: 8px;
  overflow: hidden;
}

.progress-fill {
  background: white;
  border-radius: 999px;
  height: 100%;
}

/* 待复习卡片 */
.review-prompt-card {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: var(--color-bg-card);
  border-radius: var(--radius-lg);
  padding: 16px;
  margin-bottom: 16px;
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

/* 搜索栏 */
.search-bar {
  display: flex;
  align-items: center;
  gap: 12px;
  background: var(--color-bg-card);
  border-radius: var(--radius-xl);
  padding: 12px 16px;
  margin-bottom: 12px;
  box-shadow: var(--shadow-sm);
}

.search-input {
  flex: 1;
  background: transparent;
  border: none;
  outline: none;
  font-size: 15px;
  color: var(--color-text);
}

.search-input::placeholder {
  color: var(--color-text-muted);
}

/* 状态筛选 */
.filter-tabs {
  display: flex;
  gap: 8px;
  margin-bottom: 16px;
}

.filter-tab {
  padding: 8px 16px;
  border-radius: 20px;
  font-size: 14px;
  background: var(--color-bg-elevated);
  color: var(--color-text-secondary);
  cursor: pointer;
  transition: all 0.2s ease;
}

.filter-tab.active {
  background: var(--color-accent);
  color: white;
  box-shadow: 0 2px 8px rgba(124, 176, 131, 0.3);
}

/* 加载状态 */
.loading-state {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 50vh;
  color: var(--color-text-muted);
}

/* 词汇列表 */
.word-list {
  background: var(--color-bg-card);
  border-radius: var(--radius-lg);
  overflow: hidden;
  box-shadow: var(--shadow-sm);
}

.word-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 14px 16px;
  border-bottom: 1px solid var(--color-bg-elevated);
  transition: background-color 0.2s ease;
}

.word-item:last-child {
  border-bottom: none;
}

.word-item:active {
  background-color: var(--color-bg-elevated);
}

.word-main {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.word-text {
  font-size: 16px;
  font-weight: 600;
  color: var(--color-text);
}

.word-pronunciation {
  font-size: 13px;
  color: var(--color-text-muted);
}

.word-status {
  display: flex;
  align-items: center;
  gap: 8px;
}

.status-tag {
  font-size: 12px;
  padding: 4px 10px;
  border-radius: 12px;
}

.status-mastered {
  background: rgba(124, 176, 131, 0.15);
  color: var(--color-accent);
}

.status-learning {
  background: rgba(232, 217, 168, 0.4);
  color: #7a6b4a;
}

.status-familiar {
  background: rgba(168, 196, 184, 0.25);
  color: #5a7a6a;
}

.status-new {
  background: var(--color-bg-elevated);
  color: var(--color-text-secondary);
}

.word-arrow {
  color: var(--color-text-muted);
}
</style>