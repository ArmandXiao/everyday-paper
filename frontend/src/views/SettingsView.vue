<template>
  <div class="settings-view">
    <n-page-header title="设置" subtitle="配置您的个人偏好" />

    <n-empty description="设置功能正在开发中">
      <template #icon>
        <n-icon><SettingsOutline /></n-icon>
      </template>
    </n-empty>
  </div>
</template>

<script setup lang="ts">
import { SettingsOutline } from '@vicons/ionicons5'
</script>