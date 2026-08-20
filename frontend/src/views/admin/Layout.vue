<script setup>
import { ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'

const route = useRoute()
const router = useRouter()
const sidebarOpen = ref(true)

const menuItems = [
  { to: '/admin/dashboard', icon: '📊', label: 'Dashboard' },
  { to: '/admin/settings', icon: '⚙️', label: 'Site Settings' },
  { to: '/admin/themes', icon: '🎨', label: 'Themes' },
  { to: '/admin/destinations', icon: '🗺️', label: 'Destinations' },
  { to: '/admin/features', icon: '⭐', label: 'Features' },
  { to: '/admin/reviews', icon: '💬', label: 'Reviews' },
  { to: '/admin/tours', icon: '🏛️', label: 'Tours' },
  { to: '/admin/itineraries', icon: '📋', label: 'Itineraries' },
  { to: '/admin/services', icon: '🧳', label: 'Services' },
  { to: '/admin/messages', icon: '📨', label: 'Messages' },
]

function isActive(path) {
  return route.path === path || route.path.startsWith(path + '/')
}

function logout() {
  fetch('/api/admin/logout', { method: 'DELETE' }).then(() => router.push('/admin/login'))
}

function toggleSidebar() {
  sidebarOpen.value = !sidebarOpen.value
}

// Change password dialog
const showPwdModal = ref(false)
const pwdSaving = ref(false)
const pwdError = ref('')
const pwdMsg = ref('')
const pwdForm = ref({ old_password: '', new_password: '', confirm: '' })

function openPwdModal() {
  pwdForm.value = { old_password: '', new_password: '', confirm: '' }
  pwdError.value = ''
  pwdMsg.value = ''
  showPwdModal.value = true
}

function closePwdModal() {
  showPwdModal.value = false
}

async function changePassword() {
  pwdError.value = ''
  pwdMsg.value = ''
  if (!pwdForm.value.old_password || !pwdForm.value.new_password) {
    pwdError.value = 'Please fill in all fields.'
    return
  }
  if (pwdForm.value.new_password.length < 6) {
    pwdError.value = 'New password must be at least 6 characters.'
    return
  }
  if (pwdForm.value.new_password !== pwdForm.value.confirm) {
    pwdError.value = 'New passwords do not match.'
    return
  }

  pwdSaving.value = true
  try {
    const res = await fetch('/api/admin/change-password', {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        old_password: pwdForm.value.old_password,
        new_password: pwdForm.value.new_password,
      }),
    })
    const data = await res.json().catch(() => ({}))
    if (res.ok) {
      pwdMsg.value = '✅ Password updated successfully.'
      pwdForm.value = { old_password: '', new_password: '', confirm: '' }
    } else {
      pwdError.value = data.detail || 'Failed to change password.'
    }
  } catch {
    pwdError.value = 'Network error.'
  } finally {
    pwdSaving.value = false
  }
}
</script>

<template>
  <div class="admin-layout">
    <!-- Sidebar -->
    <aside class="sidebar" :class="{ collapsed: !sidebarOpen }">
      <div class="sidebar-header">
        <h2>Wendy's Admin</h2>
        <button class="collapse-btn" @click="toggleSidebar">{{ sidebarOpen ? '◀' : '▶' }}</button>
      </div>
      <nav class="sidebar-nav">
        <router-link
          v-for="item in menuItems"
          :key="item.to"
          :to="item.to"
          class="nav-item"
          :class="{ active: isActive(item.to) }"
        >
          <span class="nav-icon">{{ item.icon }}</span>
          <span class="nav-label">{{ item.label }}</span>
        </router-link>
      </nav>
      <div class="sidebar-footer">
        <button class="logout-btn" @click="openPwdModal">🔑 Change Password</button>
        <button class="logout-btn" @click="logout">Logout</button>
      </div>
    </aside>

    <!-- Main content -->
    <div class="admin-main">
      <header class="admin-topbar">
        <button class="topbar-toggle" @click="toggleSidebar">☰</button>
        <router-link to="/" class="topbar-view-site">View Live Site ↗</router-link>
      </header>
      <main class="admin-content">
        <router-view />
      </main>
    </div>

    <!-- Change password dialog -->
    <div v-if="showPwdModal" class="dialog-overlay" @mousedown.self="closePwdModal">
      <div class="dialog">
        <h3>Change Password</h3>
        <form @submit.prevent="changePassword">
          <div class="form-group">
            <label>Current Password</label>
            <input v-model="pwdForm.old_password" type="password" autocomplete="current-password" />
          </div>
          <div class="form-group">
            <label>New Password</label>
            <input v-model="pwdForm.new_password" type="password" autocomplete="new-password" />
          </div>
          <div class="form-group">
            <label>Confirm New Password</label>
            <input v-model="pwdForm.confirm" type="password" autocomplete="new-password" />
          </div>
          <div v-if="pwdError" class="form-error">{{ pwdError }}</div>
          <div v-if="pwdMsg" class="form-success">{{ pwdMsg }}</div>
          <div class="form-actions">
            <button type="button" class="btn btn-outline" @click="closePwdModal">Cancel</button>
            <button type="submit" class="btn btn-primary" :disabled="pwdSaving">
              {{ pwdSaving ? 'Saving...' : 'Save' }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<style scoped>
.admin-layout {
  display: flex;
  min-height: 100vh;
}

.sidebar {
  width: 240px;
  background: #1a1a2e;
  color: #ccc;
  display: flex;
  flex-direction: column;
  transition: width 0.3s;
  flex-shrink: 0;
}

.sidebar.collapsed {
  width: 60px;
}

.sidebar-header {
  padding: 16px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-bottom: 1px solid rgba(255,255,255,0.1);
}

.sidebar-header h2 {
  font-size: 1rem;
  color: #fff;
  white-space: nowrap;
  overflow: hidden;
}

.sidebar.collapsed .sidebar-header h2,
.sidebar.collapsed .nav-label,
.sidebar.collapsed .sidebar-footer {
  display: none;
}

.collapse-btn {
  background: none;
  border: none;
  color: #888;
  cursor: pointer;
  font-size: 0.8rem;
}

.sidebar-nav {
  flex: 1;
  padding: 8px 0;
  overflow-y: auto;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 16px;
  color: #aaa;
  font-size: 0.9rem;
  transition: all 0.2s;
  border-left: 3px solid transparent;
}

.nav-item:hover {
  background: rgba(255,255,255,0.05);
  color: #fff;
}

.nav-item.active {
  background: rgba(196,30,58,0.15);
  color: #fff;
  border-left-color: var(--color-primary, #C41E3A);
}

.nav-icon {
  font-size: 1.1rem;
  width: 24px;
  text-align: center;
  flex-shrink: 0;
}

.sidebar-footer {
  padding: 12px 16px;
  border-top: 1px solid rgba(255,255,255,0.1);
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.logout-btn {
  background: none;
  border: 1px solid rgba(255,255,255,0.2);
  color: #aaa;
  padding: 6px 16px;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.85rem;
  text-align: left;
}

.logout-btn:hover {
  background: rgba(255,255,255,0.1);
  color: #fff;
}

.admin-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.admin-topbar {
  height: 48px;
  background: #fff;
  border-bottom: 1px solid var(--color-border);
  display: flex;
  align-items: center;
  padding: 0 20px;
  gap: 12px;
}

.topbar-toggle {
  display: none;
  background: none;
  border: none;
  font-size: 1.2rem;
  cursor: pointer;
}

.topbar-view-site {
  font-size: 0.85rem;
  color: var(--color-primary, #C41E3A);
  text-decoration: none;
}

.admin-content {
  flex: 1;
  padding: 24px;
  background: var(--color-bg-alt);
  overflow-y: auto;
}

@media (max-width: 768px) {
  .sidebar {
    position: fixed;
    left: -240px;
    top: 0;
    bottom: 0;
    z-index: 200;
    transition: left 0.3s;
  }
  .sidebar.mobile-open {
    left: 0;
  }
  .topbar-toggle {
    display: block;
  }
}

/* Change password dialog */
.dialog-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,0.4);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 300;
}
.dialog {
  background: #fff;
  border-radius: 12px;
  padding: 28px;
  width: 90%;
  max-width: 400px;
}
.dialog h3 {
  margin: 0 0 20px;
  font-size: 1.2rem;
  color: #1a1a2e;
}
.form-group {
  margin-bottom: 14px;
}
.form-group label {
  display: block;
  font-size: 0.85rem;
  font-weight: 600;
  margin-bottom: 6px;
  color: #555;
}
.form-group input {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 0.95rem;
  box-sizing: border-box;
}
.form-group input:focus {
  outline: none;
  border-color: var(--color-primary, #C41E3A);
}
.form-error {
  background: #fdecea;
  color: #c0392b;
  padding: 10px;
  border-radius: 8px;
  font-size: 0.85rem;
  margin-bottom: 12px;
}
.form-success {
  background: #eafaf1;
  color: #27ae60;
  padding: 10px;
  border-radius: 8px;
  font-size: 0.85rem;
  margin-bottom: 12px;
}
.form-actions {
  display: flex;
  gap: 8px;
  justify-content: flex-end;
  margin-top: 8px;
}
.btn {
  padding: 8px 20px;
  border-radius: 6px;
  font-size: 0.9rem;
  font-weight: 600;
  cursor: pointer;
  border: 2px solid transparent;
}
.btn-primary {
  background: var(--color-primary, #C41E3A);
  color: #fff;
}
.btn-primary:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}
.btn-outline {
  background: transparent;
  border-color: var(--color-primary, #C41E3A);
  color: var(--color-primary, #C41E3A);
}
</style>
