<template>
  <div class="papers-view">
    <n-page-header title="论文搜索" subtitle="搜索和浏览最新的学术论文" />

    <!-- Search and filters -->
    <n-card :bordered="false" class="search-card">
      <n-form :model="searchForm" label-placement="left" size="medium">
        <n-grid :cols="2" :x-gap="16" :y-gap="16" responsive="screen">
          <n-gi span="2 m:1">
            <n-form-item label="搜索关键词">
              <n-input
                v-model:value="searchForm.query"
                placeholder="输入论文标题、摘要关键词..."
                clearable
                @keydown.enter="handleSearch"
              />
            </n-form-item>
          </n-gi>

          <n-gi span="2 m:1">
            <n-form-item label="研究主题">
              <n-select
                v-model:value="searchForm.topic_id"
                placeholder="选择研究主题"
                clearable
                :options="topicOptions"
              />
            </n-form-item>
          </n-gi>
        </n-grid>

        <n-space justify="end">
          <n-button @click="resetSearch">重置</n-button>
          <n-button type="primary" @click="handleSearch" :loading="loading">
            搜索
          </n-button>
        </n-space>
      </n-form>
    </n-card>

    <!-- Results -->
    <n-card :bordered="false" class="results-card">
      <template #header>
        <div style="display: flex; justify-content: space-between; align-items: center;">
          <span>搜索结果 ({{ totalCount }} 篇)</span>
          <n-space>
            <n-select
              v-model:value="pageSize"
              :options="pageSizeOptions"
              style="width: 120px;"
              @update:value="handlePageSizeChange"
            />
          </n-space>
        </div>
      </template>

      <n-spin :show="loading">
        <div v-if="papers.length === 0 && !loading" class="empty-state">
          <n-empty description="暂无搜索结果">
            <template #icon>
              <n-icon><DocumentTextOutline /></n-icon>
            </template>
          </n-empty>
        </div>

        <n-list v-else>
          <n-list-item v-for="paper in papers" :key="paper.id">
            <PaperCard
              :paper="paper"
              @view-detail="viewPaperDetail"
              @toggle-collection="toggleCollection"
            />
          </n-list-item>
        </n-list>
      </n-spin>

      <!-- Pagination -->
      <div v-if="totalCount > pageSize" class="pagination">
        <n-pagination
          v-model:page="currentPage"
          :page-count="Math.ceil(totalCount / pageSize)"
          :page-size="pageSize"
          show-size-picker
          show-quick-jumper
          @update:page="handlePageChange"
        />
      </div>
    </n-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useMessage } from 'naive-ui'
import { papersApi, topicsApi, type PaperSummary } from '@/api'
import { DocumentTextOutline } from '@vicons/ionicons5'
import PaperCard from '@/components/PaperCard.vue'

const router = useRouter()
const message = useMessage()

// Data
const papers = ref<PaperSummary[]>([])
const topics = ref<any[]>([])
const totalCount = ref(0)

// Search form
const searchForm = ref({
  query: '',
  topic_id: null
})

// Pagination
const currentPage = ref(1)
const pageSize = ref(20)
const pageSizeOptions = [
  { label: '10 条/页', value: 10 },
  { label: '20 条/页', value: 20 },
  { label: '50 条/页', value: 50 }
]

// Loading
const loading = ref(false)

// Computed
const topicOptions = computed(() =>
  topics.value.map(topic => ({
    label: topic.name,
    value: topic.id
  }))
)

// Methods
const loadTopics = async () => {
  try {
    const response = await topicsApi.getAll(false)
    topics.value = response.data
  } catch (error) {
    console.error('Failed to load topics:', error)
  }
}

const handleSearch = async () => {
  currentPage.value = 1
  await searchPapers()
}

const searchPapers = async () => {
  try {
    loading.value = true
    const params = {
      ...searchForm.value,
      page: currentPage.value,
      limit: pageSize.value
    }

    const response = await papersApi.search(params)
    papers.value = response.data.papers
    totalCount.value = response.data.total
  } catch (error) {
    console.error('Failed to search papers:', error)
    message.error('搜索失败')
  } finally {
    loading.value = false
  }
}

const resetSearch = () => {
  searchForm.value = {
    query: '',
    topic_id: null
  }
  currentPage.value = 1
  handleSearch()
}

const handlePageChange = (page: number) => {
  currentPage.value = page
  searchPapers()
}

const handlePageSizeChange = (size: number) => {
  pageSize.value = size
  currentPage.value = 1
  searchPapers()
}

const viewPaperDetail = (paper: PaperSummary) => {
  router.push(`/papers/${paper.id}`)
}

const toggleCollection = async (paper: PaperSummary) => {
  // This would be implemented in PaperCard component
  console.log('Toggle collection for paper:', paper.id)
}

// Lifecycle
onMounted(() => {
  loadTopics()
  searchPapers() // Load initial papers
})
</script>

<style scoped>
.papers-view {
  max-width: 1200px;
  margin: 0 auto;
}

.search-card,
.results-card {
  margin-top: 16px;
}

.empty-state {
  padding: 48px;
  text-align: center;
}

.pagination {
  display: flex;
  justify-content: center;
  margin-top: 24px;
}
</style>