<template>
  <div class="reading-page">
    <!-- 顶部导航 -->
    <header class="header">
      <button class="header-btn" @click="$router.back()">
        <el-icon><ArrowLeft /></el-icon>
      </button>
      <h1 class="header-title">{{ chapter?.title || '阅读' }}</h1>
      <div class="header-spacer"></div>
    </header>

    <!-- 加载状态 -->
    <div v-if="loading" class="loading-state">
      <el-icon class="is-loading" size="32"><Loading /></el-icon>
    </div>

    <!-- 阅读内容 -->
    <main v-else-if="chapter" class="main-content">
      <!-- 章节标题 -->
      <div class="chapter-header">
        <p class="chapter-number">CHAPTER {{ chapter.chapter_order || '' }}</p>
        <h1 class="chapter-title">{{ chapter.title }}</h1>
      </div>

      <!-- 中英对照段落 -->
      <div
        v-for="(para, index) in paragraphs"
        :key="index"
        class="passage-block"
      >
        <p class="text-en" v-html="highlightText(para.en)"></p>
        <p class="text-cn">{{ para.cn }}</p>
      </div>

      <!-- 开始练习 -->
      <button class="practice-btn" @click="startPractice">
        <el-icon><VideoPlay /></el-icon>
        开始练习
      </button>

      <!-- 重点词汇 -->
      <div class="vocab-section">
        <h3 class="vocab-title">
          <el-icon><Reading /></el-icon>
          重点词汇
        </h3>
        <div class="vocab-grid">
          <div
            v-for="word in chapter.words"
            :key="word.english"
            class="vocab-card"
          >
            <div class="vocab-card-header">
              <span class="word-en">{{ word.english }}</span>
              <button class="audio-btn" @click="playAudio(word.english)">
                <el-icon><VideoPlay /></el-icon>
              </button>
            </div>
            <span class="word-cn">{{ word.chinese }}</span>
          </div>
        </div>
      </div>
    </main>

    <!-- 底部导航 -->
    <nav class="bottom-nav">
      <button class="nav-btn" @click="prevChapter" :disabled="!canPrev">
        <el-icon><ArrowLeft /></el-icon>
        <span>上一章</span>
      </button>
      <div class="nav-progress">
        <span class="progress-text">{{ currentChapter }} / {{ totalChapters }}</span>
        <div class="progress-bar">
          <div class="progress-fill" :style="{ width: progressPercent + '%' }"></div>
        </div>
      </div>
      <button class="nav-btn" @click="nextChapter" :disabled="!canNext">
        <span>下一章</span>
        <el-icon><ArrowRight /></el-icon>
      </button>
    </nav>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { novelApi } from '../api/services'
import { ElMessage } from 'element-plus'
import { ArrowLeft, ArrowRight, Loading, VideoPlay, Reading } from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()

const chapter = ref(null)
const loading = ref(false)
const currentChapter = ref(1)
const totalChapters = ref(1)

const canPrev = computed(() => currentChapter.value > 1)
const canNext = computed(() => currentChapter.value < totalChapters.value)
const progressPercent = computed(() => (currentChapter.value / totalChapters.value) * 100)

// 将内容解析为中英对照段落（支持新旧格式）
const paragraphs = computed(() => {
  // 新格式：paragraphs 数组
  if (chapter.value?.paragraphs && Array.isArray(chapter.value.paragraphs)) {
    return chapter.value.paragraphs.map(p => ({
      en: p.english?.replace(/\*\*(.+?)\*\*/g, '<span class="vocab-inline" data-word="$1">$1</span>') || '',
      cn: p.chinese || ''
    }))
  }
  // 旧格式：content_en / content_zh 字符串
  if (!chapter.value?.content_en || !chapter.value?.content_zh) return []

  const enParas = chapter.value.content_en.split('\n').filter(p => p.trim())
  const zhParas = chapter.value.content_zh.split('\n').filter(p => p.trim())

  return enParas.map((en, i) => ({
    en: en.replace(/\*\*(.+?)\*\*/g, '<span class="vocab-inline" data-word="$1">$1</span>'),
    cn: zhParas[i] || ''
  }))
})

// 高亮英文重点词汇
const highlightText = (text) => {
  if (!chapter.value?.words) return text
  let result = text
  chapter.value.words.forEach(w => {
    const regex = new RegExp(`\\b(${w.english})\\b`, 'gi')
    result = result.replace(regex, `<span class="vocab-inline" data-word="${w.english}">$1</span>`)
  })
  return result
}

const fetchChapter = async () => {
  loading.value = true
  try {
    const novelId = route.params.novelId
    const chapterId = route.params.chapterId
    const res = await novelApi.getChapter(novelId, chapterId)
    chapter.value = res.data
    if (route.query.accuracy) {
      accuracy.value = parseInt(route.query.accuracy)
    }
    // 获取章节列表以计算进度
    const listRes = await novelApi.getChapterList(novelId)
    totalChapters.value = listRes.data?.length || 1
    currentChapter.value = chapter.value.chapter_order || 1
  } catch (error) {
    ElMessage.error('获取章节详情失败')
  } finally {
    loading.value = false
  }
}

const accuracy = ref(null)

const playAudio = (word) => {
  const audioUrl = `https://dict.youdao.com/dictvoice?audio=${encodeURIComponent(word)}&type=1`
  const audio = new Audio(audioUrl)
  audio.play().catch(() => {
    ElMessage.warning('播放失败')
  })
}

const startPractice = () => {
  const novelId = route.params.novelId
  const chapterId = route.params.chapterId
  router.push(`/practice/${novelId}/${chapterId}`)
}

const prevChapter = () => {
  if (!canPrev.value) return
  // TODO: 导航到上一章
  ElMessage.info('上一章')
}

const nextChapter = () => {
  if (!canNext.value) return
  // TODO: 导航到下一章
  ElMessage.info('下一章')
}

onMounted(() => {
  fetchChapter()
})
</script>

<style scoped>
.reading-page {
  min-height: 100vh;
  background: var(--color-paper-bg);
  padding-bottom: 80px;
}

.header {
  position: sticky;
  top: 0;
  z-index: 40;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  background: linear-gradient(to bottom, var(--color-paper-bg) 60%, transparent);
}

.header-title {
  font-size: 15px;
  font-weight: 500;
  color: var(--color-ink-secondary);
  margin: 0;
}

.header-btn {
  background: none;
  border: none;
  padding: 8px;
  cursor: pointer;
  color: var(--color-ink-secondary);
  border-radius: var(--radius-md);
}

.header-btn:hover {
  background: var(--color-paper-edge);
}

.header-spacer {
  width: 36px;
}

.loading-state {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 50vh;
  color: var(--color-ink-muted);
}

.main-content {
  max-width: 680px;
  margin: 0 auto;
  padding: 0 20px;
}

/* 章节标题 */
.chapter-header {
  text-align: center;
  margin-bottom: 24px;
  padding-top: 10px;
}

.chapter-number {
  font-size: 11px;
  color: var(--color-ink-muted);
  letter-spacing: 2px;
  margin-bottom: 6px;
}

.chapter-title {
  font-size: 18px;
  font-weight: 600;
  color: var(--color-ink-primary);
  letter-spacing: 2px;
}

/* 中英对照段落 */
.passage-block {
  margin-bottom: 20px;
}

.text-en {
  font-family: 'Source Serif 4', 'EB Garamond', Georgia, serif;
  font-size: 16px;
  line-height: 1.75;
  color: var(--color-ink-primary);
  text-align: justify;
  margin-bottom: 10px;
}

.text-en :deep(.vocab-inline) {
  color: var(--color-ink-vocabulary);
  border-bottom: 1px dashed var(--color-gold);
  cursor: pointer;
}

.text-en :deep(.vocab-inline):hover {
  background: rgba(212, 168, 83, 0.15);
  border-radius: 2px;
}

.text-cn {
  font-size: 14px;
  line-height: 1.75;
  color: var(--color-ink-secondary);
  text-align: justify;
}

/* 开始练习按钮 */
.practice-btn {
  width: 100%;
  padding: 15px;
  background: linear-gradient(135deg, var(--color-gold) 0%, var(--color-ink-vocabulary) 100%);
  color: white;
  border: none;
  border-radius: var(--radius-lg);
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  margin: 28px 0;
  box-shadow: 0 4px 16px rgba(196, 125, 44, 0.3);
  transition: all 0.2s ease;
}

.practice-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(196, 125, 44, 0.4);
}

.practice-btn:active {
  transform: scale(0.98);
}

/* 重点词汇 */
.vocab-section {
  margin-top: 24px;
  padding-top: 20px;
  border-top: 1px solid var(--color-paper-edge);
}

.vocab-title {
  font-size: 14px;
  font-weight: 600;
  color: var(--color-ink-secondary);
  margin-bottom: 14px;
  display: flex;
  align-items: center;
  gap: 6px;
}

.vocab-grid {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.vocab-card {
  background: var(--color-paper-card);
  border-radius: var(--radius-md);
  padding: 12px 14px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
  display: flex;
  align-items: center;
  gap: 10px;
}

.vocab-card-header {
  display: flex;
  align-items: center;
  gap: 8px;
  flex: 1;
}

.word-en {
  font-family: 'Source Serif 4', Georgia, serif;
  font-size: 15px;
  font-style: italic;
  color: var(--color-ink-vocabulary);
}

.audio-btn {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: var(--color-gold);
  border: none;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  transition: all 0.15s ease;
  flex-shrink: 0;
}

.audio-btn:hover {
  transform: scale(1.08);
  background: var(--color-ink-vocabulary);
}

.word-cn {
  font-size: 12px;
  color: var(--color-ink-secondary);
  flex: 1;
  text-align: right;
}

/* 底部导航 */
.bottom-nav {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  padding: 10px 20px calc(10px + env(safe-area-inset-bottom, 0));
  background: var(--color-paper-bg);
  border-top: 1px solid var(--color-paper-edge);
  display: flex;
  align-items: center;
  justify-content: space-between;
  z-index: 90;
}

.nav-btn {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 3px;
  padding: 8px 14px;
  background: none;
  border: none;
  cursor: pointer;
  color: var(--color-ink-muted);
  font-size: 10px;
  border-radius: var(--radius-md);
}

.nav-btn:hover:not(:disabled) {
  background: var(--color-paper-edge);
  color: var(--color-ink-secondary);
}

.nav-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.nav-progress {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
}

.progress-text {
  font-size: 11px;
  color: var(--color-ink-muted);
}

.progress-bar {
  width: 100px;
  height: 2px;
  background: var(--color-paper-edge);
  border-radius: 1px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: var(--color-gold);
  border-radius: 1px;
  transition: width 0.3s ease;
}
</style>