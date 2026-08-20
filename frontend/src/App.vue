<script setup>
import { computed, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import Navigation from './components/Navigation.vue'
import Footer from './components/Footer.vue'
import { useTheme } from './composables/useTheme'
import { useSiteSettings } from './composables/useSiteSettings'

const route = useRoute()
const { loadActiveTheme } = useTheme()
const { siteName, loadSiteSettings } = useSiteSettings()
const isAdmin = computed(() => route.path.startsWith('/admin'))

onMounted(async () => {
  await Promise.all([loadActiveTheme(), loadSiteSettings()])
  updateTitle()
})

watch(() => route.path, () => updateTitle())

function updateTitle() {
  const base = siteName.value || "Wendy's China Tour"
  const map = {
    '/': base,
    '/tours': `Tours — ${base}`,
    '/itineraries': `Itineraries — ${base}`,
    '/about': `About — ${base}`,
    '/contact': `Contact — ${base}`,
    '/admin/login': 'Admin Login',
  }
  document.title = map[route.path] || base
}
</script>

<template>
  <div id="app">
    <Navigation v-if="!isAdmin" />
    <main>
      <router-view />
    </main>
    <Footer v-if="!isAdmin" />
  </div>
</template>

<style scoped>
main {
  min-height: calc(100vh - var(--header-height, 0px));
}
</style>
