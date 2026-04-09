<template>
  <div class="topics-view">
    <n-page-header title="研究主题" subtitle="管理您的研究兴趣主题">
      <template #extra>
        <n-button type="primary" @click="showCreateModal = true">
          <template #icon>
            <n-icon><AddOutline /></n-icon>
          </template>
          新建主题
        </n-button>
      </template>
    </n-page-header>

    <!-- Topics grid -->
    <n-grid :cols="1" :y-gap="16" responsive="screen">
      <n-gi v-for="topic in topics" :key="topic.id">
        <n-card :title="topic.name" size="small">
          <template #header-extra>
            <n-space>
              <n-tag :type="topic.is_active ? 'success' : 'default'">
                {{ topic.is_active ? '活跃' : '已停用' }}
              </n-tag>
              <n-dropdown
                trigger="click"
                :options="getTopicMenuOptions(topic)"
                @select="(key) => handleTopicAction(key, topic)"
              >
                <n-button quaternary circle size="small">
                  <template #icon>
                    <n-icon><MoreHorizontalOutline /></n-icon>
                  </template>
                </n-button>
              </n-dropdown>
            </n-space>
          </template>

          <div class="topic-content">
            <p v-if="topic.description" class="topic-description">
              {{ topic.description }}
            </p>

            <div v-if="topic.keywords?.length" class="topic-keywords">
              <n-space>
                <n-tag
                  v-for="keyword in topic.keywords"
                  :key="keyword"
                  size="small"
                  type="info"
                  round
                >
                  {{ keyword }}
                </n-tag>
              </n-space>
            </div>
          </div>
        </n-card>
      </n-gi>
    </n-grid>

    <!-- Empty state -->
    <div v-if="topics.length === 0 && !loading" class="empty-state">
      <n-empty description="还没有创建任何主题">
        <template #icon>
          <n-icon><FolderOutline /></n-icon>
        </template>
        <template #extra>
          <n-button type="primary" @click="showCreateModal = true">
            创建第一个主题
          </n-button>
        </template>
      </n-empty>
    </div>

    <!-- Create/Edit Modal -->
    <n-modal
      v-model:show="showCreateModal"
      preset="card"
      :title="editingTopic ? '编辑主题' : '新建主题'"
      style="width: 600px"
    >
      <TopicForm
        :topic="editingTopic"
        @save="handleSaveTopic"
        @cancel="handleCancelEdit"
      />
    </n-modal>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, h } from 'vue'
import { useMessage, useDialog } from 'naive-ui'
import { topicsApi, type Topic } from '@/api'
import {
  AddOutline,
  FolderOutline,
  MoreHorizontalOutline,
  EditOutline,
  TrashOutline,
  RefreshOutline
} from '@vicons/ionicons5'
import TopicForm from '@/components/TopicForm.vue'

const message = useMessage()
const dialog = useDialog()

// Data
const topics = ref<Topic[]>([])
const editingTopic = ref<Topic | null>(null)

// UI states
const loading = ref(false)
const showCreateModal = ref(false)

// Methods
const loadTopics = async () => {
  try {
    loading.value = true
    const response = await topicsApi.getAll(true) // Include inactive
    topics.value = response.data
  } catch (error) {
    console.error('Failed to load topics:', error)
    message.error('加载主题失败')
  } finally {
    loading.value = false
  }
}

const getTopicMenuOptions = (topic: Topic) => [
  {
    label: '编辑',
    key: 'edit',
    icon: () => h(EditOutline)
  },
  {
    label: '重新生成关键词',
    key: 'regenerate-keywords',
    icon: () => h(RefreshOutline)
  },
  {
    label: '删除',
    key: 'delete',
    icon: () => h(TrashOutline)
  }
]

const handleTopicAction = async (action: string, topic: Topic) => {
  switch (action) {
    case 'edit':
      editingTopic.value = topic
      showCreateModal.value = true
      break
    case 'regenerate-keywords':
      await regenerateKeywords(topic)
      break
    case 'delete':
      await deleteTopic(topic)
      break
  }
}

const handleSaveTopic = async () => {
  showCreateModal.value = false
  editingTopic.value = null
  await loadTopics()
  message.success(editingTopic.value ? '主题更新成功' : '主题创建成功')
}

const handleCancelEdit = () => {
  showCreateModal.value = false
  editingTopic.value = null
}

const regenerateKeywords = async (topic: Topic) => {
  try {
    await topicsApi.regenerateKeywords(topic.id)
    message.success('关键词重新生成成功')
    await loadTopics()
  } catch (error) {
    console.error('Failed to regenerate keywords:', error)
    message.error('重新生成关键词失败')
  }
}

const deleteTopic = async (topic: Topic) => {
  dialog.warning({
    title: '确认删除',
    content: `确定要删除主题 "${topic.name}" 吗？此操作无法撤销。`,
    positiveText: '删除',
    negativeText: '取消',
    onPositiveClick: async () => {
      try {
        await topicsApi.delete(topic.id)
        message.success('主题删除成功')
        await loadTopics()
      } catch (error) {
        console.error('Failed to delete topic:', error)
        message.error('删除主题失败')
      }
    }
  })
}

// Lifecycle
onMounted(loadTopics)
</script>

<style scoped>
.topics-view {
  max-width: 1200px;
  margin: 0 auto;
}

.topic-content {
  margin-top: 8px;
}

.topic-description {
  margin: 0 0 12px 0;
  color: #666;
  line-height: 1.5;
}

.topic-keywords {
  margin-top: 12px;
}

.empty-state {
  padding: 48px;
  text-align: center;
}
</style>