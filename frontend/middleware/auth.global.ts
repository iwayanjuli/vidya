export default defineNuxtRouteMiddleware((to) => {
  if (import.meta.server) return

  const { isAuthenticated, isReviewerOrAdmin } = useAuth()
  const publicRoutes = ['/login']

  if (!isAuthenticated.value && !publicRoutes.includes(to.path)) {
    return navigateTo('/login')
  }

  if (isAuthenticated.value && to.path === '/login') {
    return navigateTo('/')
  }

  if (to.path.startsWith('/admin') && !isReviewerOrAdmin.value) {
    return navigateTo('/')
  }
})
