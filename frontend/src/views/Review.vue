<template>
  <div class="review-page">
    <div class="review-header">
      <el-page-header @back="goBack" content="复习单词" />
      <div class="review-progress" v-if="totalCount > 0">
        <span>进度: {{ reviewedCount }} / {{ totalCount }}</span>
        <el-progress :percentage="progressPercent" :stroke-width="10" style="width: 200px" />
      </div>
    </div>

    <!-- 加载状态 -->
    <div v-if="loading" class="loading-state">
      <el-icon class="is-loading"><Loading /></el-icon>
      <span>加载中...</span>
    </div>

    <!-- 无待复习单词 -->
    <div v-else-if="!currentWord" class="empty-state">
      <el-empty v-if="totalCount === 0" description="暂无待复习单词">
        <el-button type="primary" @click="$router.push('/novels')">去读书</el-button>
      </el-empty>
      <div v-else class="complete-state">
        <el-result icon="success" title="复习完成!">
          <template #sub-title>
            <p>今日复习: {{ reviewedCount }} 个单词</p>
            <p>正确率: {{ correctRate }}%</p>
          </template>
          <template #extra>
            <el-button type="primary" @click="$router.push('/')">返回首页</el-button>
            <el-button @click="$router.push('/review-history')">查看历史</el-button>
          </template>
        </el-result>
      </div>
    </div>

    <!-- 复习卡片 -->
    <div v-else class="review-card">
      <div class="word-section">
        <h1 class="word">{{ currentWord.word }}</h1>
        <p class="pronunciation" v-if="currentWord.pronunciation">{{ currentWord.pronunciation }}</p>
        <p class="context" v-if="currentWord.context_snippet">
          {{ currentWord.context_snippet }}
        </p>
      </div>

      <!-- 点击回忆区域 -->
      <div class="reveal-section" v-if="!showAnswer">
        <el-button type="primary" size="large" @click="showAnswer = true">
          显示释义
        </el-button>
        <p class="hint">点击按钮回忆单词意思</p>
      </div>

      <!-- 释义区域 -->
      <div class="answer-section" v-else>
        <div class="definitions">
          <h3>释义</h3>
          <ul>
            <li v-for="(def, i) in currentWord.definitions" :key="i">{{ def }}</li>
          </ul>
        </div>

        <div class="examples" v-if="currentWord.examples?.length">
          <h3>例句</h3>
          <p v-for="(ex, i) in currentWord.examples" :key="i" class="example">{{ ex }}</p>
        </div>

        <!-- 评价按钮 -->
        <div class="rating-buttons">
          <p class="rating-prompt">你对这个词的掌握程度?</p>
          <div class="buttons">
            <el-button class="rating-btn forget" @click="submitReview(0)">
              <span class="btn-label">不认识</span>
              <span class="btn-desc">忘记了这个词</span>
            </el-button>
            <el-button class="rating-btn hard" @click="submitReview(2)">
              <span class="btn-label">困难</span>
              <span class="btn-desc">记得但不确定</span>
            </el-button>
            <el-button class="rating-btn normal" @click="submitReview(3)">
              <span class="btn-label">一般</span>
              <span class="btn-desc">记住了</span>
            </el-button>
            <el-button class="rating-btn easy" @click="submitReview(5)">
              <span class="btn-label">简单</span>
              <span class="btn-desc">完全掌握</span>
            </el-button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { reviewApi } from '../api/services'
import { ElMessage } from 'element-plus'
import { Loading } from '@element-plus/icons-vue'

const router = useRouter()

const loading = ref(true)
const reviewQueue = ref([])
const currentIndex = ref(0)
const showAnswer = ref(false)
const reviewedCount = ref(0)
const correctCount = ref(0)

const currentWord = computed(() => reviewQueue.value[currentIndex.value] || null)
const totalCount = computed(() => reviewQueue.value.length)
const progressPercent = computed(() => {
  if (totalCount.value === 0) return 0
  return Math.round((currentIndex.value / totalCount.value) * 100)
})
const correctRate = computed(() => {
  if (reviewedCount.value === 0) return 0
  return Math.round((correctCount.value / reviewedCount.value) * 100)
})

const goBack = () => {
  router.push('/')
}

const fetchDueReviews = async () => {
  loading.value = true
  try {
    const res = await reviewApi.getDueReviews()
    reviewQueue.value = res.data
    currentIndex.value = 0
    showAnswer.value = false
  } catch (error) {
    ElMessage.error('获取复习内容失败')
    console.error(error)
  } finally {
    loading.value = false
  }
}

const submitReview = async (quality) => {
  if (!currentWord.value) return

  try {
    await reviewApi.submitReview(currentWord.value.vocab_id, { quality })

    reviewedCount.value++
    if (quality >= 3) {
      correctCount.value++
    }

    // 移动到下一个
    currentIndex.value++
    showAnswer.value = false

    // 如果全部复习完成，获取新的一批
    if (currentIndex.value >= reviewQueue.value.length && reviewQueue.value.length > 0) {
      ElMessage.success('本轮复习完成!')
      await fetchDueReviews()
    }
  } catch (error) {
    ElMessage.error('提交复习结果失败')
    console.error(error)
  }
}

onMounted(() => {
  fetchDueReviews()
})
</script>

<style scoped>
.review-page {
  min-height: 100vh;
  background: linear-gradient(135deg, var(--color-accent) 0%, var(--color-secondary) 100%);
  padding: var(--spacing-md);
}

.review-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  max-width: 800px;
  margin: 0 auto var(--spacing-md);
  padding: var(--spacing-md);
  background: var(--color-bg-card);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-md);
}

.review-progress {
  display: flex;
  align-items: center;
  gap: var(--spacing-md);
  color: var(--color-text-secondary);
}

.loading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 60vh;
  color: white;
  font-size: 18px;
  gap: var(--spacing-md);
}

.empty-state,
.complete-state {
  max-width: 800px;
  margin: 0 auto;
  background: var(--color-bg-card);
  border-radius: var(--radius-lg);
  padding: var(--spacing-xl);
  box-shadow: var(--shadow-md);
}

.review-card {
  max-width: 800px;
  margin: 0 auto;
  background: var(--color-bg-card);
  border-radius: var(--radius-xl);
  padding: var(--spacing-xl);
  box-shadow: var(--shadow-lg);
}

.word-section {
  text-align: center;
  margin-bottom: var(--spacing-lg);
}

.word {
  font-size: 48px;
  font-weight: bold;
  color: var(--color-text);
  margin: 0 0 var(--spacing-xs) 0;
}

.pronunciation {
  font-size: 20px;
  color: var(--color-text-muted);
  margin: 0 0 var(--spacing-md) 0;
}

.context {
  font-size: 16px;
  color: var(--color-text-secondary);
  font-style: italic;
  margin: 0;
  padding: var(--spacing-md);
  background: var(--color-bg-elevated);
  border-radius: var(--radius-md);
}

.reveal-section {
  text-align: center;
  padding: var(--spacing-xl) 0;
}

.hint {
  margin-top: var(--spacing-md);
  color: rgba(255, 255, 255, 0.8);
}

.answer-section {
  animation: fadeIn 0.3s ease;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.definitions {
  margin-bottom: var(--spacing-md);
}

.definitions h3,
.examples h3 {
  color: var(--color-accent);
  margin: 0 0 var(--spacing-sm) 0;
  font-size: 16px;
}

.definitions ul {
  margin: 0;
  padding-left: var(--spacing-lg);
}

.definitions li {
  font-size: 18px;
  color: var(--color-text);
  margin-bottom: var(--spacing-sm);
}

.examples {
  margin-bottom: var(--spacing-lg);
}

.example {
  font-size: 16px;
  color: var(--color-text-secondary);
  margin: var(--spacing-sm) 0;
  padding-left: var(--spacing-md);
  border-left: 3px solid var(--color-accent);
  font-style: italic;
}

.rating-buttons {
  text-align: center;
  padding-top: var(--spacing-md);
  border-top: 1px solid var(--color-bg-elevated);
}

.rating-prompt {
  color: var(--color-text-secondary);
  margin-bottom: var(--spacing-md);
  font-size: 16px;
}

.buttons {
  display: flex;
  gap: var(--spacing-sm);
  justify-content: center;
  flex-wrap: wrap;
}

.rating-btn {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: var(--spacing-md);
  height: auto;
  min-width: 100px;
}

.btn-label {
  font-weight: bold;
  font-size: 16px;
}

.btn-desc {
  font-size: 12px;
  opacity: 0.8;
  margin-top: 4px;
}

.rating-btn.forget {
  background: var(--color-error);
  border-color: var(--color-error);
  color: white;
}

.rating-btn.forget:hover {
  opacity: 0.9;
}

.rating-btn.hard {
  background: var(--color-warning);
  border-color: var(--color-warning);
  color: var(--color-text);
}

.rating-btn.hard:hover {
  opacity: 0.9;
}

.rating-btn.normal {
  background: var(--color-secondary);
  border-color: var(--color-secondary);
  color: var(--color-primary);
}

.rating-btn.normal:hover {
  opacity: 0.9;
}

.rating-btn.easy {
  background: var(--color-success);
  border-color: var(--color-success);
  color: white;
}

.rating-btn.easy:hover {
  opacity: 0.9;
}
</style>
