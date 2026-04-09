<template>
  <div>
    <h1>页面未找到</h1>
    <n-result status="404" title="404" description="抱歉，您访问的页面不存在">
      <template #footer>
        <n-button @click="$router.push('/')">返回首页</n-button>
      </template>
    </n-result>
  </div>
</template>

<script setup lang="ts">
</script>