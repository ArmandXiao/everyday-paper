<template>
  <n-thing class="paper-card">
    <template #header>
      <div class="paper-header">
        <n-ellipsis style="max-width: 80%">
          <span class="paper-title" @click="handleViewDetail">
            {{ paper.title }}
          </span>
        </n-ellipsis>
        <n-space>
          <n-tag v-if="paper.relevance_score" type="info" size="small">
            相关度: {{ paper.relevance_score }}/10
          </n-tag>
        </n-space>
      </div>
    </template>

    <template #header-extra>
      <n-space>
        <n-button
          size="small"
          :type="paper.is_collected ? 'primary' : 'default'"
          @click="handleToggleCollection"
        >
          <template #icon>
            <n-icon>
              <BookmarksOutline />
            </n-icon>
          </template>
          {{ paper.is_collected ? '已收藏' : '收藏' }}
        </n-button>

        <n-button size="small" @click="handleViewDetail">
          查看详情
        </n-button>
      </n-space>
    </template>

    <template #description>
      <n-space class="paper-meta">
        <span class="authors">
          <n-icon><PersonOutline /></n-icon>
          {{ paper.authors.slice(0, 3).join(', ') }}
          <span v-if="paper.authors.length > 3">等</span>
        </span>
        <span class="date" v-if="paper.published_date">
          <n-icon><CalendarOutline /></n-icon>
          {{ formatDate(paper.published_date) }}
        </span>
        <span class="arxiv-id">
          <n-icon><LinkOutline /></n-icon>
          arXiv:{{ paper.arxiv_id }}
        </span>
      </n-space>
    </template>

    <div class="paper-content" v-if="showPreview">
      <n-ellipsis :line-clamp="3" class="paper-abstract">
        {{ paper.abstract || '暂无摘要' }}
      </n-ellipsis>
    </div>
  </n-thing>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { format } from 'date-fns'
import { zhCN } from 'date-fns/locale'
import { type PaperSummary } from '@/api'
import {
  BookmarksOutline,
  PersonOutline,
  CalendarOutline,
  LinkOutline
} from '@vicons/ionicons5'

interface Props {
  paper: PaperSummary
  showPreview?: boolean
}

interface Emits {
  viewDetail: [paper: PaperSummary]
  toggleCollection: [paper: PaperSummary]
}

const props = withDefaults(defineProps<Props>(), {
  showPreview: true
})

const emit = defineEmits<Emits>()

// Methods
const formatDate = (dateString: string) => {
  return format(new Date(dateString), 'yyyy-MM-dd', { locale: zhCN })
}

const handleViewDetail = () => {
  emit('viewDetail', props.paper)
}

const handleToggleCollection = () => {
  emit('toggleCollection', props.paper)
}
</script>

<style scoped>
.paper-card {
  cursor: default;
}

.paper-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  width: 100%;
}

.paper-title {
  font-weight: 600;
  color: #1890ff;
  cursor: pointer;
  text-decoration: none;
}

.paper-title:hover {
  text-decoration: underline;
}

.paper-meta {
  margin-top: 8px;
}

.paper-meta span {
  display: flex;
  align-items: center;
  gap: 4px;
  color: #666;
  font-size: 14px;
}

.paper-content {
  margin-top: 12px;
}

.paper-abstract {
  color: #666;
  line-height: 1.5;
  font-size: 14px;
}

@media (max-width: 768px) {
  .paper-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }

  .paper-meta {
    flex-direction: column;
    align-items: flex-start;
    gap: 4px;
  }
}
</style>