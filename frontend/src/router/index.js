import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/', redirect: '/login' },
  { path: '/login', component: () => import('../views/Login.vue') },
  { path: '/student', component: () => import('../views/StudentDashboard.vue'), meta: { roles: ['student'] } },
  { path: '/student/exam', component: () => import('../views/DiagnosticExam.vue'), meta: { roles: ['student'] } },
  { path: '/teacher', component: () => import('../views/TeacherDashboard.vue'), meta: { roles: ['teacher', 'admin'] } },
  { path: '/admin/ai-config', component: () => import('../views/AIConfig.vue'), meta: { roles: ['admin'] } },
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  const user = JSON.parse(localStorage.getItem('user') || '{}')

  if (to.path === '/login') {
    next()
    return
  }

  if (!token) {
    next('/login')
    return
  }

  const allowedRoles = to.meta.roles
  if (allowedRoles && !allowedRoles.includes(user.role)) {
    if (user.role === 'admin') next('/admin/ai-config')
    else if (user.role === 'teacher') next('/teacher')
    else next('/student')
    return
  }

  next()
})

export default router
