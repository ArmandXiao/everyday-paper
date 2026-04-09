<template>
  <n-form
    ref="formRef"
    :model="formData"
    :rules="rules"
    label-placement="top"
    size="medium"
  >
    <n-form-item label="主题名称" path="name">
      <n-input
        v-model:value="formData.name"
        placeholder="请输入研究主题名称"
        maxlength="50"
        show-count
      />
    </n-form-item>

    <n-form-item label="描述（可选）" path="description">
      <n-input
        v-model:value="formData.description"
        type="textarea"
        placeholder="请描述这个研究主题的具体内容..."
        :rows="3"
        maxlength="200"
        show-count
      />
    </n-form-item>

    <n-form-item label="关键词" path="keywords">
      <n-dynamic-tags
        v-model:value="formData.keywords"
        :max="10"
        placeholder="输入关键词后按回车添加"
      />
      <template #feedback>
        关键词将用于自动搜索相关论文，留空将使用AI自动生成
      </template>
    </n-form-item>

    <n-form-item label="状态" path="is_active">
      <n-switch
        v-model:value="formData.is_active"
        checked-value="active"
        unchecked-value="inactive"
      >
        <template #checked>启用</template>
        <template #unchecked>停用</template>
      </n-switch>
    </n-form-item>

    <n-form-item>
      <n-space>
        <n-button @click="handleCancel">取消</n-button>
        <n-button
          type="primary"
          :loading="saving"
          @click="handleSubmit"
        >
          {{ topic ? '更新' : '创建' }}
        </n-button>
      </n-space>
    </n-form-item>
  </n-form>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useMessage } from 'naive-ui'
import { topicsApi, type Topic } from '@/api'

interface Props {
  topic?: Topic | null
}

interface Emits {
  save: []
  cancel: []
}

const props = defineProps<Props>()
const emit = defineEmits<Emits>()

const message = useMessage()
const formRef = ref()
const saving = ref(false)

const formData = ref({
  name: '',
  description: '',
  keywords: [] as string[],
  is_active: true
})

const rules = {
  name: [
    { required: true, message: '请输入主题名称' },
    { min: 2, max: 50, message: '主题名称长度应在2-50个字符之间' }
  ]
}

const handleSubmit = async () => {
  try {
    await formRef.value?.validate()
    saving.value = true

    const data = {
      ...formData.value,
      keywords: formData.value.keywords.length > 0 ? formData.value.keywords : undefined
    }

    if (props.topic) {
      await topicsApi.update(props.topic.id, data)
      message.success('主题更新成功')
    } else {
      await topicsApi.create(data)
      message.success('主题创建成功')
    }

    emit('save')
  } catch (error) {
    console.error('Failed to save topic:', error)
    message.error(props.topic ? '更新主题失败' : '创建主题失败')
  } finally {
    saving.value = false
  }
}

const handleCancel = () => {
  emit('cancel')
}

// Initialize form data when editing
onMounted(() => {
  if (props.topic) {
    formData.value = {
      name: props.topic.name,
      description: props.topic.description || '',
      keywords: props.topic.keywords || [],
      is_active: props.topic.is_active
    }
  }
})
</script>