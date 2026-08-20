<script setup>
import { ref, onMounted } from 'vue'

const messages = ref([])
const loading = ref(true)
const ignoredMessages = ref([])
const activeTab = ref('messages') // 'messages' | 'ignored'
const editingPriority = ref(null)
const saving = ref(false)
const error = ref('')

const PRIORITY_OPTIONS = [
  { value: 'key', label: '重点', color: '#c0392b', bg: '#fee2e2' },
  { value: 'interested', label: '意向', color: '#d97706', bg: '#fef3c7' },
  { value: 'consultation', label: '仅咨询', color: '#6b7280', bg: '#f3f4f6' },
]

function getPriorityOption(value) {
  return PRIORITY_OPTIONS.find(p => p.value === value) || PRIORITY_OPTIONS[2]
}

onMounted(async () => {
  await loadMessages()
})

async function loadMessages() {
  try {
    // Non-ignored messages (default behavior)
    const res = await fetch('/api/admin/messages')
    if (res.ok) messages.value = await res.json()
    // Only ignored messages — filter on frontend since no dedicated endpoint
    const resAll = await fetch('/api/admin/messages?include_ignored=true')
    if (resAll.ok) {
      const all = await resAll.json()
      ignoredMessages.value = all.filter(m => m.ignored === true)
    }
  } catch { error.value = 'Failed to load.' }
  finally { loading.value = false }
}

async function updateField(msg, field, value) {
  saving.value = true
  try {
    const res = await fetch(`/api/admin/messages/${msg.id}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ [field]: value }),
    })
    if (!res.ok) throw new Error('Update failed')
    if (field === 'priority') msg.priority = value
    if (field === 'read') msg.read = value
    if (field === 'ignored') {
      msg.ignored = value
      if (value) {
        // Move from messages to ignored list
        messages.value = messages.value.filter(m => m.id !== msg.id)
        ignoredMessages.value.push(msg)
      } else {
        // Move back
        ignoredMessages.value = ignoredMessages.value.filter(m => m.id !== msg.id)
        messages.value.unshift(msg)
      }
    }
    editingPriority.value = null
  } catch { error.value = 'Failed to save.' }
  finally { saving.value = false }
}

function startEditPriority(msg) {
  if (editingPriority.value === msg.id) {
    editingPriority.value = null
  } else {
    editingPriority.value = msg.id
  }
}

async function del(id) {
  if (!confirm('Delete this message permanently?')) return
  await fetch(`/api/admin/messages/${id}`, { method: 'DELETE' })
  messages.value = messages.value.filter(m => m.id !== id)
  ignoredMessages.value = ignoredMessages.value.filter(m => m.id !== id)
}

function formatDate(d) {
  if (!d) return '-'
  return new Date(d).toLocaleDateString(undefined, { year:'numeric', month:'short', day:'numeric', hour:'2-digit', minute:'2-digit' })
}

function getPriorityLabel(value) {
  return getPriorityOption(value).label
}

function getPriorityBadgeStyle(value) {
  const opt = getPriorityOption(value)
  return {
    background: opt.bg,
    color: opt.color,
    border: `1px solid ${opt.color}33`,
  }
}
</script>

<template>
  <div>
    <h1>Contact Messages</h1>
    <p style="color:#888;margin-bottom:24px;">Submissions from the contact form.</p>

    <!-- Tabs -->
    <div style="display:flex;gap:8px;margin-bottom:20px;border-bottom:2px solid #eee;">
      <button
        :class="['tab-btn', { active: activeTab === 'messages' }]"
        @click="activeTab = 'messages'"
      >
        Messages ({{ messages.length }})
      </button>
      <button
        :class="['tab-btn', { active: activeTab === 'ignored' }]"
        @click="activeTab = 'ignored'"
      >
        Ignored ({{ ignoredMessages.length }})
      </button>
    </div>

    <div v-if="saving" style="text-align:center;padding:20px;color:#888;">Saving...</div>
    <div v-else-if="error" style="color:#c0392b;background:#fdecea;padding:8px;border-radius:6px;margin-bottom:12px;">{{ error }}</div>

    <!-- Messages tab -->
    <div v-if="activeTab === 'messages'">
      <div v-if="loading" style="color:#999">Loading...</div>
      <div v-else-if="messages.length === 0" style="color:#999;text-align:center;padding:40px;">No messages yet.</div>
      <div v-else class="msg-list">
        <div
          v-for="m in messages"
          :key="m.id"
          class="msg-card"
          :class="{ unread: !m.read }"
        >
          <div class="msg-header">
            <strong>{{ m.name }}</strong>
            <span class="msg-date">{{ formatDate(m.created_at) }}</span>
            <span v-if="!m.read" class="unread-badge">New</span>
          </div>
          <div class="msg-row">
            <span class="msg-email">{{ m.email }}</span>
            <span class="msg-phone" v-if="m.phone">{{ m.phone }}</span>
          </div>
          <div class="msg-meta">
            <span>{{ m.destination }}</span> · <span>Group: {{ m.group_size || '-' }}</span> · <span>Date: {{ m.travel_date || '-' }}</span>
          </div>
          <div class="msg-text">{{ m.message }}</div>
          <div class="msg-actions">
            <!-- Priority selector -->
            <div class="priority-wrapper">
              <button class="priority-badge" :style="getPriorityBadgeStyle(m.priority)" @click="startEditPriority(m)">
                {{ getPriorityLabel(m.priority) }}
              </button>
              <!-- Dropdown when editing -->
              <div v-if="editingPriority === m.id" class="priority-dropdown">
                <button
                  v-for="opt in PRIORITY_OPTIONS"
                  :key="opt.value"
                  class="priority-option"
                  :style="{ background: opt.bg, color: opt.color }"
                  @click="updateField(m, 'priority', opt.value)"
                >
                  {{ opt.label }}
                </button>
              </div>
            </div>
            <button class="action-btn" @click="updateField(m, 'read', !m.read)">
              {{ m.read ? 'Mark Unread' : 'Mark Read' }}
            </button>
            <button class="action-btn ignore-btn" @click="updateField(m, 'ignored', true)">Ignore</button>
            <button class="action-btn danger" @click="del(m.id)">Delete</button>
          </div>
        </div>
      </div>
    </div>

    <!-- Ignored tab -->
    <div v-if="activeTab === 'ignored'">
      <div v-if="ignoredMessages.length === 0" style="color:#999;text-align:center;padding:40px;">No ignored messages.</div>
      <div v-else class="msg-list">
        <div
          v-for="m in ignoredMessages"
          :key="m.id"
          class="msg-card ignored"
        >
          <div class="msg-header">
            <strong>{{ m.name }}</strong>
            <span class="msg-date">{{ formatDate(m.created_at) }}</span>
          </div>
          <div class="msg-row">
            <span class="msg-email">{{ m.email }}</span>
            <span class="msg-phone" v-if="m.phone">{{ m.phone }}</span>
          </div>
          <div class="msg-meta">
            <span>{{ m.destination }}</span> · <span>Group: {{ m.group_size || '-' }}</span> · <span>Date: {{ m.travel_date || '-' }}</span>
          </div>
          <div class="msg-text">{{ m.message }}</div>
          <div class="msg-actions">
            <div class="priority-wrapper">
              <button class="priority-badge" :style="getPriorityBadgeStyle(m.priority)" @click="startEditPriority(m)">
                {{ getPriorityLabel(m.priority) }}
              </button>
              <div v-if="editingPriority === m.id" class="priority-dropdown">
                <button
                  v-for="opt in PRIORITY_OPTIONS"
                  :key="opt.value"
                  class="priority-option"
                  :style="{ background: opt.bg, color: opt.color }"
                  @click="updateField(m, 'priority', opt.value)"
                >
                  {{ opt.label }}
                </button>
              </div>
            </div>
            <button class="action-btn restore-btn" @click="updateField(m, 'ignored', false)">Restore</button>
            <button class="action-btn danger" @click="del(m.id)">Delete</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.tab-btn {
  padding: 8px 20px;
  font-size: 0.9rem;
  font-weight: 500;
  background: none;
  border: none;
  border-bottom: 3px solid transparent;
  margin-bottom: -2px;
  cursor: pointer;
  color: #999;
  transition: all 0.2s;
}
.tab-btn.active {
  color: var(--color-primary, #C41E3A);
  border-bottom-color: var(--color-primary, #C41E3A);
}

.msg-list { display: flex; flex-direction: column; gap: 12px; }

.msg-card {
  background: #fff;
  border-radius: 8px;
  padding: 16px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.06);
  border-left: 3px solid transparent;
  position: relative;
}

.msg-card.unread {
  border-left-color: var(--color-primary, #C41E3A);
  background: #fffbfc;
}

.msg-card.ignored {
  opacity: 0.7;
  border-left-color: #9ca3af;
}

.msg-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 6px;
}

.msg-date {
  font-size: 0.8rem;
  color: #999;
}

.unread-badge {
  background: var(--color-primary, #C41E3A);
  color: #fff;
  font-size: 0.7rem;
  padding: 2px 8px;
  border-radius: 10px;
  font-weight: 600;
}

.msg-row {
  display: flex;
  gap: 8px;
  font-size: 0.85rem;
  color: #666;
  margin-bottom: 4px;
}

.msg-meta {
  font-size: 0.8rem;
  color: #888;
  margin-bottom: 6px;
}

.msg-text {
  font-size: 0.9rem;
  line-height: 1.6;
  white-space: pre-wrap;
  margin-bottom: 10px;
}

.msg-actions {
  display: flex;
  gap: 8px;
  align-items: center;
  flex-wrap: wrap;
}

.action-btn {
  background: none;
  border: 1px solid #ddd;
  padding: 4px 12px;
  border-radius: 4px;
  font-size: 0.8rem;
  cursor: pointer;
}

.action-btn.danger { color: #c0392b; border-color: #e74c3c; }
.action-btn.ignore-btn { color: #d97706; border-color: #d97706; }
.action-btn.restore-btn { color: #15803d; border-color: #15803d; }
.action-btn:hover { background: #f5f5f5; }

/* Priority badge */
.priority-wrapper {
  position: relative;
  display: inline-block;
}

.priority-badge {
  padding: 4px 10px;
  border-radius: 12px;
  font-size: 0.75rem;
  font-weight: 600;
  cursor: pointer;
  border: 1px solid transparent;
}

.priority-dropdown {
  position: absolute;
  top: 100%;
  left: 0;
  margin-top: 4px;
  z-index: 100;
  background: #fff;
  border: 1px solid #ddd;
  border-radius: 8px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.1);
  overflow: hidden;
  display: flex;
  flex-direction: column;
  min-width: 100px;
}

.priority-option {
  padding: 8px 12px;
  font-size: 0.8rem;
  font-weight: 500;
  border: none;
  cursor: pointer;
  text-align: left;
}

.priority-option:hover {
  filter: brightness(0.95);
}

@media (max-width: 600px) {
  .msg-actions { flex-direction: column; align-items: stretch; }
  .priority-dropdown { width: 100%; }
}
</style>
