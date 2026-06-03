<template>
  <div class="practice-page">
    <!-- 顶部导航 -->
    <header class="header">
      <button class="header-btn" @click="$router.back()">
        <el-icon><ArrowLeft /></el-icon>
      </button>
      <h1 class="header-title">{{ chapter?.title || '练习' }}</h1>
      <div class="header-spacer"></div>
    </header>

    <!-- 加载状态 -->
    <div v-if="loading" class="loading-state">
      <el-icon class="is-loading" size="32"><Loading /></el-icon>
    </div>

    <!-- 练习内容 -->
    <main v-else-if="chapter" class="main-content">
      <!-- 英文原文 - 挖空版 -->
      <div class="content-section english-section">
        <div class="section-label">请填写划线单词</div>
        <p class="content-text" v-html="blankedText"></p>
      </div>

      <!-- 用户输入区域 -->
      <div class="input-section">
        <div class="word-inputs">
          <div
            v-for="(word, index) in practiceWords"
            :key="index"
            class="input-item"
          >
            <span class="word-index">{{ index + 1 }}.</span>
            <el-input
              v-model="userAnswers[index]"
              :placeholder="word.hint"
              class="word-input"
              @keyup.enter="nextInput(index)"
            />
          </div>
        </div>
      </div>

      <!-- 中文翻译 -->
      <div class="content-section chinese-section">
        <div class="section-label">中文翻译（参考）</div>
        <p class="content-text" v-html="highlightedChinese"></p>
      </div>

      <!-- 提交按钮 -->
      <button class="submit-btn" @click="submitPractice" :disabled="submitted">
        {{ submitted ? '已提交' : '提交答案' }}
      </button>

      <!-- 结果显示 -->
      <div v-if="submitted" class="result-section">
        <div class="result-card">
          <div class="result-header">
            <span class="result-label">正确率</span>
            <span class="result-value">{{ accuracy }}%</span>
          </div>
          <div class="result-stats">
            <span class="stat-item correct">答对 {{ correctCount }} 个</span>
            <span class="stat-item wrong">答错 {{ wrongCount }} 个</span>
          </div>
        </div>

        <!-- 错词列表 -->
        <div v-if="wrongWords.length > 0" class="wrong-words-section">
          <div class="section-label">错词本（自动添加）</div>
          <div class="wrong-word-list">
            <div v-for="item in wrongWords" :key="item.word" class="wrong-word-item">
              <div class="wrong-word-main">
                <span class="wrong-word-en">{{ item.word }}</span>
                <button class="sound-btn" @click="playAudio(item.word)">
                  <el-icon><VideoPlay /></el-icon>
                </button>
              </div>
              <div class="wrong-word-zh">{{ item.chinese }}</div>
            </div>
          </div>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { novelApi, chapterStatsApi } from '../api/services'
import { ElMessage } from 'element-plus'
import { ArrowLeft, Loading, VideoPlay } from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()

const chapter = ref(null)
const loading = ref(false)
const submitted = ref(false)
const userAnswers = ref([])
const correctCount = ref(0)
const wrongCount = ref(0)
const wrongWords = ref([])

// 提取要练习的单词
const practiceWords = computed(() => {
  if (!chapter.value?.words) return []
  return chapter.value.words.map(w => ({
    word: w.english.toLowerCase(),
    chinese: w.chinese,
    phonetic: w.phonetic
  }))
})

// 将英文原文中的 **word** 替换为填空
const blankedText = computed(() => {
  if (!chapter.value?.content_en) return ''
  return chapter.value.content_en.replace(/\*\*(.+?)\*\*/g, (match, word) => {
    return `<span class="blank-word">________</span>`
  })
})

// 中文翻译高亮
const highlightedChinese = computed(() => {
  if (!chapter.value?.content_zh) return ''
  return chapter.value.content_zh.replace(/\*\*(.+?)\*\*/g, (match, word) => {
    return `<span class="bold-word">${word}</span>`
  })
})

// 正确率
const accuracy = computed(() => {
  if (practiceWords.value.length === 0) return 0
  return Math.round((correctCount.value / practiceWords.value.length) * 100)
})

const fetchChapter = async () => {
  loading.value = true
  try {
    const novelId = route.params.novelId
    const chapterId = route.params.chapterId
    const res = await novelApi.getChapter(novelId, chapterId)
    chapter.value = res.data
    // 初始化输入框
    userAnswers.value = new Array(chapter.value.words.length).fill('')
  } catch (error) {
    ElMessage.error('获取章节详情失败')
  } finally {
    loading.value = false
  }
}

const nextInput = (index) => {
  // 回车跳到下一个输入框
  if (index < userAnswers.value.length - 1) {
    const inputs = document.querySelectorAll('.word-input input')
    if (inputs[index + 1]) {
      inputs[index + 1].focus()
    }
  }
}

const submitPractice = () => {
  if (submitted.value) return

  correctCount.value = 0
  wrongCount.value = 0
  wrongWords.value = []

  practiceWords.value.forEach((word, index) => {
    const userAnswer = (userAnswers.value[index] || '').trim().toLowerCase()
    if (userAnswer === word.word.toLowerCase()) {
      correctCount.value++
    } else {
      wrongCount.value++
      wrongWords.value.push({
        word: word.word,
        chinese: word.chinese,
        phonetic: word.phonetic,
        userAnswer: userAnswers.value[index] || ''
      })
    }
  })

  submitted.value = true

  // 保存章节统计信息
  saveChapterStats()

  if (correctCount.value === practiceWords.value.length) {
    ElMessage.success('太棒了！全部正确！')
  } else if (correctCount.value > practiceWords.value.length / 2) {
    ElMessage.info(`不错！正确率 ${accuracy.value}%`)
  } else {
    ElMessage.warning(`正确率 ${accuracy.value}%，继续加油！`)
  }
}

const saveChapterStats = async () => {
  if (!chapter.value) return
  try {
    const novelId = route.params.novelId
    const chapterId = route.params.chapterId
    const paragraphCount = chapter.value.content_en
      ? chapter.value.content_en.split('\n').filter(p => p.trim()).length
      : 0
    await chapterStatsApi.update(novelId, chapterId, {
      paragraph_count: paragraphCount,
      vocab_count: chapter.value.words?.length || 0,
      accuracy: accuracy.value
    })
  } catch (error) {
    console.log('保存章节统计失败', error)
  }
}

const playAudio = (word) => {
  const audioUrl = `https://dict.youdao.com/dictvoice?audio=${encodeURIComponent(word)}&type=1`
  const audio = new Audio(audioUrl)
  audio.play().catch(err => {
    ElMessage.warning('播放失败，请检查网络')
  })
}

onMounted(() => {
  fetchChapter()
})
</script>

<style scoped>
.practice-page {
  min-height: 100vh;
  background: var(--color-bg);
}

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

.loading-state {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 50vh;
  color: var(--color-text-muted);
}

.main-content {
  padding: 20px 16px;
  padding-bottom: 100px;
}

.content-section {
  background: var(--color-bg-card);
  border-radius: var(--radius-lg);
  padding: 18px 20px;
  margin-bottom: 16px;
}

.section-label {
  font-size: 12px;
  color: var(--color-text-muted);
  text-transform: uppercase;
  letter-spacing: 1px;
  margin-bottom: 12px;
}

.content-text {
  font-size: 15px;
  line-height: 1.8;
  color: var(--color-text);
  margin: 0;
}

.content-text :deep(.blank-word) {
  display: inline-block;
  min-width: 60px;
  border-bottom: 2px solid var(--color-accent);
  color: var(--color-accent);
  font-weight: 600;
  text-align: center;
  margin: 0 4px;
}

.content-text :deep(.bold-word) {
  font-weight: 600;
  color: var(--color-accent);
}

.input-section {
  background: var(--color-bg-card);
  border-radius: var(--radius-lg);
  padding: 18px 20px;
  margin-bottom: 16px;
}

.word-inputs {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.input-item {
  display: flex;
  align-items: center;
  gap: 12px;
}

.word-index {
  font-size: 14px;
  color: var(--color-text-muted);
  width: 24px;
  flex-shrink: 0;
}

.word-input {
  flex: 1;
}

.word-input :deep(.el-input__wrapper) {
  border-radius: var(--radius-md);
}

.submit-btn {
  width: 100%;
  padding: 14px;
  background: var(--color-accent);
  color: white;
  border: none;
  border-radius: var(--radius-lg);
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s;
  box-shadow: 0 4px 14px rgba(124, 176, 131, 0.35);
  margin-bottom: 16px;
}

.submit-btn:active {
  transform: scale(0.98);
  opacity: 0.9;
}

.submit-btn:disabled {
  background: var(--color-text-muted);
  cursor: not-allowed;
}

.result-section {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.result-card {
  background: var(--color-bg-card);
  border-radius: var(--radius-lg);
  padding: 20px;
  text-align: center;
}

.result-header {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}

.result-label {
  font-size: 14px;
  color: var(--color-text-secondary);
}

.result-value {
  font-size: 36px;
  font-weight: 700;
  color: var(--color-accent);
}

.result-stats {
  display: flex;
  justify-content: center;
  gap: 24px;
}

.stat-item {
  font-size: 13px;
}

.stat-item.correct {
  color: var(--color-success, #7cb083);
}

.stat-item.wrong {
  color: var(--color-error, #d4a5a5);
}

.wrong-words-section {
  background: var(--color-bg-card);
  border-radius: var(--radius-lg);
  padding: 18px 20px;
}

.wrong-word-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.wrong-word-item {
  padding: 12px 0;
  border-bottom: 1px solid var(--color-bg-elevated);
}

.wrong-word-item:last-child {
  border-bottom: none;
}

.wrong-word-main {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 4px;
}

.wrong-word-en {
  font-size: 16px;
  font-weight: 600;
  color: var(--color-text);
}

.sound-btn {
  background: rgba(124, 176, 131, 0.15);
  border: none;
  border-radius: 50%;
  width: 28px;
  height: 28px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  color: var(--color-accent);
  transition: all 0.2s;
}

.sound-btn:active {
  transform: scale(0.9);
}

.wrong-word-zh {
  font-size: 14px;
  color: var(--color-text-secondary);
}
</style>