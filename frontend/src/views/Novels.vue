<template>
  <div class="novels-page">
    <!-- 顶部问候语 -->
    <header class="header-greeting">
      <h1 class="greeting-title">Hey, Anson!</h1>
    </header>

    <!-- 主内容区域 -->
    <main class="main-content">
      <!-- 搜索栏 -->
      <div class="search-bar">
        <el-icon class="search-icon"><Search /></el-icon>
        <input
          v-model="searchQuery"
          type="text"
          placeholder="搜索小说..."
          class="search-input"
        />
      </div>

      <!-- 加载状态 -->
      <div v-if="loading" class="loading-state">
        <el-icon class="is-loading" size="32"><Loading /></el-icon>
      </div>

      <template v-else>
        <!-- 正在阅读 section -->
        <section v-if="inProgressNovels.length > 0" class="section">
          <h2 class="section-title">正在阅读</h2>
          <div class="carousel-track">
            <div
              v-for="novel in inProgressNovels"
              :key="novel.id"
              class="reading-card"
              @click="goToNovel(novel.id)"
            >
              <div class="card-left">
                <div
                  class="book-cover"
                  :style="{ background: getNovelGradient(novel) }"
                >
                  <span class="cover-letter">{{ novel.title.charAt(0) }}</span>
                </div>
              </div>
              <div class="card-right">
                <h3 class="book-title">{{ novel.title }}</h3>
                <p class="book-author">{{ novel.author || '未知' }}</p>
                <div class="progress-row">
                  <div class="progress-container">
                    <div class="progress-bar">
                      <div class="progress-fill" :style="{ width: getReadingProgress(novel) + '%' }"></div>
                    </div>
                    <span class="progress-text">{{ getReadingProgress(novel) }}%</span>
                  </div>
                  <button class="continue-btn">Continue</button>
                </div>
              </div>
            </div>
          </div>
          <div class="carousel-indicators">
            <span
              v-for="(_, index) in inProgressNovels"
              :key="index"
              class="indicator"
              :class="{ active: currentCarouselIndex === index }"
              @click="scrollToCard(index)"
            ></span>
          </div>
        </section>

        <!-- 推荐阅读 section -->
        <section class="section">
          <h2 class="section-title">推荐阅读</h2>
          <div class="recommend-list">
            <div
              v-for="novel in filteredNovels"
              :key="novel.id"
              class="recommend-card"
              @click="goToNovel(novel.id)"
            >
              <div class="recommend-cover" :style="{ background: getNovelGradient(novel) }">
                <span class="cover-letter-sm">{{ novel.title.charAt(0) }}</span>
              </div>
              <div class="recommend-info">
                <h3 class="recommend-title">{{ novel.title }}</h3>
                <div class="recommend-tags">
                  <span class="tag">{{ getExamLabel(novel.exam_type) }}</span>
                  <span class="tag" v-if="novel.genre">{{ novel.genre }}</span>
                </div>
              </div>
            </div>
          </div>
        </section>
      </template>

      <!-- 空状态 -->
      <el-empty v-if="!loading && filteredNovels.length === 0" description="暂无符合条件的小说" />
    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { novelApi } from '../api/services'
import { examFilters } from '../constants/filters'
import { ElMessage } from 'element-plus'
import { Search, Loading } from '@element-plus/icons-vue'

const router = useRouter()

const novels = ref([])
const loading = ref(false)
const searchQuery = ref('')
const currentCarouselIndex = ref(0)

const gradients = [
  'linear-gradient(135deg, #7cb083 0%, #5d6b52 100%)',
  'linear-gradient(135deg, #8fb89a 0%, #6d8b70 100%)',
  'linear-gradient(135deg, #95c4a8 0%, #6d9a7d 100%)',
  'linear-gradient(135deg, #a8ceb0 0%, #7cb083 100%)'
]

const getNovelGradient = (novel) => {
  const index = novel.id % gradients.length
  return gradients[index]
}

const inProgressNovels = computed(() => {
  return novels.value.slice(0, 2)
})

const getReadingProgress = (novel) => {
  return Math.floor(Math.random() * 60 + 20)
}

const getExamLabel = (examType) => {
  const exam = examFilters.find(e => e.value === examType)
  return exam ? exam.label : examType || '其他'
}

const filteredNovels = computed(() => {
  let result = novels.value
  if (searchQuery.value) {
    result = result.filter(novel =>
      novel.title.toLowerCase().includes(searchQuery.value.toLowerCase())
    )
  }
  return result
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

const scrollToCard = (index) => {
  const track = document.querySelector('.carousel-track')
  if (track) {
    const cardWidth = track.querySelector('.reading-card')?.offsetWidth + 14 || 300
    track.scrollTo({ left: index * cardWidth, behavior: 'smooth' })
    currentCarouselIndex.value = index
  }
}

onMounted(() => {
  fetchNovels()

  // Add carousel scroll listener
  setTimeout(() => {
    const track = document.querySelector('.carousel-track')
    if (track) {
      track.addEventListener('scroll', () => {
        const cardWidth = track.querySelector('.reading-card')?.offsetWidth + 14 || 300
        const newIndex = Math.round(track.scrollLeft / cardWidth)
        currentCarouselIndex.value = newIndex
      })
    }
  }, 100)
})
</script>

<style scoped>
.novels-page {
  min-height: 100vh;
  background: #f5f1eb;
  max-width: 100%;
  overflow-x: hidden;
}

/* 顶部问候语 - 使用衬线字体增加文学气息 */
.header-greeting {
  padding: 20px 20px 8px;
  background: #f5f1eb;
}

.greeting-title {
  font-family: 'Merriweather', 'Noto Serif SC', Georgia, 'Times New Roman', serif;
  font-size: clamp(24px, 6vw, 32px);
  font-weight: 700;
  color: #2d2a26;
  margin: 0;
  line-height: 1.2;
  letter-spacing: -0.02em;
}

/* 主内容区域 */
.main-content {
  padding: 0 16px 100px;
  max-width: 100%;
}

/* 搜索栏 */
.search-bar {
  display: flex;
  align-items: center;
  gap: 12px;
  background: rgba(255, 255, 255, 0.9);
  border-radius: 12px;
  padding: 14px 16px;
  margin: 8px 0 20px;
  box-shadow: 0 2px 8px rgba(93, 107, 82, 0.08);
  backdrop-filter: blur(10px);
}

.search-icon {
  color: #8b9a84;
  font-size: 18px;
}

.search-input {
  flex: 1;
  background: transparent;
  border: none;
  outline: none;
  font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
  font-size: 15px;
  color: #2d2a26;
}

.search-input::placeholder {
  color: #b5b0a8;
}

/* 加载状态 */
.loading-state {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 50vh;
  color: #9c9790;
}

/* 正在阅读 section */
.section {
  margin-bottom: 28px;
  overflow: hidden;
}

.section-title {
  font-family: 'Merriweather', 'Noto Serif SC', Georgia, serif;
  font-size: 17px;
  font-weight: 700;
  color: #3d3a36;
  margin: 0 0 14px 0;
  letter-spacing: 0.02em;
}

/* 正在阅读 - 大卡片样式 */
.reading-card {
  flex: 0 0 calc(100vw - 40px);
  max-width: 400px;
  scroll-snap-align: center;
  display: flex;
  background: linear-gradient(135deg, #c6d588 0%, #d4e0a8 100%);
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 3px 12px rgba(93, 107, 82, 0.1);
  cursor: pointer;
  transition: transform 0.25s ease, box-shadow 0.25s ease;
  border: 1px solid rgba(124, 176, 131, 0.3);
}

.reading-card:hover {
  transform: translateY(-3px);
  box-shadow: 0 6px 20px rgba(93, 107, 82, 0.15);
}

.reading-card:active {
  transform: scale(0.985);
}

.card-left {
  padding: 14px;
  display: flex;
  align-items: center;
  flex-shrink: 0;
}

.book-cover {
  width: 75px;
  height: 105px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4px 12px rgba(0,0,0,0.12);
}

.cover-letter {
  color: white;
  font-family: 'Merriweather', serif;
  font-size: 32px;
  font-weight: 700;
  text-shadow: 0 2px 4px rgba(0,0,0,0.15);
}

.card-right {
  flex: 1;
  padding: 16px 14px 16px 0;
  display: flex;
  flex-direction: column;
  justify-content: center;
  min-width: 0;
}

.progress-row {
  display: flex;
  align-items: center;
  gap: 12px;
  width: 100%;
}

.book-title {
  font-family: 'Merriweather', 'Noto Serif SC', Georgia, 'Times New Roman', serif;
  font-size: 15px;
  font-weight: 600;
  color: #2d2a26;
  margin: 0 0 3px 0;
  line-height: 1.3;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.book-author {
  font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
  font-size: 12px;
  color: #8b9a84;
  margin: 0 0 12px 0;
}

.progress-container {
  display: flex;
  align-items: center;
  gap: 10px;
  flex: 1;
  min-width: 0;
}

.progress-bar {
  flex: 1;
  height: 5px;
  background: rgba(230, 148, 57, 0.2);
  border-radius: 3px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #e69439 0%, #f0a850 100%);
  border-radius: 3px;
  transition: width 0.4s ease;
}

.progress-text {
  font-family: 'Plus Jakarta Sans', sans-serif;
  font-size: 11px;
  font-weight: 600;
  color: #e69439;
  min-width: 34px;
}

.continue-btn {
  background: linear-gradient(135deg, #e69439 0%, #f0a850 100%);
  color: white;
  border: none;
  border-radius: 18px;
  padding: 8px 20px;
  font-family: 'Plus Jakarta Sans', sans-serif;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
  align-self: flex-start;
  transition: background 0.2s ease, transform 0.15s ease;
  letter-spacing: 0.03em;
  flex-shrink: 0;
}

.continue-btn:hover {
  background: linear-gradient(135deg, #d8852a 0%, #e69439 100%);
}

.continue-btn:active {
  transform: scale(0.93);
}

/* 轮播样式 */
.carousel-track {
  display: flex;
  gap: 14px;
  overflow-x: auto;
  scroll-snap-type: x mandatory;
  scroll-behavior: smooth;
  padding: 8px 20px 16px;
  -ms-overflow-style: none;
  scrollbar-width: none;
}

.carousel-track::-webkit-scrollbar {
  display: none;
}

.carousel-indicators {
  display: flex;
  justify-content: center;
  gap: 8px;
  padding-top: 4px;
}

.indicator {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: rgba(201, 168, 108, 0.3);
  transition: all 0.3s ease;
  cursor: pointer;
}

.indicator.active {
  width: 24px;
  border-radius: 4px;
  background: #e69439;
}

/* 推荐阅读 - 列表样式 */
.recommend-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.recommend-card {
  display: flex;
  gap: 12px;
  background: linear-gradient(135deg, #e8f0e8 0%, #f0f7f0 100%);
  border-radius: 12px;
  padding: 10px;
  cursor: pointer;
  transition: transform 0.2s ease;
  border: 1px solid rgba(124, 176, 131, 0.15);
  box-shadow: 0 2px 8px rgba(93, 107, 82, 0.06);
}

.recommend-card:active {
  transform: scale(0.98);
}

.recommend-cover {
  width: 52px;
  height: 72px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.cover-letter-sm {
  color: white;
  font-family: 'Merriweather', serif;
  font-size: 22px;
  font-weight: 700;
}

.recommend-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
  min-width: 0;
}

.recommend-title {
  font-family: 'Merriweather', 'Noto Serif SC', Georgia, 'Times New Roman', serif;
  font-size: 14px;
  font-weight: 600;
  color: #2d2a26;
  margin: 0 0 6px 0;
  line-height: 1.3;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.recommend-tags {
  display: flex;
  gap: 5px;
}

.tag {
  font-family: 'Plus Jakarta Sans', sans-serif;
  font-size: 10px;
  padding: 3px 9px;
  border-radius: 10px;
  background: rgba(124, 176, 131, 0.15);
  color: #5d6b52;
  font-weight: 500;
}

/* 响应式适配 */
@media (max-width: 380px) {
  .greeting-title {
    font-size: 22px;
  }

  .book-cover {
    width: 65px;
    height: 95px;
  }

  .book-title {
    font-size: 14px;
  }

  .continue-btn {
    padding: 7px 20px;
    font-size: 11px;
  }
}

@media (min-width: 768px) {
  .main-content {
    max-width: 600px;
    margin: 0 auto;
    padding: 0 24px 100px;
  }

  .reading-card {
    margin-bottom: 18px;
  }

  .book-cover {
    width: 90px;
    height: 125px;
  }

  .cover-letter {
    font-size: 38px;
  }

  .section-title {
    font-size: 19px;
  }
}

@media (min-width: 1024px) {
  .main-content {
    max-width: 800px;
  }

  .reading-card {
    flex-direction: row;
  }

  .recommend-list {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 14px;
  }
}
</style>