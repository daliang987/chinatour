<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useSiteSettings } from '../composables/useSiteSettings'

const route = useRoute()
const mobileOpen = ref(false)
const { siteName, loadSiteSettings } = useSiteSettings()

const links = [
  { to: '/', label: 'Home' },
  { to: '/tours', label: 'Tours' },
  { to: '/itineraries', label: 'Itineraries' },
  { to: '/about', label: 'About Me' },
  { to: '/contact', label: 'Contact' },
]

onMounted(() => loadSiteSettings())

function isActive(path) {
  return route.path === path
}
</script>

<template>
  <header class="site-header">
    <nav class="container nav-inner">
      <a href="/" class="logo">
        <span class="logo-icon">&#x1F3E7;</span>
        {{ siteName }}
      </a>
      <button
        class="menu-toggle"
        :class="{ open: mobileOpen }"
        @click="mobileOpen = !mobileOpen"
        aria-label="Toggle menu"
      >
        <span></span><span></span><span></span>
      </button>
      <ul class="nav-links" :class="{ open: mobileOpen }">
        <li v-for="link in links" :key="link.to">
          <router-link
            :to="link.to"
            class="nav-link"
            :class="{ active: isActive(link.to) }"
            @click="mobileOpen = false"
          >{{ link.label }}</router-link>
        </li>
        <li>
          <router-link to="/contact" class="btn btn-primary nav-cta" @click="mobileOpen = false">Get a Quote</router-link>
        </li>
      </ul>
    </nav>
  </header>
</template>

<style scoped>
.site-header {
  position: sticky;
  top: 0;
  z-index: 100;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(8px);
  border-bottom: 1px solid var(--color-border);
  height: var(--header-height);
}

.nav-inner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: var(--header-height);
}

.logo {
  font-size: 1.25rem;
  font-weight: 700;
  color: var(--color-primary);
  display: flex;
  align-items: center;
  gap: 6px;
}

.nav-links {
  display: flex;
  align-items: center;
  gap: 28px;
  list-style: none;
}

.nav-link {
  font-size: 0.95rem;
  font-weight: 500;
  color: var(--color-text-light);
  transition: color 0.2s;
  padding: 4px 0;
  border-bottom: 2px solid transparent;
}

.nav-link:hover,
.nav-link.active {
  color: var(--color-primary);
  border-bottom-color: var(--color-primary);
}

.nav-cta {
  padding: 8px 20px;
  font-size: 0.9rem;
}

.menu-toggle {
  display: none;
  flex-direction: column;
  gap: 5px;
  background: none;
  border: none;
  cursor: pointer;
  padding: 4px;
}

.menu-toggle span {
  display: block;
  width: 24px;
  height: 2px;
  background: var(--color-text);
  transition: all 0.3s;
}

.menu-toggle.open span:nth-child(1) { transform: translateY(7px) rotate(45deg); }
.menu-toggle.open span:nth-child(2) { opacity: 0; }
.menu-toggle.open span:nth-child(3) { transform: translateY(-7px) rotate(-45deg); }

@media (max-width: 768px) {
  .menu-toggle { display: flex; }
  .nav-links {
    display: none;
    position: absolute;
    top: var(--header-height);
    right: 0;
    left: 0;
    background: #fff;
    flex-direction: column;
    padding: 20px 24px;
    gap: 16px;
    border-bottom: 1px solid var(--color-border);
    box-shadow: 0 8px 16px rgba(0,0,0,0.06);
  }
  .nav-links.open { display: flex; }
}
</style>
