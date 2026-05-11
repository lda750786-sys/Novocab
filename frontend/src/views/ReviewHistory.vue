<template>
  <div class="review-history-page">
    <div class="page-header">
      <el-page-header @back="goBack" content="复习统计" />
    </div>

    <!-- 加载状态 -->
    <div v-if="loading" class="loading-state">
      <el-icon class="is-loading"><Loading /></el-icon>
    </div>

    <div v-else class="content">
      <!-- 统计卡片 -->
      <div class="stats-grid">
        <el-card class="stat-card">
          <div class="stat-icon total">
            <el-icon><Reading /></el-icon>
          </div>
          <div class="stat-value">{{ stats.total_words }}</div>
          <div class="stat-label">总单词数</div>
        </el-card>

        <el-card class="stat-card">
          <div class="stat-icon due">
            <el-icon><Clock /></el-icon>
          </div>
          <div class="stat-value">{{ stats.due_count }}</div>
          <div class="stat-label">待复习</div>
        </el-card>

        <el-card class="stat-card">
          <div class="stat-icon today">
            <el-icon><Sunrise /></el-icon>
          </div>
          <div class="stat-value">{{ stats.today_reviewed }}</div>
          <div class="stat-label">今日复习</div>
        </el-card>

        <el-card class="stat-card">
          <div class="stat-icon rate">
            <el-icon><DataLine /></el-icon>
          </div>
          <div class="stat-value">{{ stats.overall_correct_rate }}%</div>
          <div class="stat-label">正确率</div>
        </el-card>
      </div>

      <!-- 状态分布 -->
      <el-card class="status-card">
        <template #header>
          <div class="card-header">
            <span>学习进度</span>
          </div>
        </template>
        <div class="status-bars">
          <div class="status-item">
            <div class="status-info">
              <span class="status-dot learning"></span>
              <span class="status-name">学习中</span>
              <span class="status-count">{{ stats.learning_count }}</span>
            </div>
            <el-progress
              :percentage="learningPercent"
              :stroke-width="12"
              :show-text="false"
              color="#409eff"
            />
          </div>

          <div class="status-item">
            <div class="status-info">
              <span class="status-dot familiar"></span>
              <span class="status-name">熟悉</span>
              <span class="status-count">{{ stats.familiar_count }}</span>
            </div>
            <el-progress
              :percentage="familiarPercent"
              :stroke-width="12"
              :show-text="false"
              color="#e6a23c"
            />
          </div>

          <div class="status-item">
            <div class="status-info">
              <span class="status-dot mastered"></span>
              <span class="status-name">已掌握</span>
              <span class="status-count">{{ stats.mastered_count }}</span>
            </div>
            <el-progress
              :percentage="masteredPercent"
              :stroke-width="12"
              :show-text="false"
              color="#67c23a"
            />
          </div>
        </div>
      </el-card>

      <!-- 快速操作 -->
      <div class="action-buttons">
        <el-button type="primary" size="large" @click="$router.push('/review')">
          <el-icon><RefreshRight /></el-icon>
          开始复习 ({{ stats.due_count }})
        </el-button>
        <el-button size="large" @click="$router.push('/vocabulary')">
          <el-icon><Collection /></el-icon>
          查看词汇本
        </el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { reviewApi } from '../api/services'
import { Loading, Reading, Clock, Sunrise, DataLine, RefreshRight, Collection } from '@element-plus/icons-vue'

const router = useRouter()

const loading = ref(true)
const stats = ref({
  total_words: 0,
  due_count: 0,
  learning_count: 0,
  familiar_count: 0,
  mastered_count: 0,
  today_reviewed: 0,
  today_correct: 0,
  overall_correct_rate: 0
})

const goBack = () => {
  router.push('/')
}

const total = computed(() => stats.value.total_words || 1)
const learningPercent = computed(() => Math.round((stats.value.learning_count / total.value) * 100))
const familiarPercent = computed(() => Math.round((stats.value.familiar_count / total.value) * 100))
const masteredPercent = computed(() => Math.round((stats.value.mastered_count / total.value) * 100))

const fetchStats = async () => {
  loading.value = true
  try {
    const res = await reviewApi.getReviewStats()
    stats.value = res.data
  } catch (error) {
    console.error('获取统计数据失败', error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchStats()
})
</script>

<style scoped>
.review-history-page {
  min-height: 100vh;
  background: var(--color-bg);
  padding: var(--spacing-md);
}

.page-header {
  max-width: 1000px;
  margin: 0 auto var(--spacing-md);
}

.loading-state {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 60vh;
  font-size: 24px;
  color: var(--color-text-muted);
}

.content {
  max-width: 1000px;
  margin: 0 auto;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: var(--spacing-md);
  margin-bottom: var(--spacing-md);
}

@media (max-width: 768px) {
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

.stat-card {
  text-align: center;
  padding: var(--spacing-md) 0;
}

.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto var(--spacing-sm);
  font-size: 24px;
  color: white;
}

.stat-icon.total {
  background: linear-gradient(135deg, var(--color-accent) 0%, var(--color-secondary) 100%);
}

.stat-icon.due {
  background: linear-gradient(135deg, var(--color-warning) 0%, #d4a574 100%);
}

.stat-icon.today {
  background: linear-gradient(135deg, var(--color-secondary) 0%, var(--color-accent) 100%);
}

.stat-icon.rate {
  background: linear-gradient(135deg, var(--color-accent) 0%, #5d6b52 100%);
}

.stat-value {
  font-size: 32px;
  font-weight: bold;
  color: var(--color-text);
  margin-bottom: 4px;
}

.stat-label {
  font-size: 14px;
  color: var(--color-text-muted);
}

.status-card {
  margin-bottom: var(--spacing-md);
}

.card-header {
  font-weight: bold;
  font-size: 16px;
  color: var(--color-primary);
}

.status-bars {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-md);
}

.status-item {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-xs);
}

.status-info {
  display: flex;
  align-items: center;
  gap: var(--spacing-xs);
}

.status-dot {
  width: 12px;
  height: 12px;
  border-radius: 50%;
}

.status-dot.learning {
  background: var(--color-secondary);
}

.status-dot.familiar {
  background: var(--color-warning);
}

.status-dot.mastered {
  background: var(--color-success);
}

.status-name {
  flex: 1;
  font-size: 14px;
  color: var(--color-text-secondary);
}

.status-count {
  font-weight: bold;
  color: var(--color-text);
}

.action-buttons {
  display: flex;
  gap: var(--spacing-sm);
  justify-content: center;
}
</style>
