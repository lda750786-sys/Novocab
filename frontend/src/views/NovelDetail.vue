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

        <div class="reading-progress" v-if="progress">
          <el-progress
            :percentage="getProgressPercentage()"
            :stroke-width="10"
          />
          <p>阅读进度: {{ progress.current_chapter || 0 }} / {{ chapters.length }} 章</p>
        </div>
      </div>

      <div class="chapters">
        <h2>目录</h2>
        <el-empty v-if="!chapters.length" description="暂无章节" />

        <el-table :data="chapters" v-else stripe style="width: 100%">
          <el-table-column prop="chapter_number" label="章节" width="80" />
          <el-table-column prop="title" label="标题" />
          <el-table-column prop="word_count" label="字数" width="100" />
          <el-table-column label="操作" width="120">
            <template #default="scope">
              <el-button
                type="primary"
                size="small"
                @click="startReading(scope.row)"
              >
                {{ isCurrentChapter(scope.row) ? '继续阅读' : '开始阅读' }}
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { novelApi, progressApi } from '../api/services'
import { ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()

const novel = ref(null)
const chapters = ref([])
const progress = ref(null)
const loading = ref(false)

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
  } catch (error) {
    ElMessage.error('获取小说详情失败')
  } finally {
    loading.value = false
  }
}

const fetchProgress = async () => {
  try {
    const novelId = route.params.id
    progress.value = await progressApi.get(novelId)
  } catch (error) {
    progress.value = { current_chapter: 0 }
  }
}

const startReading = (chapter) => {
  const novelId = route.params.id
  router.push(`/read/${novelId}/${chapter.id}`)
}

const isCurrentChapter = (chapter) => {
  return progress.value && progress.value.current_chapter === chapter.chapter_number
}

const getProgressPercentage = () => {
  if (!progress.value || !chapters.value.length) return 0
  return Math.round((progress.value.current_chapter / chapters.value.length) * 100)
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
  fetchProgress()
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

.reading-progress {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #eee;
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
</style>
