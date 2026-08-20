import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  // Public pages
  { path: '/', name: 'Home', component: () => import('../views/Home.vue') },
  { path: '/tours', name: 'Tours', component: () => import('../views/Tours.vue') },
  { path: '/itineraries', name: 'Itineraries', component: () => import('../views/Itineraries.vue') },
  { path: '/about', name: 'About', component: () => import('../views/About.vue') },
  { path: '/contact', name: 'Contact', component: () => import('../views/Contact.vue') },

  // Admin — Login (no auth required)
  { path: '/admin/login', name: 'AdminLogin', component: () => import('../views/admin/Login.vue') },

  // Admin — Auth required
  {
    path: '/admin',
    component: () => import('../views/admin/Layout.vue'),
    children: [
      { path: '', redirect: '/admin/dashboard' },
      { path: 'dashboard', name: 'AdminDashboard', component: () => import('../views/admin/Dashboard.vue') },
      { path: 'settings', name: 'AdminSettings', component: () => import('../views/admin/SiteSettings.vue') },
      { path: 'themes', name: 'AdminThemes', component: () => import('../views/admin/Themes.vue') },
      { path: 'destinations', name: 'AdminDestinations', component: () => import('../views/admin/Destinations.vue') },
      { path: 'features', name: 'AdminFeatures', component: () => import('../views/admin/Features.vue') },
      { path: 'reviews', name: 'AdminReviews', component: () => import('../views/admin/Reviews.vue') },
      { path: 'tours', name: 'AdminTours', component: () => import('../views/admin/Tours.vue') },
      { path: 'itineraries', name: 'AdminItineraries', component: () => import('../views/admin/Itineraries.vue') },
      { path: 'services', name: 'AdminServices', component: () => import('../views/admin/Services.vue') },
      { path: 'messages', name: 'AdminMessages', component: () => import('../views/admin/Messages.vue') },
    ],
    meta: { requiresAuth: true },
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior(to, from, savedPosition) {
    if (savedPosition) return savedPosition
    return { top: 0 }
  },
})

// Auth guard
router.beforeEach(async (to) => {
  if (!to.meta.requiresAuth) return
  try {
    const res = await fetch('/api/admin/me')
    if (!res.ok) return '/admin/login'
  } catch {
    // Network error or server down — allow access for dev
  }
})

export default router
