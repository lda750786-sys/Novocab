<template>
  <div class="novels-page">
    <!-- 顶部导航栏 -->
    <header class="header">
      <button class="header-btn" @click="$router.back()">
        <el-icon><ArrowLeft /></el-icon>
      </button>
      <h1 class="header-title">小说库</h1>
      <div class="header-spacer"></div>
    </header>

    <!-- 主内容区域 -->
    <main class="main-content">
      <!-- 搜索栏 -->
      <div class="search-bar">
        <el-icon><Search /></el-icon>
        <input
          v-model="searchQuery"
          type="text"
          placeholder="搜索小说..."
          class="search-input"
        />
      </div>

      <!-- 考试级别筛选 -->
      <div class="filter-section">
        <span class="filter-label">考试</span>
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
      </div>

      <!-- 题材筛选 -->
      <div class="filter-section">
        <span class="filter-label">题材</span>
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
      </div>

      <!-- 加载状态 -->
      <div v-if="loading" class="loading-state">
        <el-icon class="is-loading" size="32"><Loading /></el-icon>
      </div>

      <!-- 小说列表 -->
      <div v-else-if="filteredNovels.length > 0" class="novel-list">
        <div
          v-for="novel in filteredNovels"
          :key="novel.id"
          class="novel-card"
          @click="goToNovel(novel.id)"
        >
          <div
            class="novel-cover"
            :style="{ background: getNovelGradient(novel) }"
          >
            {{ novel.title.charAt(0) }}
          </div>
          <div class="novel-info">
            <h3 class="novel-title">{{ novel.title }}</h3>
            <p class="novel-author">{{ novel.author || '未知' }}</p>
            <div class="novel-meta">
              <span class="novel-level" :class="'level-' + novel.difficulty_level">
                {{ novel.difficulty_level }}
              </span>
              <span class="novel-words">{{ novel.word_count || 0 }}词</span>
            </div>
          </div>
        </div>
      </div>

      <!-- 空状态 -->
      <el-empty v-else description="暂无符合条件的小说" />
    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { novelApi } from '../api/services'
import { examFilters, genreFilters } from '../constants/filters'
import { ElMessage } from 'element-plus'
import { Search, ArrowLeft, Loading } from '@element-plus/icons-vue'

const router = useRouter()

const novels = ref([])
const loading = ref(false)
const searchQuery = ref('')
const selectedExam = ref('')
const selectedGenre = ref('')

const gradients = [
  'linear-gradient(135deg, #7cb083 0%, #5d6b52 100%)',
  'linear-gradient(135deg, #a8c4b8 0%, #7cb083 100%)',
  'linear-gradient(135deg, #5d6b52 0%, #7cb083 100%)',
  'linear-gradient(135deg, #7cb083 0%, #8fc49a 100%)'
]

const getNovelGradient = (novel) => {
  const index = novel.id % gradients.length
  return gradients[index]
}

const filteredNovels = computed(() => {
  return novels.value.filter(novel => {
    const matchSearch = !searchQuery.value ||
      novel.title.toLowerCase().includes(searchQuery.value.toLowerCase())
    return matchSearch
  })
})

const fetchNovels = async () => {
  loading.value = true
  try {
    const response = await novelApi.getNovels()
    novels.value = response.data
  } catch (error) {
    ElMessage.error('获取小说列表失败')
  } finally {
    loading.value = false
  }
}

const goToNovel = (id) => {
  router.push(`/novels/${id}`)
}

onMounted(() => {
  fetchNovels()
})
</script>

<style scoped>
.novels-page {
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
  padding: 20px 16px;
  padding-bottom: 100px;
}

/* 搜索栏 */
.search-bar {
  display: flex;
  align-items: center;
  gap: 12px;
  background: var(--color-bg-card);
  border-radius: var(--radius-lg);
  padding: 12px 16px;
  margin-bottom: 20px;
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

/* 筛选区域 */
.filter-section {
  margin-bottom: 16px;
}

.filter-label {
  font-size: 12px;
  color: var(--color-text-muted);
  text-transform: uppercase;
  letter-spacing: 1px;
  display: block;
  margin-bottom: 8px;
}

.filter-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.chip {
  padding: 6px 14px;
  background: var(--color-bg-card);
  color: var(--color-text-secondary);
  border-radius: 16px;
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.chip:active {
  transform: scale(0.95);
}

.chip.active {
  background: var(--color-accent);
  color: white;
}

/* 加载状态 */
.loading-state {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 50vh;
  color: var(--color-text-muted);
}

/* 小说列表 */
.novel-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.novel-card {
  display: flex;
  gap: 16px;
  background: var(--color-bg-card);
  border-radius: var(--radius-lg);
  padding: 16px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.novel-card:active {
  transform: scale(0.98);
}

.novel-cover {
  width: 72px;
  height: 96px;
  border-radius: var(--radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 24px;
  font-weight: 600;
  flex-shrink: 0;
}

.novel-info {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.novel-title {
  font-size: 16px;
  font-weight: 600;
  color: var(--color-text);
  margin: 0 0 4px 0;
}

.novel-author {
  font-size: 13px;
  color: var(--color-text-secondary);
  margin: 0 0 8px 0;
}

.novel-meta {
  display: flex;
  align-items: center;
  gap: 8px;
}

.novel-level {
  font-size: 11px;
  padding: 3px 8px;
  border-radius: 6px;
}

.level-A1, .level-A2 {
  background: var(--color-accent-light);
  color: var(--color-accent);
}

.level-B1, .level-B2 {
  background: rgba(168, 196, 184, 0.25);
  color: #5a7a6a;
}

.level-C1, .level-C2 {
  background: rgba(93, 107, 82, 0.1);
  color: var(--color-primary);
}

.novel-words {
  font-size: 12px;
  color: var(--color-text-muted);
}
</style>