<template>
  <div class="home">
    <main class="main-content">
      <!-- 进度卡片 -->
      <div class="progress-card">
        <div class="progress-top">
          <div class="progress-left">
            <span class="progress-label">今日学习</span>
            <div class="progress-value">{{ stats.todayWords || 0 }} <span class="progress-unit">词</span></div>
          </div>
          <div class="progress-right">
            <span class="streak-badge" v-if="stats.streakDays > 0">{{ stats.streakDays }}天连续</span>
          </div>
        </div>
        <div class="progress-bar">
          <div class="progress-fill" :style="{ width: progressPercent + '%' }"></div>
        </div>
        <div class="progress-sub">已掌握 {{ stats.vocabularyCount || 0 }} / {{ stats.targetWords || 500 }} 词</div>
      </div>

      <!-- 开始学习按钮 -->
      <button class="start-btn" @click="$router.push('/novels')">
        开始学习
      </button>

      <!-- 筛选区域 -->
      <div class="filter-area">
        <!-- 小说库标题 -->
        <div class="section-title">小说库</div>

        <!-- 筛选行 - 左右排版 -->
        <div class="filter-row">
          <!-- 按考试筛选 -->
          <div class="filter-item">
            <div class="filter-block exam-block" @click="examExpanded = !examExpanded">
              <span class="filter-title">按考试筛选</span>
              <el-icon class="filter-arrow" :class="{ expanded: examExpanded }"><ArrowDown /></el-icon>
            </div>
            <!-- 考试筛选展开内容 -->
            <div v-show="examExpanded" class="filter-chips-panel vertical compact">
              <span
                v-for="exam in examFilters"
                :key="exam.value"
                class="chip"
                :class="{ active: selectedExam === exam.value }"
                @click.stop="selectedExam = exam.value"
              >
                {{ exam.label }}
              </span>
            </div>
          </div>

          <!-- 按题材筛选 -->
          <div class="filter-item">
            <div class="filter-block genre-block" @click="genreExpanded = !genreExpanded">
              <span class="filter-title">按题材筛选</span>
              <el-icon class="filter-arrow" :class="{ expanded: genreExpanded }"><ArrowDown /></el-icon>
            </div>
            <!-- 题材筛选展开内容 -->
            <div v-show="genreExpanded" class="filter-chips-panel vertical compact">
              <span
                v-for="genre in genreFilters"
                :key="genre.value"
                class="chip"
                :class="{ active: selectedGenre === genre.value }"
                @click.stop="selectedGenre = genre.value"
              >
                {{ genre.label }}
              </span>
            </div>
          </div>
        </div>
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
import { ref, computed, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { reviewApi } from '../api/services'
import { examFilters, genreFilters } from '../constants/filters'
import { ArrowRight, ArrowDown } from '@element-plus/icons-vue'

const router = useRouter()
const authStore = useAuthStore()
const isLoggedIn = computed(() => authStore.isLoggedIn)

const examExpanded = ref(false)
const selectedExam = ref('')
const genreExpanded = ref(false)
const selectedGenre = ref('')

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

watch(isLoggedIn, (loggedIn) => {
  if (loggedIn) fetchStats()
}, { immediate: false })

onMounted(() => {
  if (isLoggedIn.value) fetchStats()
})
</script>

<style scoped>
.home {
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: var(--color-bg);
  overflow-y: auto;
}

.main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  padding: 20px 20px 70px;
  box-sizing: border-box;
  overflow-y: auto;
  -webkit-overflow-scrolling: touch;
}

/* 进度卡片 */
.progress-card {
  flex-shrink: 0;
  background: var(--color-bg-card);
  border-radius: var(--radius-lg);
  padding: 18px 20px;
  margin-bottom: 14px;
  box-shadow: 0 2px 12px rgba(124, 176, 131, 0.12);
}

.progress-top {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 12px;
}

.progress-left {
  display: flex;
  flex-direction: column;
}

.progress-label {
  font-size: 12px;
  color: var(--color-text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.5px;
  margin-bottom: 4px;
}

.progress-value {
  font-size: 32px;
  font-weight: 700;
  color: var(--color-text);
  line-height: 1.1;
}

.progress-unit {
  font-size: 16px;
  font-weight: 400;
  color: var(--color-text-secondary);
}

.progress-right {
  padding-top: 4px;
}

.streak-badge {
  font-size: 11px;
  background: rgba(124, 176, 131, 0.15);
  color: var(--color-accent);
  padding: 4px 10px;
  border-radius: 12px;
  font-weight: 500;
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
  background: linear-gradient(90deg, var(--color-accent) 0%, #8fc49a 100%);
  border-radius: 2px;
  transition: width 0.6s ease-out;
}

.progress-sub {
  font-size: 12px;
  color: var(--color-text-muted);
}

/* 开始学习按钮 */
.start-btn {
  flex-shrink: 0;
  width: 100%;
  padding: 14px;
  background: var(--color-accent);
  color: white;
  border: none;
  border-radius: var(--radius-lg);
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  margin-bottom: 16px;
  transition: all 0.2s ease;
  box-shadow: 0 4px 14px rgba(124, 176, 131, 0.35);
}

.start-btn:active {
  transform: scale(0.98);
  opacity: 0.9;
}

/* 筛选区域 */
.filter-area {
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

/* 小说库标题 */
.section-title {
  font-size: 15px;
  font-weight: 600;
  color: var(--color-text);
  margin-bottom: 4px;
}

/* 左右排版行 */
.filter-row {
  display: flex;
  gap: 10px;
}

.filter-item {
  flex: 1;
  display: flex;
  flex-direction: column;
}

/* 筛选小说形色块 */
.filter-block {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 14px;
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: transform 0.15s ease, box-shadow 0.15s ease;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.filter-block:active {
  transform: scale(0.97);
}

.exam-block {
  background: linear-gradient(145deg, #7cb083 0%, #5d6b52 100%);
}

.genre-block {
  background: linear-gradient(145deg, #a8c4b8 0%, #6d8f72 100%);
}

.filter-title {
  font-size: 14px;
  font-weight: 600;
  color: white;
}

.filter-arrow {
  color: rgba(255, 255, 255, 0.9);
  font-size: 16px;
  transition: transform 0.2s ease;
}

.filter-arrow.expanded {
  transform: rotate(180deg);
}

/* 展开的chips面板 - 紧凑竖排 */
.filter-chips-panel {
  display: flex;
  flex-direction: column;
  gap: 2px;
  padding: 6px 8px;
  background: var(--color-bg-card);
  border-radius: var(--radius-sm);
  margin-top: 2px;
}

.filter-chips-panel.vertical.compact .chip {
  text-align: center;
  padding: 6px 8px;
  font-size: 12px;
  border-radius: 8px;
}

.chip {
  background: var(--color-bg-elevated);
  color: var(--color-text-secondary);
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.15s ease;
}

.chip:active {
  transform: scale(0.98);
}

.chip.active {
  background: var(--color-accent);
  color: white;
}

/* 待复习提示 */
.review-hint {
  flex-shrink: 0;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 14px 16px;
  background: var(--color-bg-card);
  border-radius: var(--radius-lg);
  cursor: pointer;
  margin-top: auto;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
}

.review-count {
  font-size: 13px;
  color: var(--color-text);
}

.review-hint .el-icon {
  color: var(--color-text-muted);
}
</style>
