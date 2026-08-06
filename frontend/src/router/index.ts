import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/login',
      name: 'login',
      component: () => import('@/views/LoginView.vue'),
      meta: { public: true },
    },
    {
      path: '/',
      component: () => import('@/layouts/MainLayout.vue'),
      meta: { requiresAuth: true },
      children: [
        { path: '', redirect: '/dashboard' },
        { path: 'dashboard', name: 'dashboard', component: () => import('@/views/DashboardView.vue') },
        { path: 'feedback', name: 'feedback', component: () => import('@/views/FeedbackListView.vue') },
        { path: 'feedback/:id', name: 'feedback-detail', component: () => import('@/views/FeedbackDetailView.vue') },
        { path: 'pgsql-preview', name: 'pgsql-preview', component: () => import('@/views/PgsqlPreviewView.vue') },
        { path: 'work-orders', name: 'work-orders', component: () => import('@/views/WorkOrdersView.vue') },
        { path: 'workbench', name: 'workbench', component: () => import('@/views/WorkbenchListView.vue') },
        { path: 'workbench/:id', name: 'workbench-detail', component: () => import('@/views/WorkbenchDetailView.vue') },
      ],
    },
  ],
})

router.beforeEach((to) => {
  const auth = useAuthStore()
  if (!to.meta.public && !auth.token) {
    return { name: 'login' }
  }
})

export default router
