<script setup>
import { ref, onMounted } from 'vue'

const itineraries = ref([])
const services = ref([])
const loading = ref(true)
const expanded = ref(null)
const lightboxImage = ref('')
const lightboxTitle = ref('')

function openLightbox(imgUrl, title) {
  if (!imgUrl) return
  lightboxImage.value = imgUrl
  lightboxTitle.value = title || ''
}
function closeLightbox() {
  lightboxImage.value = ''
  lightboxTitle.value = ''
}

onMounted(async () => {
  try {
    const res = await fetch('/api/content/itineraries')
    if (res.ok) itineraries.value = await res.json()
  } catch {} finally { loading.value = false }

  try {
    const res = await fetch('/api/content/itinerary-services')
    if (res.ok) services.value = await res.json()
  } catch {}
})

function toggle(index) {
  expanded.value = expanded.value === index ? null : index
}

function formatDays(d) {
  return typeof d === 'number' && d > 0 ? `${d} Days` : '-'
}
</script>

<template>
  <div class="itineraries-page">
    <section class="page-hero">
        <h1>Sample Itineraries</h1>
        <p>These are starting points — every trip gets customized for you.</p>
      </section>

    <section>
      <div class="container">
        <div v-if="loading" style="text-align:center;padding:60px;color:#999;">Loading...</div>
        <template v-else-if="itineraries.length">
          <div v-for="(tour, i) in itineraries" :key="tour.id" class="itinerary-card">
            <div class="itinerary-header" @click="toggle(i)">
              <div class="itinerary-meta">
                <span class="itinerary-tag">{{ tour.tag || '' }}</span>
                <h2>{{ tour.title }}</h2>
                <span class="itinerary-days">{{ formatDays(tour.days) }}</span>
                <span class="itinerary-price">{{ tour.price_text || '' }}</span>
              </div>
              <button class="expand-icon" :class="{ open: expanded === i }">&#x25BC;</button>
            </div>

            <div v-if="expanded === i" class="itinerary-body">
              <div class="grid-2">
                <div class="columns">
                  <div class="column">
                    <h3>Includes</h3>
                    <ul>
                      <li v-for="item in (tour.includes || [])" :key="item">&#x2714; {{ item }}</li>
                    </ul>
                  </div>
                  <div class="column">
                    <h3>Excludes</h3>
                    <ul>
                      <li v-for="item in (tour.excludes || [])" :key="item">&#x2718; {{ item }}</li>
                    </ul>
                  </div>
                </div>
                <div class="schedule-list">
                  <h3>Daily Schedule</h3>
                  <div v-for="day in (tour.days_list || [])" :key="day.id" class="day-block">
                    <h4>{{ day.day_label }} — {{ day.title }}</h4>
                    <ul>
                      <li v-for="item in (day.items || [])" :key="item">&mdash; {{ item }}</li>
                    </ul>
                  </div>
                </div>
              </div>
              <div style="text-align: center; margin-top: 32px;">
                <router-link to="/contact" class="btn btn-primary">Request This Itinerary</router-link>
              </div>
            </div>
          </div>
        </template>
        <div v-else style="text-align:center;padding:60px;color:#999;">No itineraries available yet.</div>
      </div>
    </section>

    <!-- Travel services -->
    <section v-if="services.length" class="services-section">
      <div class="container">
        <h2 class="section-title">Beyond the Itinerary</h2>
        <p class="section-subtitle">Extra services we arrange so you can travel worry-free.</p>
        <div class="services-grid">
          <div v-for="s in services" :key="s.id" class="service-card">
            <div v-if="s.image_url" class="service-img service-img-clickable" @click="openLightbox(s.image_url, s.title)">
              <img :src="s.image_url" :alt="s.title" />
            </div>
            <div v-else class="service-img service-img-placeholder">
              <span v-html="s.icon || '&#x1F9F3;'"></span>
            </div>
            <div class="service-text">
              <h3><span class="service-icon" v-html="s.icon || ''"></span>{{ s.title }}</h3>
              <p>{{ s.description }}</p>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- Lightbox -->
    <div v-if="lightboxImage" class="lightbox" @click="closeLightbox">
      <div class="lightbox-content" @click.stop>
        <img :src="lightboxImage" :alt="lightboxTitle" />
        <div v-if="lightboxTitle" class="lightbox-caption">{{ lightboxTitle }}</div>
        <button class="lightbox-close" @click="closeLightbox" aria-label="Close">&#10005;</button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.itinerary-card {
  border: 1px solid var(--color-border);
  border-radius: 12px;
  margin-bottom: 20px;
  overflow: hidden;
  transition: box-shadow 0.2s;
}

.itinerary-card:hover {
  box-shadow: 0 4px 16px rgba(0,0,0,0.08);
}

.itinerary-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 24px 28px;
  cursor: pointer;
  background: #fff;
}

.itinerary-header:hover {
  background: var(--color-bg-alt);
}

.itinerary-meta {
  display: flex;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
}

.itinerary-tag {
  background: var(--color-primary);
  color: #fff;
  font-size: 0.75rem;
  font-weight: 700;
  padding: 3px 10px;
  border-radius: 20px;
  text-transform: uppercase;
}

.itinerary-meta h2 {
  font-size: 1.2rem;
}

.itinerary-days,
.itinerary-price {
  font-size: 0.9rem;
  color: var(--color-text-light);
}

.expand-icon {
  background: none;
  border: none;
  font-size: 1.2rem;
  color: var(--color-text-light);
  cursor: pointer;
  transition: transform 0.3s;
}

.expand-icon.open {
  transform: rotate(180deg);
}

.itinerary-body {
  padding: 28px;
  border-top: 1px solid var(--color-border);
  background: var(--color-bg-alt);
}

.column h3 {
  font-size: 1rem;
  margin-bottom: 12px;
  color: var(--color-primary);
}

.column ul,
.day-block ul {
  list-style: none;
  font-size: 0.95rem;
  color: var(--color-text-light);
}

.day-block h4 {
  font-size: 0.95rem;
  margin: 16px 0 6px;
  color: var(--color-text);
}

.day-block:first-child h4 {
  margin-top: 0;
}

/* Travel services */
.services-section {
  background: var(--color-bg-alt);
  padding: 60px 0;
}

.services-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 24px;
  margin-top: 36px;
}

.service-card {
  background: #fff;
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  transition: transform 0.2s, box-shadow 0.2s;
}

.service-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.1);
}

.service-img {
  width: 100%;
  height: 160px;
  overflow: hidden;
}

.service-img-clickable {
  cursor: zoom-in;
}
.service-img-clickable:hover img {
  transform: scale(1.05);
}

.service-img img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
  transition: transform 0.3s ease;
}

.service-img-placeholder {
  background: linear-gradient(135deg, #f0e0e4, #e8d5d9);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 2.5rem;
}

.service-text {
  padding: 20px;
}

.service-text h3 {
  font-size: 1.05rem;
  font-weight: 700;
  color: var(--color-primary);
  margin-bottom: 8px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.service-icon {
  font-size: 1.2rem;
}

.service-text p {
  font-size: 0.9rem;
  line-height: 1.6;
  color: var(--color-text-light);
  margin: 0;
}

/* Lightbox */
.lightbox {
  position: fixed; inset: 0; background: rgba(0, 0, 0, 0.85);
  display: flex; align-items: center; justify-content: center; z-index: 999; padding: 24px; cursor: zoom-out;
}
.lightbox-content { position: relative; max-width: 90vw; max-height: 90vh; }
.lightbox-content img { max-width: 90vw; max-height: 82vh; border-radius: 8px; display: block; object-fit: contain; }
.lightbox-caption { text-align: center; color: #fff; font-size: 1rem; margin-top: 12px; font-weight: 600; }
.lightbox-close {
  position: absolute; top: -16px; right: -16px; width: 40px; height: 40px; border-radius: 50%;
  background: #fff; color: #333; border: none; font-size: 1.1rem; cursor: pointer;
  display: flex; align-items: center; justify-content: center; box-shadow: 0 2px 8px rgba(0,0,0,0.3); transition: transform 0.2s;
}
.lightbox-close:hover { transform: scale(1.1); }
</style>
