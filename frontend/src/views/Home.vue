<script setup>
import { ref, computed, onMounted, watch, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { useSiteSettings } from '../composables/useSiteSettings'

const router = useRouter()
const reviewIndex = ref(0)
const loading = ref(true)
const { siteTagline } = useSiteSettings()
let reviewTimer = null

function startReviewTimer() {
  stopReviewTimer()
  reviewTimer = setInterval(nextReview, 5000)
}
function stopReviewTimer() {
  if (reviewTimer) { clearInterval(reviewTimer); reviewTimer = null }
}

const destinations = ref([])
const features = ref([])
const reviews = ref([])

onMounted(async () => {
  try {
    const [destRes, featRes, revRes] = await Promise.all([
      fetch('/api/content/destinations'),
      fetch('/api/content/features'),
      fetch('/api/content/reviews'),
    ])
    if (destRes.ok) destinations.value = await destRes.json()
    if (featRes.ok) features.value = await featRes.json()
    if (revRes.ok) reviews.value = await revRes.json()
  } catch {} finally { loading.value = false }
})

function nextReview() {
  reviewIndex.value = (reviewIndex.value + 1) % Math.max(reviews.value.length, 1)
}
function prevReview() {
  const n = reviews.value.length || 1
  reviewIndex.value = (reviewIndex.value - 1 + n) % n
}

function goToReview(i) {
  reviewIndex.value = i
}

const displayedReviews = computed(() => {
  const n = reviews.value.length
  if (n < 3) return []
  const center = reviewIndex.value
  // Show 3 cards: -1 0 +1 offsets, wrapping around
  const offsets = [-1, 0, 1]
  return offsets.map(offset => {
    const idx = ((center + offset) % n + n) % n
    return { ...reviews.value[idx], originalIndex: idx }
  })
})

function getCardClass(index) {
  // index is position in displayedReviews (0-4), with 2 being center
  return `review-card-${index}`
}

function getCardStyle(index) {
  // Just z-index; positioning & effects handled by CSS classes
  const offset = index - 2
  const absOffset = Math.abs(offset)
  return { zIndex: 3 - absOffset }
}

// Keep timer in sync with review index changes
watch(reviewIndex, () => { startReviewTimer() })
onMounted(() => { startReviewTimer() })

function getPlatformIcon(platform) {
  const icons = { x: '𝕏', google: 'G', tripadvisor: '🦉', facebook: 'f', instagram: '📷' }
  return icons[platform] || '💬'
}

function getPlatformLabel(platform) {
  const labels = { x: 'X', google: 'Google', tripadvisor: 'TripAdvisor', facebook: 'Facebook', instagram: 'Instagram' }
  return labels[platform] || 'Other'
}
</script>

<template>
  <div>
    <!-- Hero -->
    <section class="hero">
      <div class="container hero-content">
        <h1>Discover China with a Local Guide</h1>
        <p v-if="siteTagline" class="hero-sub">{{ siteTagline }}</p>
        <p v-else class="hero-sub">Personalized tours in Beijing, Shanghai &amp; Hong Kong — spoken in your language.</p>
        <div class="hero-actions">
          <router-link to="/tours" class="btn btn-primary">Browse Tours</router-link>
          <router-link to="/contact" class="btn btn-outline">Contact Me</router-link>
        </div>
      </div>
    </section>

    <!-- Destinations -->
    <section class="destinations" v-if="destinations.length > 0">
      <div class="container">
        <h2 class="section-title">Where We Go</h2>
        <p class="section-subtitle">Incredible cities, one dedicated local guide.</p>
        <div class="grid-3">
          <div
            v-for="d in destinations"
            :key="d.name"
            class="card dest-card"
            @click="router.push('/tours')"
          >
            <div class="dest-icon" v-html="d.icon"></div>
            <h3>{{ d.name }}</h3>
            <p>{{ d.description }}</p>
            <a class="link-arrow">Learn more &rarr;</a>
          </div>
        </div>
      </div>
    </section>

    <!-- Features -->
    <section class="features" style="background: var(--color-bg-alt);" v-if="features.length > 0">
      <div class="container">
        <h2 class="section-title">Why Travel With Me</h2>
        <p class="section-subtitle">I make sure every trip is safe, fun, and truly memorable.</p>
        <div class="grid-2">
          <div v-for="f in features" :key="f.title" class="feature-item">
            <span class="feature-icon" v-html="f.icon"></span>
            <h3>{{ f.title }}</h3>
            <p>{{ f.description }}</p>
          </div>
        </div>
      </div>
    </section>

    <!-- Reviews -->
    <section class="reviews" v-if="!loading && reviews.length >= 3">
      <div class="container" style="max-width: 1000px;">
        <h2 class="section-title">What Travelers Say</h2>
        <p class="section-subtitle">Real feedback from real guests.</p>
        <div class="reviews-3d" @mouseenter="stopReviewTimer" @mouseleave="startReviewTimer">
          <button class="carousel-btn prev" @click="prevReview">&lsaquo;</button>

          <div class="reviews-stage">
            <div
              v-for="(rev, i) in displayedReviews"
              :key="rev.id"
              class="review-stage-item"
              :class="getCardClass(i)"
              :style="getCardStyle(i)"
              @click="goToReview(rev.originalIndex)"
            >
              <div class="review-inner">
                <div class="review-top">
                  <div>
                    <div class="review-header-mini">
                      <span class="platform-icon mini" :class="rev.platform">{{ getPlatformIcon(rev.platform) }}</span>
                      <span class="review-source">{{ getPlatformLabel(rev.platform) }}</span>
                      <span v-if="rev.username" class="review-username-mini">{{ rev.username }}</span>
                    </div>
                    <div class="review-stars-mini" v-if="rev.show_rating">
                      <span v-for="n in 5" :key="n" class="star-mini" :class="{ filled: n <= (rev.rating || 5) }">&#9733;</span>
                    </div>
                  </div>
                  <a v-if="rev.source_url" :href="rev.source_url" target="_blank" rel="noopener noreferrer" class="view-original">&nearr;</a>
                </div>
                <p class="review-quote">&ldquo;{{ rev.text }}&rdquo;</p>
                <p class="review-by" v-if="rev.source_name">&mdash; {{ rev.source_name }}</p>
              </div>
            </div>
          </div>

          <button class="carousel-btn next" @click="nextReview">&rsaquo;</button>
        </div>
        <div class="review-dots">
          <button
            v-for="(_, i) in reviews"
            :key="i"
            :class="{ active: i === reviewIndex }"
            @click="goToReview(i)"
          ></button>
        </div>
      </div>
    </section>

    <!-- CTA -->
    <section class="cta-banner">
      <div class="container" style="text-align: center;">
        <h2 style="color: #fff; margin-bottom: 12px;">Ready to Start Your China Adventure?</h2>
        <p style="color: rgba(255,255,255,0.85); margin-bottom: 28px;">Send me a message and I'll create a custom itinerary just for you.</p>
        <router-link to="/contact" class="btn" style="background: #fff; color: var(--color-primary); font-weight: 700;">Get Your Free Quote</router-link>
      </div>
    </section>
  </div>
</template>

<style scoped>
.hero {
  background: linear-gradient(135deg,
      color-mix(in srgb, var(--hero-gradient-start) 88%, transparent),
      color-mix(in srgb, var(--hero-gradient-end) 92%, transparent)),
    url('https://images.unsplash.com/photo-1508804185872-d7badad00f7d?w=1600&q=80') center/cover no-repeat;
  min-height: 560px;
  display: flex;
  align-items: center;
  justify-content: center;
  text-align: center;
  padding: 60px 24px;
  color: #fff;
}

.hero h1 {
  font-size: 2.8rem;
  font-weight: 800;
  line-height: 1.2;
  margin-bottom: 16px;
}

.hero-sub {
  font-size: 1.15rem;
  opacity: 0.9;
  margin-bottom: 32px;
  max-width: 560px;
  margin-left: auto;
  margin-right: auto;
}

.hero-actions {
  display: flex;
  gap: 16px;
  justify-content: center;
  flex-wrap: wrap;
}

.dest-card {
  padding: 32px 24px;
  text-align: center;
  cursor: pointer;
}

.dest-icon {
  font-size: 3rem;
  margin-bottom: 16px;
}

.dest-card h3 {
  font-size: 1.3rem;
  margin-bottom: 8px;
}

.dest-card p {
  color: var(--color-text-light);
  margin-bottom: 16px;
}

.link-arrow {
  color: var(--color-primary);
  font-weight: 600;
  font-size: 0.9rem;
}

.feature-item {
  padding: 24px;
  background: #fff;
  border-radius: 12px;
  text-align: center;
  box-shadow: 0 1px 6px rgba(0,0,0,0.06);
}

.feature-icon {
  display: block;
  font-size: 2.4rem;
  margin-bottom: 12px;
}

.feature-item h3 {
  margin-bottom: 8px;
  font-size: 1.1rem;
}

.feature-item p {
  color: var(--color-text-light);
  font-size: 0.95rem;
}

/* ===== Reviews 3D Carousel ===== */
/* ===== Reviews 3D Carousel ===== */
.reviews-3d {
  position: relative;
  margin-bottom: 20px;
}

.reviews-stage {
  display: flex;
  align-items: stretch;
  justify-content: center;
  gap: 0;
  perspective: 1200px;
  min-height: 320px;
  position: relative;
}

.review-stage-item {
  width: 45%;
  max-width: 360px;
  flex-shrink: 0;
  cursor: pointer;
  transition: transform 0.6s cubic-bezier(.4,0,.2,1), opacity 0.6s ease, filter 0.6s ease;
  transform-origin: center center;
}

/* Center (index 1) — sharp, full size */
.review-card-1 {
  opacity: 1 !important;
  filter: blur(0) !important;
  z-index: 3 !important;
  transform: scale(1) rotateY(0deg) translateX(0) !important;
}

/* Left (index 0) — scaled, rotated, blurred */
.review-card-0 {
  transform: scale(0.85) rotateY(12deg);
  opacity: 0.5;
  filter: blur(2px);
  z-index: 2 !important;
  cursor: pointer;
}

/* Right (index 2) — mirrored of left */
.review-card-2 {
  transform: scale(0.85) rotateY(-12deg);
  opacity: 0.5;
  filter: blur(2px);
  z-index: 2 !important;
  cursor: pointer;
}

.review-inner {
  background: #fff;
  border-radius: 16px;
  padding: 24px;
  box-shadow: 0 4px 24px rgba(0,0,0,0.1);
  height: 100%;
  display: flex;
  flex-direction: column;
  border: 2px solid transparent;
  transition: border-color 0.3s;
}

.review-card-2 .review-inner {
  border-color: var(--color-primary);
}
.review-card-2 .review-inner:hover {
  border-color: var(--color-primary-dark, #9b1830);
}

.review-top {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  margin-bottom: 14px;
}

.review-header-mini {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.platform-icon.mini {
  width: 26px;
  height: 26px;
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.85rem;
  font-weight: 700;
  background: #f0f0f0;
  color: #fff;
}
.platform-icon.mini.x { background: #000; }
.platform-icon.mini.google { background: #4285f4; }
.platform-icon.mini.tripadvisor { background: #00af87; }
.platform-icon.mini.facebook { background: #1877f2; }
.platform-icon.mini.instagram {
  background: linear-gradient(45deg, #f09433, #e6683c, #dc2743, #cc2366, #bc1888);
}

.review-source {
  font-size: 0.85rem;
  font-weight: 600;
  color: var(--color-text);
}

.review-username-mini {
  font-size: 0.8rem;
  color: var(--color-text-light);
  margin-left: -4px;
}

.view-original {
  font-size: 1rem;
  color: var(--color-primary);
  text-decoration: none;
  opacity: 0.6;
  transition: opacity 0.2s;
}
.view-original:hover { opacity: 1; }

.review-stars-mini {
  display: flex;
  gap: 1px;
  margin-top: 6px;
}
.review-stars-mini .star-mini {
  font-size: 0.95rem;
  color: #e5e7eb;
}
.review-stars-mini .star-mini.filled {
  color: #fbbf24;
}

.review-quote {
  font-size: 0.95rem;
  line-height: 1.65;
  font-style: italic;
  color: var(--color-text);
  margin: 0 0 10px;
  flex: 1;
  display: -webkit-box;
  -webkit-line-clamp: 5;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.review-by {
  margin: 0;
  color: var(--color-text-light);
  font-size: 0.85rem;
}

.carousel-btn {
  background: none;
  border: 2px solid var(--color-border);
  border-radius: 50%;
  width: 40px;
  height: 40px;
  cursor: pointer;
  font-size: 1.3rem;
  color: var(--color-text-light);
  flex-shrink: 0;
  transition: all 0.2s;
  position: absolute;
  top: 50%;
  transform: translateY(-50%);
  z-index: 5;
}

.carousel-btn.prev { left: -10px; }
.carousel-btn.next { right: -10px; }

.carousel-btn:hover {
  border-color: var(--color-primary);
  color: var(--color-primary);
  box-shadow: 0 2px 8px rgba(0,0,0,0.15);
}

.review-dots {
  display: flex;
  justify-content: center;
  gap: 8px;
}

.review-dots button {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  border: 2px solid var(--color-border);
  background: transparent;
  cursor: pointer;
  transition: all 0.2s;
}

.review-dots button.active {
  background: var(--color-primary);
  border-color: var(--color-primary);
  transform: scale(1.3);
}

@media (max-width: 768px) {
  .reviews-stage {
    perspective: none;
    min-height: auto;
  }
  .review-stage-item {
    width: 90% !important;
    max-width: none !important;
    opacity: 1 !important;
    filter: blur(0) !important;
    pointer-events: auto !important;
    z-index: 1 !important;
    margin: 0 auto !important;
  }
  .review-card-0, .review-card-2 {
    transform: scale(0.95) rotateY(0deg) !important;
    opacity: 0.35 !important;
  }
  .carousel-btn.prev { left: 2px; }
  .carousel-btn.next { right: 2px; }
}

.cta-banner {
  background: linear-gradient(135deg, var(--color-primary), var(--color-primary-dark));
  padding: 64px 24px;
}
</style>
