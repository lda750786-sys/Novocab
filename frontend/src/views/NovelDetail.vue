<template>
  <div class="novel-detail">
    <el-page-header @back="$router.push('/novels')" content="小说详情" />

    <div v-loading="loading">
      <div class="novel-info" v-if="novel">
        <h1>{{ novel.title }}</h1>
        <p class="author">作者: {{ novel.author || '未知' }}</p>
        <div class="tags">
          <el-tag :type="getDifficultyType(novel.difficulty_level)">
            {{ novel.difficulty_level }}
          </el-tag>
          <el-tag>{{ novel.language || 'en' }}</el-tag>
          <el-tag type="info">字数: {{ novel.word_count || 0 }}</el-tag>
        </div>
        <p class="description">{{ novel.description || '暂无描述' }}</p>
      </div>

      <!-- 目录 -->
      <div class="chapters">
        <h2>目录</h2>
        <el-empty v-if="!chapters.length" description="暂无章节" />

        <div v-else class="chapter-list">
          <div
            v-for="chapter in chapters"
            :key="chapter.id"
            class="chapter-item"
            @click="startReading(chapter)"
          >
            <div class="chapter-main">
              <div class="chapter-header">
                <span class="chapter-number">第{{ chapter.chapter_number }}章</span>
                <span class="chapter-title">{{ chapter.title }}</span>
              </div>
              <div class="chapter-tags">
                <span class="tag-item">{{ getChapterStats(chapter.id).paragraphCount }}段</span>
                <span class="tag-item">{{ getChapterStats(chapter.id).vocabCount }}词</span>
                <span v-if="getChapterStats(chapter.id).accuracy !== null" class="tag-item accuracy" :class="getAccuracyClass(getChapterStats(chapter.id).accuracy)">
                  正确率{{ getChapterStats(chapter.id).accuracy }}%
                </span>
              </div>
            </div>
            <div class="chapter-arrow">
              <el-icon><ArrowRight /></el-icon>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { novelApi, chapterStatsApi } from '../api/services'
import { ElMessage } from 'element-plus'
import { ArrowRight } from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()

const novel = ref(null)
const chapters = ref([])
const loading = ref(false)
// 存储每个章节的统计信息 { chapterId: { paragraphCount, vocabCount, accuracy } }
const chapterStatsMap = ref({})

const fetchNovel = async () => {
  loading.value = true
  try {
    const novelId = route.params.id
    const [novelRes, chaptersRes] = await Promise.all([
      novelApi.getNovel(novelId),
      novelApi.getChapters(novelId)
    ])
    novel.value = novelRes.data
    chapters.value = chaptersRes.data

    // 获取每个章节的统计信息
    await fetchChapterStats()
  } catch (error) {
    ElMessage.error('获取小说详情失败')
  } finally {
    loading.value = false
  }
}

const fetchChapterStats = async () => {
  const novelId = route.params.id
  try {
    for (const chapter of chapters.value) {
      const res = await chapterStatsApi.get(novelId, chapter.id)
      chapterStatsMap.value[chapter.id] = {
        paragraphCount: res.data.paragraph_count || 0,
        vocabCount: res.data.vocab_count || 0,
        accuracy: res.data.accuracy
      }
    }
  } catch (error) {
    console.log('获取章节统计失败', error)
  }
}

const getChapterStats = (chapterId) => {
  return chapterStatsMap.value[chapterId] || { paragraphCount: 0, vocabCount: 0, accuracy: null }
}

const getAccuracyClass = (accuracy) => {
  if (accuracy === null) return ''
  if (accuracy >= 80) return 'high'
  if (accuracy >= 50) return 'mid'
  return 'low'
}

const startReading = (chapter) => {
  const novelId = route.params.id
  router.push(`/read/${novelId}/${chapter.id}`)
}

const getDifficultyType = (level) => {
  const types = {
    'A1': 'success',
    'A2': 'success',
    'B1': 'warning',
    'B2': 'warning',
    'C1': 'danger',
    'C2': 'danger'
  }
  return types[level] || 'info'
}

onMounted(() => {
  fetchNovel()
})
</script>

<style scoped>
.novel-detail {
  max-width: 900px;
  margin: 0 auto;
  padding: 20px;
}

.novel-info {
  background: white;
  padding: 24px;
  border-radius: 12px;
  margin-bottom: 24px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.novel-info h1 {
  margin: 0 0 12px 0;
}

.author {
  color: #666;
  margin-bottom: 12px;
}

.tags {
  display: flex;
  gap: 8px;
  margin-bottom: 16px;
}

.description {
  color: #333;
  line-height: 1.6;
}

.chapters {
  background: white;
  padding: 24px;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.chapters h2 {
  margin: 0 0 16px 0;
}

.chapter-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.chapter-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px;
  border: 1px solid #eee;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
}

.chapter-item:active {
  background: #f9f9f9;
}

.chapter-main {
  flex: 1;
}

.chapter-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.chapter-number {
  font-size: 12px;
  color: #999;
}

.chapter-title {
  font-size: 15px;
  font-weight: 600;
  color: #333;
}

.chapter-tags {
  display: flex;
  gap: 8px;
}

.tag-item {
  font-size: 12px;
  color: #666;
  background: #f5f5f5;
  padding: 2px 8px;
  border-radius: 4px;
}

.tag-item.accuracy {
  font-weight: 600;
}

.tag-item.accuracy.high {
  color: #4ade80;
  background: rgba(74, 222, 128, 0.1);
}

.tag-item.accuracy.mid {
  color: #f59e0b;
  background: rgba(245, 158, 11, 0.1);
}

.tag-item.accuracy.low {
  color: #ef4444;
  background: rgba(239, 68, 68, 0.1);
}

.chapter-arrow {
  color: #ccc;
}
</style>
