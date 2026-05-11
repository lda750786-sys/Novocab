<template>
  <div class="novels-page">
    <!-- 顶部导航栏 -->
    <header class="header">
      <button class="header-btn">
        <el-icon><ArrowLeft /></el-icon>
      </button>
      <h1 class="header-title">小说库</h1>
      <button class="header-btn">
        <el-icon><Setting /></el-icon>
      </button>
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

      <!-- 分类标签 -->
      <div class="category-tags">
        <span
          v-for="cat in categories"
          :key="cat.value"
          class="category-tag"
          :class="{ active: selectedCategory === cat.value }"
          @click="selectedCategory = cat.value"
        >
          {{ cat.label }}
        </span>
      </div>

      <!-- 加载状态 -->
      <div v-if="loading" class="loading-state">
        <el-icon class="is-loading" size="32"><Loading /></el-icon>
      </div>

      <!-- 小说列表 -->
      <div v-else class="novel-list">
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
            <p class="novel-desc">{{ novel.description || '暂无描述' }}</p>
            <div class="novel-meta">
              <span class="novel-level" :class="'level-' + novel.difficulty_level">
                {{ novel.difficulty_level }}
              </span>
              <span class="novel-words">{{ novel.word_count || 0 }}词</span>
            </div>
          </div>
        </div>

        <el-empty v-if="!filteredNovels.length" description="暂无小说" />
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { novelApi } from '../api/services'
import { ElMessage } from 'element-plus'
import { Search, ArrowLeft, Setting, Loading } from '@element-plus/icons-vue'

const router = useRouter()

const novels = ref([])
const loading = ref(false)
const searchQuery = ref('')
const selectedCategory = ref('')

const categories = [
  { label: '全部', value: '' },
  { label: '经典文学', value: 'classic' },
  { label: '科幻小说', value: 'sci-fi' },
  { label: '悬疑推理', value: 'mystery' }
]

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
    const matchCategory = !selectedCategory.value
    return matchSearch && matchCategory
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

/* 搜索栏 */
.search-bar {
  display: flex;
  align-items: center;
  gap: 12px;
  background: var(--color-bg-card);
  border-radius: var(--radius-xl);
  padding: 12px 16px;
  margin-bottom: 16px;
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

/* 分类标签 */
.category-tags {
  display: flex;
  gap: 8px;
  overflow-x: auto;
  padding-bottom: 8px;
  margin-bottom: 16px;
}

.category-tag {
  padding: 8px 16px;
  border-radius: 20px;
  font-size: 14px;
  white-space: nowrap;
  background: var(--color-bg-elevated);
  color: var(--color-text-secondary);
  cursor: pointer;
  transition: all 0.2s ease;
}

.category-tag.active {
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
  transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
  box-shadow: var(--shadow-sm);
}

.novel-card:hover {
  box-shadow: var(--shadow-md);
  transform: translateY(-4px);
}

.novel-card:active {
  transform: scale(0.98);
}

.novel-cover {
  width: 80px;
  height: 110px;
  border-radius: var(--radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 28px;
  font-weight: bold;
  flex-shrink: 0;
}

.novel-info {
  flex: 1;
  min-width: 0;
}

.novel-title {
  font-size: 16px;
  font-weight: bold;
  color: var(--color-text);
  margin: 0 0 4px 0;
}

.novel-author {
  font-size: 14px;
  color: var(--color-text-secondary);
  margin: 0 0 8px 0;
}

.novel-desc {
  font-size: 13px;
  color: var(--color-text-muted);
  margin: 0 0 8px 0;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.novel-meta {
  display: flex;
  align-items: center;
  gap: 8px;
}

.novel-level {
  font-size: 12px;
  padding: 2px 8px;
  border-radius: 8px;
}

.level-A1, .level-A2 {
  background: rgba(124, 176, 131, 0.15);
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