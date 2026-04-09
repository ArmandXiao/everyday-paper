<template>
  <div class="paper-detail-view">
    <n-back-top :right="24" :bottom="80" />

    <div v-if="loading" class="loading-container">
      <n-spin size="large">
        <div style="height: 200px;"></div>
      </n-spin>
    </div>

    <div v-else-if="paper" class="paper-content">
      <!-- Paper header -->
      <n-card :bordered="false" class="paper-header">
        <h1 class="paper-title">{{ paper.title }}</h1>

        <div class="paper-meta">
          <n-space size="large">
            <span class="meta-item">
              <n-icon><PersonOutline /></n-icon>
              {{ paper.authors.join(', ') }}
            </span>
            <span class="meta-item" v-if="paper.published_date">
              <n-icon><CalendarOutline /></n-icon>
              {{ formatDate(paper.published_date) }}
            </span>
            <span class="meta-item">
              <n-icon><LinkOutline /></n-icon>
              arXiv:{{ paper.arxiv_id }}
            </span>
          </n-space>
        </div>

        <div class="paper-actions">
          <n-space>
            <n-button
              :type="paper.is_collected ? 'primary' : 'default'"
              @click="toggleCollection"
            >
              <template #icon>
                <n-icon><BookmarksOutline /></n-icon>
              </template>
              {{ paper.is_collected ? '已收藏' : '收藏' }}
            </n-button>
            <n-button @click="openArxivLink" tag="a" :href="arxivUrl" target="_blank">
              <template #icon>
                <n-icon><OpenOutline /></n-icon>
              </template>
              查看原文
            </n-button>
          </n-space>
        </div>
      </n-card>

      <!-- Paper summary (if available) -->
      <n-card v-if="paper.summary" title="AI 总结" :bordered="false" class="paper-section">
        <div class="summary-content">
          <p>{{ paper.summary }}</p>

          <div v-if="paper.key_points?.length" class="key-points">
            <h4>关键要点：</h4>
            <ul>
              <li v-for="point in paper.key_points" :key="point">{{ point }}</li>
            </ul>
          </div>

          <div v-if="paper.methodology" class="methodology">
            <h4>研究方法：</h4>
            <p>{{ paper.methodology }}</p>
          </div>

          <div v-if="paper.significance" class="significance">
            <h4>学术意义：</h4>
            <p>{{ paper.significance }}</p>
          </div>
        </div>
      </n-card>

      <!-- Original abstract -->
      <n-card title="摘要 (Abstract)" :bordered="false" class="paper-section">
        <p class="abstract-text">{{ paper.abstract }}</p>
      </n-card>

      <!-- Categories -->
      <n-card v-if="paper.categories?.length" title="分类" :bordered="false" class="paper-section">
        <n-space>
          <n-tag v-for="category in paper.categories" :key="category" type="info">
            {{ category }}
          </n-tag>
        </n-space>
      </n-card>
    </div>

    <div v-else class="error-state">
      <n-result status="404" title="论文未找到" description="抱歉，无法找到您请求的论文">
        <template #footer>
          <n-button @click="$router.back()">返回</n-button>
        </template>
      </n-result>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useMessage } from 'naive-ui'
import { format } from 'date-fns'
import { zhCN } from 'date-fns/locale'
import { papersApi, type Paper } from '@/api'
import {
  PersonOutline,
  CalendarOutline,
  LinkOutline,
  BookmarksOutline,
  OpenOutline
} from '@vicons/ionicons5'

const route = useRoute()
const router = useRouter()
const message = useMessage()

const paper = ref<Paper | null>(null)
const loading = ref(false)

const paperId = computed(() => parseInt(route.params.id as string))

const arxivUrl = computed(() =>
  paper.value ? `https://arxiv.org/abs/${paper.value.arxiv_id}` : ''
)

const loadPaper = async () => {
  try {
    loading.value = true
    const response = await papersApi.getById(paperId.value)
    paper.value = response.data
  } catch (error) {
    console.error('Failed to load paper:', error)
    message.error('加载论文详情失败')
  } finally {
    loading.value = false
  }
}

const toggleCollection = async () => {
  // TODO: Implement collection toggle
  message.info('收藏功能正在开发中')
}

const openArxivLink = () => {
  if (paper.value) {
    window.open(arxivUrl.value, '_blank')
  }
}

const formatDate = (dateString: string) => {
  return format(new Date(dateString), 'yyyy年MM月dd日', { locale: zhCN })
}

onMounted(loadPaper)
</script>

<style scoped>
.paper-detail-view {
  max-width: 1000px;
  margin: 0 auto;
}

.loading-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 300px;
}

.paper-title {
  margin: 0 0 16px 0;
  font-size: 24px;
  font-weight: 600;
  line-height: 1.4;
  color: #1a1a1a;
}

.paper-meta {
  margin-bottom: 16px;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 6px;
  color: #666;
  font-size: 14px;
}

.paper-actions {
  padding-top: 16px;
  border-top: 1px solid #f0f0f0;
}

.paper-section {
  margin-top: 16px;
}

.summary-content h4 {
  margin: 16px 0 8px 0;
  color: #333;
  font-size: 16px;
}

.summary-content ul {
  margin: 8px 0;
  padding-left: 20px;
}

.summary-content li {
  margin: 4px 0;
  line-height: 1.5;
}

.abstract-text {
  line-height: 1.7;
  color: #333;
}

.error-state {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 400px;
}

@media (max-width: 768px) {
  .paper-detail-view {
    padding: 0 16px;
  }

  .paper-title {
    font-size: 20px;
  }

  .paper-meta {
    flex-direction: column;
    gap: 8px;
  }
}
</style>