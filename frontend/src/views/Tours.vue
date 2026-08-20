<script setup>
import { ref, computed, onMounted } from 'vue'

const tours = ref([])
const loading = ref(true)
const activeTab = ref('')
const lightboxImage = ref('')
const lightboxTitle = ref('')

function openLightbox(h) {
  if (!h.image_url) return
  lightboxImage.value = h.image_url
  lightboxTitle.value = h.title
}

function closeLightbox() {
  lightboxImage.value = ''
  lightboxTitle.value = ''
}

onMounted(async () => {
  try {
    const res = await fetch('/api/content/tours')
    if (res.ok) {
      const data = await res.json()
      // Filter out hidden tours
      tours.value = data.filter(t => t.active !== false)
      // Set first active tour as default
      if (tours.value.length > 0) {
        activeTab.value = tours.value[0].slug
      }
    }
  } catch {} finally { loading.value = false }
})

// Build cities object keyed by slug for use in template
const cities = computed(() => {
  return Object.fromEntries(
    tours.value.map(t => [
      t.slug,
      {
        label: t.label,
        tagline: t.tagline || '',
        description: t.description,
        highlights: (t.highlights || []).map(h => ({ title: h.title, desc: h.description, image_url: h.image_url || '' })),
        image: t.image_url || '',
      },
    ])
  )
})

// Get tab keys and labels in order
const tabList = computed(() => {
  return tours.value.map(t => ({ key: t.slug, label: t.label }))
})
</script>

<template>
  <div class="tours-page">
    <!-- Loading -->
    <div v-if="loading" style="text-align:center;padding:60px;color:#999;">Loading...</div>

    <!-- Content -->
    <template v-else-if="tabList.length > 0">
      <!-- Hero -->
      <section class="page-hero" :style="{ '--hero-img': `url(${cities[activeTab]?.image})` }">
        <div class="container hero-overlay">
          <h1>{{ cities[activeTab]?.label }}</h1>
          <p class="hero-tagline">{{ cities[activeTab]?.tagline }}</p>
        </div>
      </section>

      <!-- City Tabs -->
      <section class="city-tabs-section">
        <div class="container">
          <div class="tabs">
            <button
              v-for="tab in tabList"
              :key="tab.key"
              :class="{ active: activeTab === tab.key }"
              @click="activeTab = tab.key"
            >
              {{ tab.label }}
            </button>
          </div>
        </div>
      </section>

      <!-- Active City Content -->
      <section class="city-content">
        <div class="container city-detail">
          <p class="city-desc">{{ cities[activeTab]?.description }}</p>

          <h2 class="section-heading">Top Highlights</h2>

          <div class="highlight-grid">
            <div v-for="h in cities[activeTab]?.highlights" :key="h.title" class="highlight-card">
              <div v-if="h.image_url" class="highlight-img" @click="openLightbox(h)">
                <img :src="h.image_url" :alt="h.title" />
              </div>
              <div v-else class="highlight-img highlight-img-placeholder">
                <span>&#x1F4CD;</span>
              </div>
              <div class="highlight-text">
                <h3>{{ h.title }}</h3>
                <p>{{ h.desc }}</p>
              </div>
            </div>
          </div>

          <div style="text-align: center; margin-top: 40px;">
            <router-link to="/contact" class="btn btn-primary">Plan Your {{ cities[activeTab]?.label }} Trip</router-link>
          </div>
        </div>
      </section>
    </template>

    <!-- Empty state -->
    <div v-else style="text-align:center;padding:60px;color:#999;">No tours available yet.</div>

    <!-- Lightbox -->
    <div v-if="lightboxImage" class="lightbox" @click="closeLightbox">
      <div class="lightbox-content" @click.stop>
        <img :src="lightboxImage" :alt="lightboxTitle" />
        <div class="lightbox-caption">{{ lightboxTitle }}</div>
        <button class="lightbox-close" @click="closeLightbox" aria-label="Close">&#10005;</button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.page-hero {
  min-height: 320px;
  background: linear-gradient(rgba(0,0,0,0.4), rgba(0,0,0,0.4)), var(--hero-img) center/cover no-repeat;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  text-align: center;
}

.hero-overlay h1 {
  font-size: 2.6rem;
  font-weight: 800;
}

.hero-tagline {
  font-size: 1.15rem;
  opacity: 0.9;
  margin-top: 8px;
}

.city-tabs-section {
  padding: 0 0 20px;
}

.tabs {
  display: flex;
  justify-content: center;
  gap: 8px;
  border-bottom: 2px solid var(--color-border);
}

.tabs button {
  padding: 12px 32px;
  font-size: 1rem;
  font-weight: 600;
  background: none;
  border: none;
  border-bottom: 3px solid transparent;
  margin-bottom: -2px;
  cursor: pointer;
  color: var(--color-text-light);
  transition: all 0.2s;
}

.tabs button.active {
  color: var(--color-primary);
  border-bottom-color: var(--color-primary);
}

.city-content {
  padding-bottom: 80px;
}

.city-desc {
  font-size: 1.1rem;
  line-height: 1.8;
  color: var(--color-text-light);
  max-width: 720px;
  margin: 0 auto 40px;
  text-align: center;
}

.section-heading {
  text-align: center;
  font-size: 1.5rem;
  font-weight: 700;
  color: var(--color-text);
  margin-bottom: 32px;
}

.highlight-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 24px;
  max-width: 900px;
  margin: 0 auto;
}

.highlight-card {
  background: var(--color-bg-alt);
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  transition: transform 0.2s, box-shadow 0.2s;
}

.highlight-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.1);
}

.highlight-img {
  width: 100%;
  height: 180px;
  overflow: hidden;
  cursor: pointer;
}

.highlight-img img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

.highlight-img-placeholder {
  background: linear-gradient(135deg, #f0e0e4, #e8d5d9);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 2.5rem;
}

.highlight-text {
  padding: 20px;
}

.highlight-text h3 {
  font-size: 1.1rem;
  margin-bottom: 8px;
  color: var(--color-primary);
  font-weight: 700;
}

.highlight-text p {
  font-size: 0.92rem;
  line-height: 1.6;
  color: var(--color-text-light);
  margin: 0;
}

/* Lightbox */
.lightbox {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.85);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 999;
  padding: 24px;
  cursor: zoom-out;
}

.lightbox-content {
  position: relative;
  max-width: 90vw;
  max-height: 90vh;
}

.lightbox-content img {
  max-width: 90vw;
  max-height: 82vh;
  border-radius: 8px;
  display: block;
  object-fit: contain;
}

.lightbox-caption {
  text-align: center;
  color: #fff;
  font-size: 1rem;
  margin-top: 12px;
  font-weight: 600;
}

.lightbox-close {
  position: absolute;
  top: -16px;
  right: -16px;
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: #fff;
  color: #333;
  border: none;
  font-size: 1.1rem;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.3);
  transition: transform 0.2s;
}

.lightbox-close:hover {
  transform: scale(1.1);
}
</style>
