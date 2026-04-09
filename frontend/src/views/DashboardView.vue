<template>
  <div class="dashboard">
    <n-page-header title="仪表板" subtitle="欢迎使用每日论文系统">
      <template #extra>
        <n-space>
          <n-button
            v-if="authStore.isAdmin"
            type="primary"
            @click="showAdminPanel = true"
          >
            管理面板
          </n-button>
        </n-space>
      </template>
    </n-page-header>

    <!-- Stats cards -->
    <n-grid :cols="2" :x-gap="16" :y-gap="16" responsive="screen">
      <n-gi span="2 m:1">
        <n-statistic label="总论文数" :value="stats?.total_papers || 0">
          <template #prefix>
            <n-icon><DocumentTextOutline /></n-icon>
          </template>
        </n-statistic>
      </n-gi>

      <n-gi span="2 m:1">
        <n-statistic label="收藏论文" :value="stats?.collected_papers || 0">
          <template #prefix>
            <n-icon><BookmarksOutline /></n-icon>
          </template>
        </n-statistic>
      </n-gi>

      <n-gi span="2 m:1">
        <n-statistic label="研究主题" :value="stats?.active_topics || 0">
          <template #prefix>
            <n-icon><FolderOutline /></n-icon>
          </template>
        </n-statistic>
      </n-gi>

      <n-gi span="2 m:1">
        <n-statistic label="周报数量" :value="stats?.weekly_reports || 0">
          <template #prefix>
            <n-icon><StatsChartOutline /></n-icon>
          </template>
        </n-statistic>
      </n-gi>
    </n-grid>

    <!-- Recent papers -->
    <n-card title="近期热门论文" class="recent-papers" :bordered="false">
      <template #header-extra>
        <n-button text @click="$router.push('/papers')">
          查看更多
        </n-button>
      </template>

      <n-spin :show="loadingPapers">
        <div v-if="trendingPapers.length === 0" class="empty-state">
          <n-empty description="暂无论文数据">
            <template #icon>
              <n-icon><DocumentTextOutline /></n-icon>
            </template>
          </n-empty>
        </div>

        <n-list v-else>
          <n-list-item v-for="paper in trendingPapers" :key="paper.id">
            <n-thing>
              <template #header>
                <n-ellipsis style="max-width: 100%">
                  {{ paper.title }}
                </n-ellipsis>
              </template>

              <template #header-extra>
                <n-space>
                  <n-tag v-if="paper.relevance_score" type="info" size="small">
                    相关度: {{ paper.relevance_score }}/10
                  </n-tag>
                  <n-button
                    size="small"
                    @click="$router.push(`/papers/${paper.id}`)"
                  >
                    查看详情
                  </n-button>
                </n-space>
              </template>

              <template #description>
                <n-space>
                  <span class="authors">
                    {{ paper.authors.slice(0, 3).join(', ') }}
                    <span v-if="paper.authors.length > 3">等</span>
                  </span>
                  <span class="date" v-if="paper.published_date">
                    {{ formatDate(paper.published_date) }}
                  </span>
                </n-space>
              </template>
            </n-thing>
          </n-list-item>
        </n-list>
      </n-spin>
    </n-card>

    <!-- Recent reports -->
    <n-card title="最近的周报" class="recent-reports" :bordered="false">
      <template #header-extra>
        <n-button text @click="$router.push('/reports')">
          查看更多
        </n-button>
      </template>

      <n-spin :show="loadingReports">
        <div v-if="recentReports.length === 0" class="empty-state">
          <n-empty description="暂无周报数据">
            <template #icon>
              <n-icon><StatsChartOutline /></n-icon>
            </template>
            <template #extra>
              <n-button @click="generateReport" :loading="generatingReport">
                生成本周报告
              </n-button>
            </template>
          </n-empty>
        </div>

        <n-list v-else>
          <n-list-item v-for="report in recentReports" :key="report.id">
            <n-thing>
              <template #header>
                {{ report.title }}
              </template>

              <template #header-extra>
                <n-button
                  size="small"
                  @click="$router.push(`/reports`)"
                >
                  查看详情
                </n-button>
              </template>

              <template #description>
                <n-space>
                  <span>{{ formatDateRange(report.week_start_date, report.week_end_date) }}</span>
                  <span>共 {{ report.total_papers }} 篇论文</span>
                </n-space>
              </template>

              <div class="report-summary">
                <n-ellipsis :line-clamp="2">
                  {{ report.summary || '暂无摘要' }}
                </n-ellipsis>
              </div>
            </n-thing>
          </n-list-item>
        </n-list>
      </n-spin>
    </n-card>

    <!-- Admin Panel Modal -->
    <n-modal
      v-model:show="showAdminPanel"
      preset="card"
      title="管理面板"
      style="width: 600px"
    >
      <AdminPanel @close="showAdminPanel = false" />
    </n-modal>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useMessage } from 'naive-ui'
import { format } from 'date-fns'
import { zhCN } from 'date-fns/locale'
import { useAuthStore } from '@/stores/auth'
import { papersApi, reportsApi, usersApi, type PaperSummary, type WeeklyReport } from '@/api'
import {
  DocumentTextOutline,
  BookmarksOutline,
  FolderOutline,
  StatsChartOutline
} from '@vicons/ionicons5'
import AdminPanel from '@/components/AdminPanel.vue'

const message = useMessage()
const authStore = useAuthStore()

// Data
const stats = ref<any>(null)
const trendingPapers = ref<PaperSummary[]>([])
const recentReports = ref<WeeklyReport[]>([])

// Loading states
const loadingStats = ref(false)
const loadingPapers = ref(false)
const loadingReports = ref(false)
const generatingReport = ref(false)

// UI states
const showAdminPanel = ref(false)

// Methods
const loadStats = async () => {
  try {
    loadingStats.value = true
    const response = await usersApi.getStats()
    stats.value = response.data
  } catch (error) {
    console.error('Failed to load stats:', error)
    message.error('加载统计数据失败')
  } finally {
    loadingStats.value = false
  }
}

const loadTrendingPapers = async () => {
  try {
    loadingPapers.value = true
    const response = await papersApi.getTrending(7, 5)
    trendingPapers.value = response.data
  } catch (error) {
    console.error('Failed to load trending papers:', error)
    message.error('加载热门论文失败')
  } finally {
    loadingPapers.value = false
  }
}

const loadRecentReports = async () => {
  try {
    loadingReports.value = true
    const response = await reportsApi.getWeekly(3)
    recentReports.value = response.data
  } catch (error) {
    console.error('Failed to load recent reports:', error)
    message.error('加载周报失败')
  } finally {
    loadingReports.value = false
  }
}

const generateReport = async () => {
  try {
    generatingReport.value = true
    await reportsApi.generate()
    message.success('周报生成成功')
    await loadRecentReports()
  } catch (error) {
    console.error('Failed to generate report:', error)
    message.error('生成周报失败')
  } finally {
    generatingReport.value = false
  }
}

const formatDate = (dateString: string) => {
  return format(new Date(dateString), 'yyyy-MM-dd', { locale: zhCN })
}

const formatDateRange = (startDate: string, endDate: string) => {
  const start = format(new Date(startDate), 'MM-dd', { locale: zhCN })
  const end = format(new Date(endDate), 'MM-dd', { locale: zhCN })
  return `${start} 至 ${end}`
}

// Lifecycle
onMounted(() => {
  loadStats()
  loadTrendingPapers()
  loadRecentReports()
})
</script>

<style scoped>
.dashboard {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 24px;
}

.recent-papers,
.recent-reports {
  margin-top: 24px;
}

.empty-state {
  padding: 24px;
  text-align: center;
}

.authors {
  color: #666;
  font-size: 14px;
}

.date {
  color: #999;
  font-size: 14px;
}

.report-summary {
  margin-top: 8px;
  color: #666;
  font-size: 14px;
  line-height: 1.5;
}

@media (max-width: 768px) {
  .dashboard {
    padding: 0 16px;
  }
}
</style>