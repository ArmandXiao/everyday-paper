import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      redirect: '/dashboard'
    },
    {
      path: '/auth',
      name: 'Auth',
      component: () => import('@/views/AuthView.vue'),
      meta: { requiresGuest: true }
    },
    {
      path: '/dashboard',
      name: 'Dashboard',
      component: () => import('@/layouts/MainLayout.vue'),
      meta: { requiresAuth: true },
      children: [
        {
          path: '',
          name: 'DashboardHome',
          component: () => import('@/views/DashboardView.vue')
        },
        {
          path: '/papers',
          name: 'Papers',
          component: () => import('@/views/PapersView.vue')
        },
        {
          path: '/papers/:id',
          name: 'PaperDetail',
          component: () => import('@/views/PaperDetailView.vue'),
          props: true
        },
        {
          path: '/topics',
          name: 'Topics',
          component: () => import('@/views/TopicsView.vue')
        },
        {
          path: '/collections',
          name: 'Collections',
          component: () => import('@/views/CollectionsView.vue')
        },
        {
          path: '/reports',
          name: 'Reports',
          component: () => import('@/views/ReportsView.vue')
        },
        {
          path: '/settings',
          name: 'Settings',
          component: () => import('@/views/SettingsView.vue')
        }
      ]
    },
    {
      path: '/:pathMatch(.*)*',
      name: 'NotFound',
      component: () => import('@/views/NotFoundView.vue')
    }
  ]
})

// Navigation guards
router.beforeEach((to, from, next) => {
  const authStore = useAuthStore()

  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    next('/auth')
  } else if (to.meta.requiresGuest && authStore.isAuthenticated) {
    next('/dashboard')
  } else {
    next()
  }
})

export default router