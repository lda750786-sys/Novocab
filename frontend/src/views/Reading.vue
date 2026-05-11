<template>
  <div class="reading-page">
    <div class="reading-header">
      <el-page-header @back="goBack" :content="chapter?.title || '阅读'" />
      <div class="header-actions">
        <el-button @click="showVocabDialog = true">
          <el-icon><Collection /></el-icon>
          生词本
        </el-button>
      </div>
    </div>

    <div class="reading-content" v-if="chapter" ref="contentRef">
      <div class="chapter-title">{{ chapter.title }}</div>
      <div class="chapter-text" v-html="highlightedContent"></div>
    </div>

    <div class="reading-footer">
      <el-button @click="prevChapter" :disabled="!hasPrevChapter">
        <el-icon><ArrowLeft /></el-icon>
        上一章
      </el-button>
      <span class="chapter-info">第 {{ chapter?.chapter_number }} / {{ totalChapters }} 章</span>
      <el-button @click="nextChapter" :disabled="!hasNextChapter">
        下一章
        <el-icon><ArrowRight /></el-icon>
      </el-button>
    </div>

    <el-dialog v-model="showVocabDialog" title="查询单词" width="500px">
      <el-input
        v-model="wordQuery"
        placeholder="输入或点击文中单词查询"
        @keyup.enter="searchWord"
        clearable
      />
      <el-button type="primary" @click="searchWord" style="margin-top: 12px">
        查询
      </el-button>

      <div v-if="wordResult" class="word-result">
        <h3>{{ wordResult.word }}</h3>
        <p class="pronunciation">{{ wordResult.pronunciation }}</p>
        <p class="definition">{{ wordResult.definition }}</p>
        <div class="examples" v-if="wordResult.examples?.length">
          <h4>例句:</h4>
          <p v-for="(ex, i) in wordResult.examples" :key="i">{{ ex }}</p>
        </div>
        <el-button
          type="primary"
          @click="addToVocabulary"
          :disabled="wordInVocab"
          style="margin-top: 12px"
        >
          {{ wordInVocab ? '已添加' : '添加到生词本' }}
        </el-button>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { novelApi, wordApi, vocabularyApi, progressApi } from '../api/services'
import { ElMessage } from 'element-plus'
import { Collection, ArrowLeft, ArrowRight } from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()

const chapter = ref(null)
const chapters = ref([])
const contentRef = ref(null)
const loading = ref(false)

// 用户词汇表（用于高亮）
const userVocabWords = ref(new Set())
const selectedText = ref('')

const showVocabDialog = ref(false)
const wordQuery = ref('')
const wordResult = ref(null)
const wordInVocab = ref(false)

const highlightedContent = computed(() => {
  if (!chapter.value?.content) return ''

  let text = chapter.value.content

  // 高亮用户已学单词
  if (userVocabWords.value.size > 0) {
    // 将文本分割成单词和标点符号
    text = text.replace(/([a-zA-Z]+)/g, (match) => {
      const lowerWord = match.toLowerCase()
      if (userVocabWords.value.has(lowerWord)) {
        return `<span class="word-known" title="已掌握">${match}</span>`
      }
      return match
    })
  }

  return text
})

const hasPrevChapter = computed(() => chapter.value?.chapter_number > 1)
const hasNextChapter = computed(() => chapter.value?.chapter_number < chapters.value.length)
const totalChapters = computed(() => chapters.value.length)

const fetchChapter = async () => {
  loading.value = true
  try {
    const { novelId, chapterId } = route.params
    const res = await novelApi.getChapter(novelId, chapterId)
    chapter.value = res.data

    // 更新阅读进度
    await progressApi.update(novelId, {
      current_chapter: chapter.value.chapter_number,
      last_position: 0
    })
  } catch (error) {
    ElMessage.error('获取章节失败')
  } finally {
    loading.value = false
  }
}

const fetchChapters = async () => {
  try {
    const novelId = route.params.novelId
    const res = await novelApi.getChapters(novelId)
    chapters.value = res.data
  } catch (error) {
    console.error('获取章节列表失败')
  }
}

const goBack = () => {
  router.push(`/novels/${route.params.novelId}`)
}

const prevChapter = async () => {
  if (!hasPrevChapter.value) return
  const prevChapterData = chapters.value.find(c => c.chapter_number === chapter.value.chapter_number - 1)
  if (prevChapterData) {
    router.push(`/read/${route.params.novelId}/${prevChapterData.id}`)
  }
}

const nextChapter = async () => {
  if (!hasNextChapter.value) {
    ElMessage.success('恭喜完成本书!')
    return
  }
  const nextChapterData = chapters.value.find(c => c.chapter_number === chapter.value.chapter_number + 1)
  if (nextChapterData) {
    router.push(`/read/${route.params.novelId}/${nextChapterData.id}`)
  }
}

const searchWord = async () => {
  if (!wordQuery.value) return
  try {
    const res = await wordApi.search(wordQuery.value)
    if (res.data.length > 0) {
      wordResult.value = res.data[0]
      // 检查是否已在生词本
      checkWordInVocab(wordResult.value.id)
    } else {
      wordResult.value = null
      ElMessage.info('未找到该单词')
    }
  } catch (error) {
    ElMessage.error('查询失败')
  }
}

const checkWordInVocab = async (wordId) => {
  try {
    const userId = localStorage.getItem('user_id')
    const res = await vocabularyApi.getVocabulary(userId)
    wordInVocab.value = res.data.some(v => v.word_id === wordId)
  } catch (error) {
    wordInVocab.value = false
  }
}

// 获取用户词汇表用于高亮
const fetchUserVocabulary = async () => {
  try {
    const userId = localStorage.getItem('user_id')
    const res = await vocabularyApi.getVocabulary(userId, { limit: 1000 })
    // 只高亮已掌握的单词
    userVocabWords.value = new Set(
      res.data
        .filter(v => v.status === 'mastered')
        .map(v => v.word?.word?.toLowerCase())
        .filter(Boolean)
    )
  } catch (error) {
    console.error('获取用户词汇失败', error)
  }
}

const addToVocabulary = async () => {
  if (!wordResult.value) return
  try {
    const userId = localStorage.getItem('user_id')
    await vocabularyApi.addWord(userId, {
      word_id: wordResult.value.id,
      status: 'learning'
    })
    wordInVocab.value = true
    ElMessage.success('已添加到生词本')
  } catch (error) {
    if (error.response?.status === 409) {
      ElMessage.info('该单词已在生词本中')
    } else {
      ElMessage.error('添加失败')
    }
  }
}

onMounted(() => {
  fetchChapter()
  fetchChapters()
  fetchUserVocabulary()
})
</script>

<style scoped>
.reading-page {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: var(--color-bg);
}

.reading-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: var(--spacing-sm) var(--spacing-md);
  background: var(--color-bg-card);
  border-bottom: 1px solid var(--color-bg-elevated);
}

.reading-content {
  flex: 1;
  overflow-y: auto;
  padding: var(--spacing-lg);
  max-width: 800px;
  margin: 0 auto;
  background: var(--color-bg-card);
  box-shadow: var(--shadow-sm);
}

.chapter-title {
  font-size: 24px;
  font-weight: bold;
  text-align: center;
  margin-bottom: var(--spacing-md);
  padding-bottom: var(--spacing-md);
  border-bottom: 2px solid var(--color-accent);
  color: var(--color-primary);
}

.chapter-text {
  font-size: 18px;
  line-height: 2;
  text-align: justify;
  color: var(--color-text);
}

.chapter-text :deep(.word-known) {
  background-color: rgba(124, 176, 131, 0.15);
  border-radius: 3px;
  padding: 0 2px;
  cursor: pointer;
  transition: background-color 0.2s;
}

.chapter-text :deep(.word-known:hover) {
  background-color: rgba(124, 176, 131, 0.3);
}

.reading-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: var(--spacing-sm) var(--spacing-md);
  background: var(--color-bg-card);
  border-top: 1px solid var(--color-bg-elevated);
}

.chapter-info {
  color: var(--color-text-secondary);
}

.word-result {
  margin-top: var(--spacing-md);
  padding: var(--spacing-md);
  background: var(--color-bg-elevated);
  border-radius: var(--radius-md);
}

.word-result h3 {
  margin: 0 0 var(--spacing-xs) 0;
  color: var(--color-accent);
}

.pronunciation {
  color: var(--color-text-muted);
  margin-bottom: var(--spacing-xs);
}

.definition {
  margin-bottom: var(--spacing-sm);
}

.examples h4 {
  margin: 0 0 var(--spacing-xs) 0;
  color: var(--color-text-secondary);
}

.examples p {
  margin: var(--spacing-xs) 0;
  font-style: italic;
  color: var(--color-text-secondary);
}
</style>
