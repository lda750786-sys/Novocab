<template>
  <div class="bottom-nav">
    <button
      v-for="tab in tabs"
      :key="tab.name"
      class="nav-item"
      :class="{ active: currentTab === tab.name }"
      @click="switchTab(tab.name)"
    >
      <el-icon :size="24"><component :is="tab.icon" /></el-icon>
      <span>{{ tab.label }}</span>
    </button>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { Reading, Collection, UserFilled } from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()

const tabs = [
  { name: 'novels', label: '小说', icon: Reading, route: '/novels' },
  { name: 'words', label: '单词', icon: Collection, route: '/vocabulary' },
  { name: 'profile', label: '我的', icon: UserFilled, route: '/profile' }
]

const currentTab = ref('novels')

// 根据当前路由更新 tab
watch(() => route.path, (path) => {
  if (path.startsWith('/novels') || path.startsWith('/read')) {
    currentTab.value = 'novels'
  } else if (path.startsWith('/vocabulary')) {
    currentTab.value = 'words'
  } else if (path === '/profile' || path === '/') {
    currentTab.value = route.path === '/' ? 'novels' : 'profile'
  }
}, { immediate: true })

const switchTab = (name) => {
  currentTab.value = name
  const tab = tabs.find(t => t.name === name)
  if (tab) {
    router.push(tab.route)
  }
}
</script>

<style scoped>
.bottom-nav {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  max-width: 480px;
  margin: 0 auto;
  display: flex;
  justify-content: space-around;
  align-items: center;
  padding: 8px 0;
  padding-bottom: calc(8px + env(safe-area-inset-bottom, 0));
  background: var(--color-bg-card);
  border-top: 1px solid var(--color-bg-elevated);
  z-index: 50;
}

.nav-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 8px 24px;
  background: none;
  border: none;
  cursor: pointer;
  color: var(--color-text-muted);
  transition: all 0.2s ease;
}

.nav-item.active {
  color: var(--color-nav-active);
}

.nav-item.active :deep(.el-icon) {
  transform: scale(1.15);
  filter: drop-shadow(0 2px 4px rgba(124, 176, 131, 0.3));
}

.nav-item:active {
  transform: scale(0.95);
}

.nav-item span {
  font-size: 12px;
  margin-top: 4px;
}
</style>