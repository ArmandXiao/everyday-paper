<template>
  <n-layout class="main-layout">
    <n-layout-header class="header" bordered>
      <div class="header-content">
        <div class="logo-section">
          <n-icon size="24" color="#1890ff">
            <DocumentTextOutline />
          </n-icon>
          <h2 class="logo-text">每日论文</h2>
        </div>

        <nav class="nav-section">
          <n-menu
            v-model:value="activeKey"
            mode="horizontal"
            :options="menuOptions"
            @update:value="handleMenuSelect"
          />
        </nav>

        <div class="action-section">
          <n-space>
            <!-- Theme toggle -->
            <n-button
              quaternary
              circle
              @click="settingsStore.toggleDarkMode"
            >
              <template #icon>
                <n-icon>
                  <SunnyOutline v-if="settingsStore.darkMode" />
                  <MoonOutline v-else />
                </n-icon>
              </template>
            </n-button>

            <!-- User menu -->
            <n-dropdown
              trigger="click"
              :options="userMenuOptions"
              @select="handleUserMenuSelect"
            >
              <n-button quaternary>
                <template #icon>
                  <n-icon><PersonCircleOutline /></n-icon>
                </template>
                {{ authStore.user?.username }}
              </n-button>
            </n-dropdown>
          </n-space>
        </div>
      </div>
    </n-layout-header>

    <n-layout has-sider class="content-layout">
      <n-layout-sider
        bordered
        collapse-mode="width"
        :collapsed-width="64"
        :width="240"
        :collapsed="collapsed"
        show-trigger
        @collapse="collapsed = true"
        @expand="collapsed = false"
      >
        <n-menu
          v-model:value="activeKey"
          :collapsed="collapsed"
          :collapsed-width="64"
          :collapsed-icon-size="22"
          :options="sideMenuOptions"
          @update:value="handleMenuSelect"
        />
      </n-layout-sider>

      <n-layout-content class="main-content">
        <router-view />
      </n-layout-content>
    </n-layout>
  </n-layout>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, h } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useSettingsStore } from '@/stores/settings'
import {
  DocumentTextOutline,
  HomeOutline,
  SearchOutline,
  BookmarksOutline,
  SettingsOutline,
  StatsChartOutline,
  PersonCircleOutline,
  SunnyOutline,
  MoonOutline,
  LogOutOutline,
  FolderOutline,
  NewspaperOutline
} from '@vicons/ionicons5'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()
const settingsStore = useSettingsStore()

const collapsed = ref(false)

const activeKey = computed(() => {
  return route.name as string
})

const menuOptions = computed(() => [
  {
    label: '首页',
    key: 'DashboardHome',
    icon: () => h(HomeOutline)
  },
  {
    label: '论文',
    key: 'Papers',
    icon: () => h(NewspaperOutline)
  },
  {
    label: '主题',
    key: 'Topics',
    icon: () => h(FolderOutline)
  },
  {
    label: '收藏',
    key: 'Collections',
    icon: () => h(BookmarksOutline)
  },
  {
    label: '报告',
    key: 'Reports',
    icon: () => h(StatsChartOutline)
  }
])

const sideMenuOptions = computed(() => [
  {
    label: '仪表板',
    key: 'DashboardHome',
    icon: () => h(HomeOutline)
  },
  {
    label: '论文搜索',
    key: 'Papers',
    icon: () => h(SearchOutline)
  },
  {
    label: '研究主题',
    key: 'Topics',
    icon: () => h(FolderOutline)
  },
  {
    label: '我的收藏',
    key: 'Collections',
    icon: () => h(BookmarksOutline)
  },
  {
    label: '周报',
    key: 'Reports',
    icon: () => h(StatsChartOutline)
  },
  {
    label: '设置',
    key: 'Settings',
    icon: () => h(SettingsOutline)
  }
])

const userMenuOptions = computed(() => [
  {
    label: '退出登录',
    key: 'logout',
    icon: () => h(LogOutOutline)
  }
])

const handleMenuSelect = (key: string) => {
  router.push({ name: key })
}

const handleUserMenuSelect = (key: string) => {
  if (key === 'logout') {
    authStore.logout()
    router.push('/auth')
  }
}

onMounted(() => {
  // Initialize auth on layout mount
  authStore.initAuth()
})
</script>

<style scoped>
.main-layout {
  height: 100vh;
}

.header {
  padding: 0;
  height: 64px;
  display: flex;
  align-items: center;
}

.header-content {
  width: 100%;
  padding: 0 24px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.logo-section {
  display: flex;
  align-items: center;
  gap: 12px;
}

.logo-text {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
  color: #1890ff;
}

.nav-section {
  flex: 1;
  display: flex;
  justify-content: center;
  margin: 0 24px;
}

.content-layout {
  height: calc(100vh - 64px);
}

.main-content {
  padding: 24px;
  overflow: auto;
}

@media (max-width: 768px) {
  .nav-section {
    display: none;
  }

  .header-content {
    padding: 0 16px;
  }

  .main-content {
    padding: 16px;
  }
}
</style>