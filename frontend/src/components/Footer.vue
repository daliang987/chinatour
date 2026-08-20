<script setup>
import { onMounted } from 'vue'
import { useSiteSettings } from '../composables/useSiteSettings'

const { siteName, footerText, loadSiteSettings } = useSiteSettings()

const links = [
  { to: '/', label: 'Home' },
  { to: '/tours', label: 'Tours' },
  { to: '/itineraries', label: 'Itineraries' },
  { to: '/about', label: 'About Me' },
  { to: '/contact', label: 'Contact' },
]

onMounted(() => loadSiteSettings())
</script>

<template>
  <footer class="site-footer">
    <div class="container footer-inner">
      <div class="footer-brand">
        <h3>{{ siteName }}</h3>
        <p>{{ footerText }}</p>
      </div>
      <ul class="footer-links">
        <li v-for="link in links" :key="link.to">
          <router-link :to="link.to">{{ link.label }}</router-link>
        </li>
      </ul>
      <div class="footer-copy">
        &copy; {{ new Date().getFullYear() }} {{ siteName }}. All rights reserved.
      </div>
    </div>
  </footer>
</template>

<style scoped>
.site-footer {
  background: #1a1a1a;
  color: #aaa;
  padding: 48px 0 24px;
}

.footer-inner {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 24px;
  text-align: center;
}

.footer-brand h3 {
  color: #fff;
  font-size: 1.2rem;
  margin-bottom: 6px;
}

.footer-brand p {
  font-size: 0.9rem;
  line-height: 1.6;
  max-width: 500px;
}

.footer-links {
  display: flex;
  gap: 24px;
  list-style: none;
  flex-wrap: wrap;
  justify-content: center;
}

.footer-links a {
  color: #aaa;
  transition: color 0.2s;
}

.footer-links a:hover {
  color: var(--color-primary);
}

.footer-copy {
  font-size: 0.85rem;
  opacity: 0.6;
}
</style>
