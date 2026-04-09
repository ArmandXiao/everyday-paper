<template>
  <div class="reports-view">
    <n-page-header title="周报" subtitle="查看自动生成的学术周报" />

    <n-empty description="周报功能正在开发中">
      <template #icon>
        <n-icon><StatsChartOutline /></n-icon>
      </template>
    </n-empty>
  </div>
</template>

<script setup lang="ts">
import { StatsChartOutline } from '@vicons/ionicons5'
</script>