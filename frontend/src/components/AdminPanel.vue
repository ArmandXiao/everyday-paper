<template>
  <div class="admin-panel">
    <n-space vertical size="large">
      <!-- Task Status -->
      <n-card title="任务状态" size="small">
        <n-spin :show="loadingStatus">
          <n-descriptions v-if="taskStatus" :column="1" label-placement="left">
            <n-descriptions-item label="调度器状态">
              <n-tag :type="taskStatus.scheduler_running ? 'success' : 'error'">
                {{ taskStatus.scheduler_running ? '运行中' : '已停止' }}
              </n-tag>
            </n-descriptions-item>
          </n-descriptions>

          <n-divider />

          <n-table v-if="taskStatus?.jobs?.length > 0" size="small">
            <thead>
              <tr>
                <th>任务名称</th>
                <th>下次运行</th>
                <th>触发器</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="job in taskStatus.jobs" :key="job.id">
                <td>{{ job.name }}</td>
                <td>
                  {{ job.next_run ? formatDate(job.next_run) : '未安排' }}
                </td>
                <td>{{ job.trigger }}</td>
              </tr>
            </tbody>
          </n-table>

          <n-empty v-else description="无计划任务" />
        </n-spin>
      </n-card>

      <!-- Manual Tasks -->
      <n-card title="手动任务" size="small">
        <n-space>
          <n-button
            type="primary"
            :loading="triggeringFetch"
            @click="triggerPaperFetch"
          >
            立即抓取论文
          </n-button>

          <n-button
            type="info"
            :loading="triggeringReports"
            @click="triggerReportGeneration"
          >
            生成周报
          </n-button>
        </n-space>
      </n-card>

      <!-- System Stats -->
      <n-card title="系统统计" size="small">
        <n-spin :show="loadingSystemStats">
          <n-descriptions v-if="systemStats" :column="2" label-placement="left">
            <n-descriptions-item label="总用户数">
              {{ systemStats.total_users }}
            </n-descriptions-item>
            <n-descriptions-item label="总论文数">
              {{ systemStats.total_papers }}
            </n-descriptions-item>
            <n-descriptions-item label="总主题数">
              {{ systemStats.total_topics }}
            </n-descriptions-item>
            <n-descriptions-item label="本周新论文">
              {{ systemStats.papers_this_week }}
            </n-descriptions-item>
            <n-descriptions-item label="最后抓取时间" span="2">
              {{ systemStats.last_fetch ? formatDate(systemStats.last_fetch) : '无数据' }}
            </n-descriptions-item>
          </n-descriptions>
        </n-spin>
      </n-card>
    </n-space>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useMessage } from 'naive-ui'
import { format } from 'date-fns'
import { zhCN } from 'date-fns/locale'
import { adminApi, usersApi } from '@/api'

const emit = defineEmits<{
  close: []
}>()

const message = useMessage()

// Data
const taskStatus = ref<any>(null)
const systemStats = ref<any>(null)

// Loading states
const loadingStatus = ref(false)
const loadingSystemStats = ref(false)
const triggeringFetch = ref(false)
const triggeringReports = ref(false)

// Methods
const loadTaskStatus = async () => {
  try {
    loadingStatus.value = true
    const response = await adminApi.getTaskStatus()
    taskStatus.value = response.data
  } catch (error) {
    console.error('Failed to load task status:', error)
    message.error('加载任务状态失败')
  } finally {
    loadingStatus.value = false
  }
}

const loadSystemStats = async () => {
  try {
    loadingSystemStats.value = true
    const response = await usersApi.getSystemStats()
    systemStats.value = response.data
  } catch (error) {
    console.error('Failed to load system stats:', error)
    message.error('加载系统统计失败')
  } finally {
    loadingSystemStats.value = false
  }
}

const triggerPaperFetch = async () => {
  try {
    triggeringFetch.value = true
    const response = await adminApi.triggerPaperFetch()
    const result = response.data

    message.success(
      `论文抓取完成：处理 ${result.papers_processed} 篇，新增 ${result.papers_added} 篇`
    )

    await loadSystemStats()
  } catch (error: any) {
    console.error('Failed to trigger paper fetch:', error)
    message.error(error.response?.data?.detail || '触发论文抓取失败')
  } finally {
    triggeringFetch.value = false
  }
}

const triggerReportGeneration = async () => {
  try {
    triggeringReports.value = true
    const response = await adminApi.triggerReportGeneration()
    const result = response.data

    message.success('周报生成完成')
  } catch (error: any) {
    console.error('Failed to trigger report generation:', error)
    message.error(error.response?.data?.detail || '触发周报生成失败')
  } finally {
    triggeringReports.value = false
  }
}

const formatDate = (dateString: string) => {
  return format(new Date(dateString), 'yyyy-MM-dd HH:mm:ss', { locale: zhCN })
}

// Lifecycle
onMounted(() => {
  loadTaskStatus()
  loadSystemStats()
})
</script>

<style scoped>
.admin-panel {
  max-width: 100%;
}

.n-table th,
.n-table td {
  padding: 8px 12px;
  font-size: 14px;
}
</style>