<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const loading = ref(true)

// Stats
const stats = ref({
  destinations: 0,
  features: 0,
  reviews: 0,
  tours: 0,
  itineraries: 0,
  services: 0,
  messagesTotal: 0,
  messagesUnread: 0,
  messagesKey: 0,
  messagesInterested: 0,
  messagesConsultation: 0,
})

// Recent messages
const recentMessages = ref([])

// Site info
const siteName = ref('')
const siteTagline = ref('')

const PRIORITY_OPTIONS = [
  { value: 'key', label: '重点', color: '#c0392b', bg: '#fee2e2' },
  { value: 'interested', label: '意向', color: '#d97706', bg: '#fef3c7' },
  { value: 'consultation', label: '仅咨询', color: '#6b7280', bg: '#f3f4f6' },
]

function getPriorityOption(value) {
  return PRIORITY_OPTIONS.find(p => p.value === value) || PRIORITY_OPTIONS[2]
}

function formatDate(d) {
  if (!d) return '-'
  return new Date(d).toLocaleDateString(undefined, { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })
}

function getPriorityBadgeStyle(value) {
  const opt = getPriorityOption(value)
  return { background: opt.bg, color: opt.color, border: `1px solid ${opt.color}33` }
}

onMounted(async () => {
  try {
    // Fetch all content counts in parallel
    const [destRes, featRes, revRes, toursRes, itinRes, svcRes, siteRes, msgsRes, unreadRes] = await Promise.all([
      fetch('/api/content/destinations?include_inactive=true'),
      fetch('/api/content/features?include_inactive=true'),
      fetch('/api/content/reviews?include_inactive=true'),
      fetch('/api/content/tours'),
      fetch('/api/content/itineraries'),
      fetch('/api/content/itinerary-services?include_inactive=true'),
      fetch('/api/content/site-settings'),
      fetch('/api/admin/messages?include_ignored=true'),
      fetch('/api/admin/messages'),
    ])

    if (destRes.ok) { const data = await destRes.json(); stats.value.destinations = data.length }
    if (featRes.ok) { const data = await featRes.json(); stats.value.features = data.length }
    if (revRes.ok) { const data = await revRes.json(); stats.value.reviews = data.length }
    if (toursRes.ok) { const data = await toursRes.json(); stats.value.tours = data.length }
    if (itinRes.ok) { const data = await itinRes.json(); stats.value.itineraries = data.length }
    if (svcRes.ok) { const data = await svcRes.json(); stats.value.services = data.length }
    if (siteRes.ok) {
      const data = await siteRes.json()
      siteName.value = data.site_name || 'Wendy\'s China Tour'
      siteTagline.value = data.site_tagline || ''
    }
    if (msgsRes.ok) {
      const all = await msgsRes.json()
      stats.value.messagesTotal = all.length
      stats.value.messagesKey = all.filter(m => m.priority === 'key').length
      stats.value.messagesInterested = all.filter(m => m.priority === 'interested').length
      stats.value.messagesConsultation = all.filter(m => m.priority === 'consultation').length
      recentMessages.value = all.slice(0, 5)
    }
    if (unreadRes.ok) {
      const data = await unreadRes.json()
      stats.value.messagesUnread = data.length
    }
  } catch (e) {
    console.error('Dashboard load error:', e)
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div class="dashboard">
    <div v-if="loading" class="loading-state">
      <div class="loading-spinner"></div>
      <p>Loading dashboard...</p>
    </div>
    <template v-else>
      <!-- Welcome Banner -->
      <div class="welcome-banner">
        <div class="welcome-content">
          <div class="welcome-icon">👋</div>
          <div class="welcome-text">
            <h1>Welcome back, Admin</h1>
            <p class="welcome-sub">{{ siteName }}</p>
            <p class="welcome-tagline" v-if="siteTagline">{{ siteTagline }}</p>
          </div>
        </div>
        <router-link to="/" class="view-site-btn" target="_blank">
          <span class="view-site-icon">🌐</span>
          <span>View Live Site</span>
        </router-link>
      </div>

      <!-- Stats Grid -->
      <section class="stats-section">
        <div class="section-header">
          <h2 class="section-title">Content Overview</h2>
          <span class="section-subtitle">Manage your website content</span>
        </div>
        <div class="stats-grid">
          <div class="stat-card" @click="router.push('/admin/destinations')">
            <div class="stat-card-icon destinations">🗺️</div>
            <div class="stat-card-content">
              <div class="stat-card-number">{{ stats.destinations }}</div>
              <div class="stat-card-label">Destinations</div>
              <div class="stat-card-desc">Cities & places</div>
            </div>
            <div class="stat-card-arrow">→</div>
          </div>

          <div class="stat-card" @click="router.push('/admin/features')">
            <div class="stat-card-icon features">⭐</div>
            <div class="stat-card-content">
              <div class="stat-card-number">{{ stats.features }}</div>
              <div class="stat-card-label">Features</div>
              <div class="stat-card-desc">Why choose us</div>
            </div>
            <div class="stat-card-arrow">→</div>
          </div>

          <div class="stat-card" @click="router.push('/admin/reviews')">
            <div class="stat-card-icon reviews">💬</div>
            <div class="stat-card-content">
              <div class="stat-card-number">{{ stats.reviews }}</div>
              <div class="stat-card-label">Reviews</div>
              <div class="stat-card-desc">Client feedback</div>
            </div>
            <div class="stat-card-arrow">→</div>
          </div>

          <div class="stat-card" @click="router.push('/admin/tours')">
            <div class="stat-card-icon tours">🏛️</div>
            <div class="stat-card-content">
              <div class="stat-card-number">{{ stats.tours }}</div>
              <div class="stat-card-label">Tours</div>
              <div class="stat-card-desc">Tour packages</div>
            </div>
            <div class="stat-card-arrow">→</div>
          </div>

          <div class="stat-card" @click="router.push('/admin/itineraries')">
            <div class="stat-card-icon itineraries">📋</div>
            <div class="stat-card-content">
              <div class="stat-card-number">{{ stats.itineraries }}</div>
              <div class="stat-card-label">Itineraries</div>
              <div class="stat-card-desc">Daily schedules</div>
            </div>
            <div class="stat-card-arrow">→</div>
          </div>

          <div class="stat-card" @click="router.push('/admin/services')">
            <div class="stat-card-icon services">🛎️</div>
            <div class="stat-card-content">
              <div class="stat-card-number">{{ stats.services }}</div>
              <div class="stat-card-label">Services</div>
              <div class="stat-card-desc">Food, hotel, transfer</div>
            </div>
            <div class="stat-card-arrow">→</div>
          </div>
        </div>
      </section>

      <!-- Messages Section -->
      <section class="messages-section">
        <div class="section-header">
          <h2 class="section-title">Messages</h2>
          <router-link to="/admin/messages" class="view-all-link">View all →</router-link>
        </div>

        <div class="messages-grid">
          <!-- Message Stats -->
          <div class="msg-stats-panel">
            <div class="msg-stats-header">
              <div class="msg-stats-icon">📨</div>
              <div>
                <div class="msg-stats-title">Inbox Overview</div>
                <div class="msg-stats-subtitle">{{ stats.messagesTotal }} total messages</div>
              </div>
            </div>

            <div class="msg-stats-list">
              <div class="msg-stat-item total">
                <div class="msg-stat-info">
                  <div class="msg-stat-label">Total Messages</div>
                  <div class="msg-stat-value">{{ stats.messagesTotal }}</div>
                </div>
                <div class="msg-stat-bar">
                  <div class="msg-stat-bar-fill total" :style="{ width: stats.messagesTotal ? '100%' : '0%' }"></div>
                </div>
              </div>

              <div class="msg-stat-item unread" v-if="stats.messagesUnread > 0">
                <div class="msg-stat-info">
                  <div class="msg-stat-label">Unread</div>
                  <div class="msg-stat-value">{{ stats.messagesUnread }}</div>
                </div>
                <div class="msg-stat-bar">
                  <div class="msg-stat-bar-fill unread" :style="{ width: stats.messagesTotal ? (stats.messagesUnread / stats.messagesTotal * 100) + '%' : '0%' }"></div>
                </div>
              </div>

              <div class="msg-stat-item key">
                <div class="msg-stat-info">
                  <div class="msg-stat-label">重点客户</div>
                  <div class="msg-stat-value">{{ stats.messagesKey }}</div>
                </div>
                <div class="msg-stat-bar">
                  <div class="msg-stat-bar-fill key" :style="{ width: stats.messagesTotal ? (stats.messagesKey / stats.messagesTotal * 100) + '%' : '0%' }"></div>
                </div>
              </div>

              <div class="msg-stat-item interested">
                <div class="msg-stat-info">
                  <div class="msg-stat-label">意向客户</div>
                  <div class="msg-stat-value">{{ stats.messagesInterested }}</div>
                </div>
                <div class="msg-stat-bar">
                  <div class="msg-stat-bar-fill interested" :style="{ width: stats.messagesTotal ? (stats.messagesInterested / stats.messagesTotal * 100) + '%' : '0%' }"></div>
                </div>
              </div>

              <div class="msg-stat-item consultation">
                <div class="msg-stat-info">
                  <div class="msg-stat-label">仅咨询</div>
                  <div class="msg-stat-value">{{ stats.messagesConsultation }}</div>
                </div>
                <div class="msg-stat-bar">
                  <div class="msg-stat-bar-fill consultation" :style="{ width: stats.messagesTotal ? (stats.messagesConsultation / stats.messagesTotal * 100) + '%' : '0%' }"></div>
                </div>
              </div>
            </div>
          </div>

          <!-- Recent Messages -->
          <div class="recent-messages-panel">
            <div class="recent-msg-header">
              <div class="recent-msg-title">Recent Messages</div>
              <div class="recent-msg-count">{{ recentMessages.length }} of {{ stats.messagesTotal }}</div>
            </div>

            <div v-if="recentMessages.length === 0" class="empty-messages">
              <div class="empty-icon">📭</div>
              <p>No messages yet</p>
              <span>Messages from the contact form will appear here</span>
            </div>

            <div v-else class="recent-msg-list">
              <div
                v-for="m in recentMessages"
                :key="m.id"
                class="recent-msg-item"
                :class="{ unread: !m.read }"
              >
                <div class="recent-msg-top">
                  <div class="recent-msg-avatar">{{ m.name.charAt(0) }}</div>
                  <div class="recent-msg-main">
                    <div class="recent-msg-name">{{ m.name }}</div>
                    <div class="recent-msg-dest">{{ m.destination }}</div>
                  </div>
                  <span v-if="!m.read" class="unread-dot"></span>
                  <div class="recent-msg-time">{{ formatDate(m.created_at) }}</div>
                </div>
                <div class="recent-msg-text">{{ m.message }}</div>
                <div class="recent-msg-footer">
                  <span class="priority-badge" :style="getPriorityBadgeStyle(m.priority)">
                    {{ getPriorityOption(m.priority).label }}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- Quick Actions -->
      <section class="quick-actions-section">
        <div class="section-header">
          <h2 class="section-title">Quick Actions</h2>
          <span class="section-subtitle">Common tasks at your fingertips</span>
        </div>
        <div class="quick-actions-grid">
          <router-link to="/admin/settings" class="quick-action-card">
            <div class="quick-action-icon">⚙️</div>
            <div class="quick-action-text">
              <div class="quick-action-title">Site Settings</div>
              <div class="quick-action-desc">Manage global settings</div>
            </div>
          </router-link>

          <router-link to="/admin/themes" class="quick-action-card">
            <div class="quick-action-icon">🎨</div>
            <div class="quick-action-text">
              <div class="quick-action-title">Themes</div>
              <div class="quick-action-desc">Customize appearance</div>
            </div>
          </router-link>

          <router-link to="/admin/messages" class="quick-action-card">
            <div class="quick-action-icon">📨</div>
            <div class="quick-action-text">
              <div class="quick-action-title">Messages</div>
              <div class="quick-action-desc">View all inquiries</div>
            </div>
          </router-link>

          <router-link to="/" target="_blank" class="quick-action-card">
            <div class="quick-action-icon">🌐</div>
            <div class="quick-action-text">
              <div class="quick-action-title">View Site</div>
              <div class="quick-action-desc">See live website</div>
            </div>
          </router-link>
        </div>
      </section>
    </template>
  </div>
</template>

<style scoped>
.dashboard {
  padding: 16px 24px;
  max-width: 1400px;
  margin: 0 auto;
}

.loading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 400px;
  color: #666;
}
.loading-spinner {
  width: 40px;
  height: 40px;
  border: 3px solid #f3f3f3;
  border-top: 3px solid var(--color-primary, #C41E3A);
  border-radius: 50%;
  animation: spin 1s linear infinite;
}
@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

/* Welcome Banner */
.welcome-banner {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: linear-gradient(135deg, var(--color-primary, #C41E3A) 0%, #9b1830 100%);
  border-radius: 12px;
  padding: 16px 24px;
  margin-bottom: 14px;
  box-shadow: 0 4px 16px rgba(196, 30, 58, 0.2);
}
.welcome-content {
  display: flex;
  align-items: center;
  gap: 14px;
}
.welcome-icon {
  font-size: 1.75rem;
  width: 44px;
  height: 44px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255,255,255,0.2);
  border-radius: 12px;
}
.welcome-text h1 {
  font-size: 1.25rem;
  font-weight: 700;
  color: #fff;
  margin: 0 0 2px 0;
}
.welcome-sub {
  font-size: 0.85rem;
  color: rgba(255,255,255,0.95);
  margin: 0;
}
.welcome-tagline {
  font-size: 0.8rem;
  color: rgba(255,255,255,0.75);
  margin: 0;
}
.view-site-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 16px;
  background: rgba(255,255,255,0.15);
  border: 1px solid rgba(255,255,255,0.3);
  border-radius: 10px;
  color: #fff;
  text-decoration: none;
  font-size: 0.85rem;
  font-weight: 500;
  transition: all 0.2s;
}
.view-site-btn:hover {
  background: rgba(255,255,255,0.25);
  transform: translateY(-2px);
}
.view-site-icon {
  font-size: 1.1rem;
}

/* Section Headers */
.section-header {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 12px;
}
.section-title {
  font-size: 1.05rem;
  font-weight: 700;
  color: #1a1a2e;
  margin: 0;
}
.section-subtitle {
  font-size: 0.8rem;
  color: #6b7280;
}
.view-all-link {
  font-size: 0.875rem;
  color: var(--color-primary, #C41E3A);
  text-decoration: none;
  font-weight: 500;
}
.view-all-link:hover {
  text-decoration: underline;
}

/* Stats Section */
.stats-section {
  margin-bottom: 14px;
}
.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
  gap: 12px;
}
.stat-card {
  display: flex;
  align-items: center;
  gap: 12px;
  background: #fff;
  border-radius: 12px;
  padding: 14px 16px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
  cursor: pointer;
  transition: all 0.2s;
  position: relative;
  overflow: hidden;
}
.stat-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 3px;
  background: linear-gradient(90deg, var(--color-primary, #C41E3A), #9b1830);
  opacity: 0;
  transition: opacity 0.2s;
}
.stat-card:hover {
  transform: translateY(-3px);
  box-shadow: 0 6px 20px rgba(0,0,0,0.1);
}
.stat-card:hover::before {
  opacity: 1;
}
.stat-card-icon {
  font-size: 1.5rem;
  width: 44px;
  height: 44px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 12px;
  flex-shrink: 0;
}
.stat-card-icon.destinations { background: linear-gradient(135deg, #fef3c7, #fde68a); }
.stat-card-icon.features { background: linear-gradient(135deg, #dbeafe, #bfdbfe); }
.stat-card-icon.reviews { background: linear-gradient(135deg, #d1fae5, #a7f3d0); }
.stat-card-icon.tours { background: linear-gradient(135deg, #fce7f3, #fbcfe8); }
.stat-card-icon.itineraries { background: linear-gradient(135deg, #e0e7ff, #c7d2fe); }
.stat-card-icon.services { background: linear-gradient(135deg, #fce7f3, #fbcfe8); }

.stat-card-content {
  flex: 1;
  min-width: 0;
}
.stat-card-number {
  font-size: 1.5rem;
  font-weight: 800;
  color: #1a1a2e;
  line-height: 1;
  margin-bottom: 2px;
}
.stat-card-label {
  font-size: 0.85rem;
  font-weight: 600;
  color: #374151;
  margin-bottom: 0;
}
.stat-card-desc {
  font-size: 0.75rem;
  color: #9ca3af;
}
.stat-card-arrow {
  font-size: 1rem;
  color: #d1d5db;
  transition: transform 0.2s;
}
.stat-card:hover .stat-card-arrow {
  transform: translateX(4px);
  color: var(--color-primary, #C41E3A);
}

/* Messages Section */
.messages-section {
  margin-bottom: 14px;
}
.messages-grid {
  display: grid;
  grid-template-columns: 320px 1fr;
  gap: 16px;
}

/* Message Stats Panel */
.msg-stats-panel {
  background: #fff;
  border-radius: 12px;
  padding: 16px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
}
.msg-stats-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 16px;
  padding-bottom: 12px;
  border-bottom: 1px solid #f3f4f6;
}
.msg-stats-icon {
  font-size: 1.25rem;
  width: 36px;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #fef3c7, #fde68a);
  border-radius: 10px;
}
.msg-stats-title {
  font-size: 0.9rem;
  font-weight: 600;
  color: #1a1a2e;
}
.msg-stats-subtitle {
  font-size: 0.75rem;
  color: #6b7280;
}

.msg-stats-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.msg-stat-item {
  padding: 4px 0;
}
.msg-stat-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 6px;
}
.msg-stat-label {
  font-size: 0.8rem;
  color: #4b5563;
  font-weight: 500;
}
.msg-stat-value {
  font-size: 1rem;
  font-weight: 700;
  color: #1a1a2e;
}
.msg-stat-bar {
  height: 5px;
  background: #f3f4f6;
  border-radius: 3px;
  overflow: hidden;
}
.msg-stat-bar-fill {
  height: 100%;
  border-radius: 3px;
  transition: width 0.3s;
}
.msg-stat-bar-fill.total { background: linear-gradient(90deg, var(--color-primary, #C41E3A), #9b1830); }
.msg-stat-bar-fill.unread { background: linear-gradient(90deg, #f59e0b, #d97706); }
.msg-stat-bar-fill.key { background: linear-gradient(90deg, #c0392b, #9b1830); }
.msg-stat-bar-fill.interested { background: linear-gradient(90deg, #d97706, #b45309); }
.msg-stat-bar-fill.consultation { background: linear-gradient(90deg, #6b7280, #4b5563); }

/* Recent Messages Panel */
.recent-messages-panel {
  background: #fff;
  border-radius: 12px;
  padding: 16px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
}
.recent-msg-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 14px;
  padding-bottom: 12px;
  border-bottom: 1px solid #f3f4f6;
}
.recent-msg-title {
  font-size: 0.9rem;
  font-weight: 600;
  color: #1a1a2e;
}
.recent-msg-count {
  font-size: 0.75rem;
  color: #6b7280;
  background: #f3f4f6;
  padding: 3px 10px;
  border-radius: 10px;
}

.empty-messages {
  text-align: center;
  padding: 32px 16px;
  color: #9ca3af;
}
.empty-icon {
  font-size: 2.5rem;
  margin-bottom: 8px;
}
.empty-messages p {
  font-size: 0.9rem;
  font-weight: 500;
  color: #6b7280;
  margin: 0 0 4px 0;
}
.empty-messages span {
  font-size: 0.8rem;
}

.recent-msg-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.recent-msg-item {
  padding: 10px 12px;
  border-radius: 10px;
  background: #fafafa;
  border: 1px solid #f3f4f6;
  transition: all 0.2s;
}
.recent-msg-item:hover {
  background: #f9fafb;
  border-color: #e5e7eb;
}
.recent-msg-item.unread {
  background: #fff7ed;
  border-color: #fed7aa;
}
.recent-msg-top {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 6px;
}
.recent-msg-avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: linear-gradient(135deg, var(--color-primary, #C41E3A), #9b1830);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.85rem;
  font-weight: 600;
  flex-shrink: 0;
}
.recent-msg-main {
  flex: 1;
  min-width: 0;
}
.recent-msg-name {
  font-size: 0.85rem;
  font-weight: 600;
  color: #1a1a2e;
}
.recent-msg-dest {
  font-size: 0.75rem;
  color: #6b7280;
}
.unread-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--color-primary, #C41E3A);
}
.recent-msg-time {
  font-size: 0.7rem;
  color: #9ca3af;
}
.recent-msg-text {
  font-size: 0.8rem;
  color: #4b5563;
  line-height: 1.4;
  margin-bottom: 6px;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.recent-msg-footer {
  display: flex;
  justify-content: flex-start;
}
.priority-badge {
  padding: 2px 8px;
  border-radius: 10px;
  font-size: 0.65rem;
  font-weight: 600;
}

/* Quick Actions */
.quick-actions-section {
  margin-bottom: 16px;
}
.quick-actions-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
  gap: 12px;
}
.quick-action-card {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 14px;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
  text-decoration: none;
  color: inherit;
  transition: all 0.2s;
}
.quick-action-card:hover {
  transform: translateY(-3px);
  box-shadow: 0 6px 20px rgba(0,0,0,0.1);
}
.quick-action-icon {
  font-size: 1.35rem;
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #f3f4f6, #e5e7eb);
  border-radius: 10px;
  flex-shrink: 0;
}
.quick-action-text {
  flex: 1;
  min-width: 0;
}
.quick-action-title {
  font-size: 0.85rem;
  font-weight: 600;
  color: #1a1a2e;
  margin-bottom: 1px;
}
.quick-action-desc {
  font-size: 0.72rem;
  color: #6b7280;
}

/* Responsive */
@media (max-width: 1024px) {
  .messages-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .dashboard {
    padding: 12px;
  }
  .welcome-banner {
    flex-direction: column;
    align-items: flex-start;
    gap: 14px;
    padding: 16px;
  }
  .stats-grid {
    grid-template-columns: 1fr;
  }
  .quick-actions-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 480px) {
  .quick-actions-grid {
    grid-template-columns: 1fr;
  }
  .welcome-content {
    flex-direction: column;
    text-align: center;
  }
}
</style>
