<script setup>
import { ref, onMounted } from 'vue'

const settings = ref({ about_photo_url: '', about_bio: '', about_philosophy: '', about_languages: '' })
const loading = ref(true)
const lightboxImage = ref('')
const lightboxTitle = ref('')

function openLightbox() {
  if (!settings.value.about_photo_url) return
  lightboxImage.value = settings.value.about_photo_url
  lightboxTitle.value = 'Wendy, your tour guide'
}
function closeLightbox() {
  lightboxImage.value = ''
  lightboxTitle.value = ''
}

onMounted(async () => {
  try {
    const res = await fetch('/api/content/site-settings')
    if (res.ok) {
      const data = await res.json()
      Object.assign(settings.value, {
        about_photo_url: data.about_photo_url || '',
        about_bio: data.about_bio || '',
        about_philosophy: data.about_philosophy || '',
        about_languages: data.about_languages || '',
      })
    }
  } catch {} finally { loading.value = false }
})

function parseLines(text) {
  if (!text) return []
  return text.split('\n').map(s => s.trim()).filter(Boolean)
}

function parseLanguages(text) {
  return parseLines(text).map(line => {
    // Split on ' — ' or ' - ' or just ' —'
    const parts = line.split(' — ')
    return { name: parts[0].trim(), level: parts.slice(1).join(' — ').trim() || '-' }
  })
}
</script>

<template>
  <div class="about-page">
    <section class="page-hero">
        <h1>About Me</h1>
        <p>Your friend in Beijing.</p>
      </section>

    <section>
      <div class="container about-grid">
        <div class="about-photo">
          <div v-if="settings.about_photo_url" class="photo-clickable" @click="openLightbox">
            <img
              class="about-photo-img"
              :src="settings.about_photo_url"
              alt="Wendy, your tour guide"
            />
          </div>
          <div v-else class="photo-placeholder">
            <span>&#x1F464;</span>
            <p>Your Photo Here</p>
          </div>
        </div>
        <div class="about-content" v-if="!loading">
          <h2 style="font-size: 1.6rem; margin-bottom: 16px;">Hi, I'm Your Local Guide!</h2>
          <div v-for="(para, i) in parseLines(settings.about_bio)" :key="i" style="margin-bottom: 16px; line-height: 1.8; color: var(--color-text-light);">{{ para }}</div>

          <div class="philosophy">
            <h3 style="font-size: 1.1rem; margin-bottom: 12px;">Travel Philosophy</h3>
            <ul style="list-style: none; display: flex; flex-direction: column; gap: 8px;">
              <li v-for="p in parseLines(settings.about_philosophy)" :key="p">&#x2714; {{ p }}</li>
            </ul>
          </div>

          <div class="languages" style="margin-top: 24px;">
            <h3 style="font-size: 1.1rem; margin-bottom: 12px;">Languages</h3>
            <div style="display: flex; gap: 12px; flex-wrap: wrap;">
              <span v-for="lang in parseLanguages(settings.about_languages)" :key="lang.name" class="lang-badge">{{ lang.name }} &mdash; {{ lang.level }}</span>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section style="background: var(--color-bg-alt); text-align: center;">
      <div class="container">
        <h2 style="margin-bottom: 16px;">Let's Work Together</h2>
        <p style="color: var(--color-text-light); margin-bottom: 24px; max-width: 520px; margin-left: auto; margin-right: auto;">
          Send me a message with your travel dates and interests, and I'll design a trip that fits you perfectly.
        </p>
        <router-link to="/contact" class="btn btn-primary">Contact Me</router-link>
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
.about-grid {
  display: grid;
  grid-template-columns: 320px 1fr;
  gap: 48px;
  align-items: start;
  margin-top: 40px;
}

.photo-clickable {
  cursor: zoom-in;
  border-radius: 16px;
  overflow: hidden;
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}
.photo-clickable:hover {
  transform: scale(1.02);
  box-shadow: 0 8px 32px rgba(0,0,0,0.15);
}
.about-photo-img {
  width: 320px;
  height: 380px;
  object-fit: cover;
  object-position: center;
  display: block;
}

.photo-placeholder {
  width: 320px;
  height: 380px;
  background: linear-gradient(135deg, #f0e0e4, #e8d5d9);
  border-radius: 16px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  font-size: 4rem;
  color: var(--color-text-light);
}

.photo-placeholder p {
  font-size: 0.9rem;
  margin-top: 8px;
}

.languages .lang-badge {
  background: #fff;
  padding: 6px 16px;
  border-radius: 20px;
  font-size: 0.9rem;
  border: 1px solid var(--color-border);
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
