<template>
  <div class="collections-view">
    <n-page-header title="我的收藏" subtitle="管理您收藏的论文" />

    <n-empty description="收藏功能正在开发中">
      <template #icon>
        <n-icon><BookmarksOutline /></n-icon>
      </template>
    </n-empty>
  </div>
</template>

<script setup lang="ts">
import { BookmarksOutline } from '@vicons/ionicons5'
</script>