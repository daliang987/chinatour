<script setup>
import { ref, onMounted, computed } from 'vue'

const loading = ref(true)
const editMode = ref(false)
const saving = ref(false)
const savedMsg = ref('')
const errorMsg = ref('')
const activeTab = ref('site') // 'site' | 'contact' | 'about'

const settings = ref({
  site_name: '',
  site_tagline: '',
  footer_text: '',
  contact_wechat: '',
  contact_whatsapp: '',
  contact_email: '',
  response_time: '',
  about_photo_url: '',
  about_bio: '',
  about_philosophy: '',
  about_languages: '',
})

const photoUploading = ref(false)
const photoPreview = ref('')

const tabs = [
  { id: 'site', label: 'Site', icon: '🌐' },
  { id: 'contact', label: 'Contact', icon: '📞' },
  { id: 'about', label: 'About', icon: '👤' },
]

const currentSettings = computed(() => {
  if (activeTab.value === 'site') {
    return {
      site_name: settings.value.site_name,
      site_tagline: settings.value.site_tagline,
      footer_text: settings.value.footer_text,
    }
  } else if (activeTab.value === 'contact') {
    return {
      contact_wechat: settings.value.contact_wechat,
      contact_whatsapp: settings.value.contact_whatsapp,
      contact_email: settings.value.contact_email,
      response_time: settings.value.response_time,
    }
  } else {
    return {
      about_photo_url: settings.value.about_photo_url,
      about_bio: settings.value.about_bio,
      about_philosophy: settings.value.about_philosophy,
      about_languages: settings.value.about_languages,
    }
  }
})

onMounted(async () => {
  try {
    const res = await fetch('/api/content/site-settings')
    if (res.ok) {
      const data = await res.json()
      Object.assign(settings.value, data)
      if (data.about_photo_url) {
        photoPreview.value = data.about_photo_url
      }
    }
  } catch {
    errorMsg.value = 'Failed to load settings.'
  } finally {
    loading.value = false
  }
})

function edit() {
  editMode.value = true
}

async function cancel() {
  editMode.value = false
  // Reload original data
  try {
    const res = await fetch('/api/content/site-settings')
    if (res.ok) {
      const data = await res.json()
      Object.assign(settings.value, data)
      photoPreview.value = data.about_photo_url || ''
    }
  } catch {}
}

async function save() {
  saving.value = true; savedMsg.value = ''; errorMsg.value = ''
  try {
    const res = await fetch('/api/content/site-settings', {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(settings.value),
    })
    if (res.ok) {
      savedMsg.value = '✅ Settings saved!'
      editMode.value = false
      setTimeout(() => savedMsg.value = '', 3000)
    } else {
      errorMsg.value = 'Failed to save.'
    }
  } catch {
    errorMsg.value = 'Network error.'
  } finally {
    saving.value = false
  }
}

function fmt(val) {
  if (val == null || val === '') return ''
  return val
}

function switchTab(tabId) {
  if (!editMode.value) {
    activeTab.value = tabId
  }
}

async function handlePhotoUpload(event) {
  const file = event.target.files[0]
  if (!file) return

  // Validate file type
  const allowedTypes = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
  if (!allowedTypes.includes(file.type)) {
    errorMsg.value = 'Only JPG, PNG, GIF, WebP images are allowed.'
    setTimeout(() => errorMsg.value = '', 3000)
    return
  }

  // Validate file size (5MB)
  if (file.size > 5 * 1024 * 1024) {
    errorMsg.value = 'File size exceeds 5MB limit.'
    setTimeout(() => errorMsg.value = '', 3000)
    return
  }

  photoUploading.value = true
  try {
    const formData = new FormData()
    formData.append('file', file)

    const res = await fetch('/api/upload/image', {
      method: 'POST',
      body: formData,
    })

    if (res.ok) {
      const data = await res.json()
      settings.value.about_photo_url = data.url
      photoPreview.value = data.url
    } else {
      const err = await res.json()
      errorMsg.value = err.detail || 'Upload failed.'
      setTimeout(() => errorMsg.value = '', 3000)
    }
  } catch {
    errorMsg.value = 'Upload failed.'
    setTimeout(() => errorMsg.value = '', 3000)
  } finally {
    photoUploading.value = false
    // Reset file input
    event.target.value = ''
  }
}

function clearPhoto() {
  settings.value.about_photo_url = ''
  photoPreview.value = ''
}
</script>

<template>
  <div class="site-settings">
    <div class="page-header">
      <div>
        <h1>Site Settings</h1>
        <p class="page-subtitle">Manage global website settings</p>
      </div>
    </div>

    <div v-if="errorMsg" class="alert alert-error">{{ errorMsg }}</div>
    <div v-if="savedMsg" class="alert alert-success">{{ savedMsg }}</div>

    <!-- Loading -->
    <div v-if="loading" class="loading-state">
      <div class="loading-spinner"></div>
      <p>Loading settings...</p>
    </div>

    <template v-else>
      <!-- Tabs -->
      <div class="tabs-container">
        <button
          v-for="tab in tabs"
          :key="tab.id"
          :class="['tab-btn', { active: activeTab === tab.id, disabled: editMode }]"
          @click="switchTab(tab.id)"
        >
          <span class="tab-icon">{{ tab.icon }}</span>
          <span class="tab-label">{{ tab.label }}</span>
        </button>
      </div>

      <!-- Preview mode -->
      <div v-if="!editMode" class="preview-mode">
        <button class="btn btn-primary edit-btn" @click="edit">
          <span>✏️</span>
          <span>Edit {{ tabs.find(t => t.id === activeTab)?.label }}</span>
        </button>

        <!-- Site Tab -->
        <div v-if="activeTab === 'site'" class="settings-card">
          <div class="card-header">
            <div class="card-icon">🌐</div>
            <div>
              <h3>Site Settings</h3>
              <p>General website configuration</p>
            </div>
          </div>
          <div class="card-body">
            <div class="detail-row">
              <span class="detail-label">Site Name</span>
              <span class="detail-value">{{ fmt(settings.site_name) }}</span>
            </div>
            <div class="detail-row">
              <span class="detail-label">Tagline</span>
              <span class="detail-value">{{ fmt(settings.site_tagline) }}</span>
            </div>
            <div class="detail-row">
              <span class="detail-label">Footer Text</span>
              <span class="detail-value">{{ fmt(settings.footer_text) }}</span>
            </div>
          </div>
        </div>

        <!-- Contact Tab -->
        <div v-if="activeTab === 'contact'" class="settings-card">
          <div class="card-header">
            <div class="card-icon">📞</div>
            <div>
              <h3>Contact Information</h3>
              <p>How visitors can reach you</p>
            </div>
          </div>
          <div class="card-body">
            <div class="detail-row">
              <span class="detail-label">WeChat ID</span>
              <span class="detail-value">{{ fmt(settings.contact_wechat) }}</span>
            </div>
            <div class="detail-row">
              <span class="detail-label">WhatsApp Number</span>
              <span class="detail-value">{{ fmt(settings.contact_whatsapp) }}</span>
            </div>
            <div class="detail-row">
              <span class="detail-label">Email</span>
              <span class="detail-value">{{ fmt(settings.contact_email) }}</span>
            </div>
            <div class="detail-row">
              <span class="detail-label">Response Time</span>
              <span class="detail-value">{{ fmt(settings.response_time) }}</span>
            </div>
          </div>
        </div>

        <!-- About Tab -->
        <div v-if="activeTab === 'about'" class="settings-card">
          <div class="card-header">
            <div class="card-icon">👤</div>
            <div>
              <h3>About Page Content</h3>
              <p>Information about you</p>
            </div>
          </div>
          <div class="card-body">
            <div class="detail-row vertical">
              <span class="detail-label">Photo</span>
              <div v-if="settings.about_photo_url" class="preview-photo">
                <img :src="settings.about_photo_url" alt="About photo" />
              </div>
              <span v-else class="detail-value no-photo">(no photo uploaded)</span>
            </div>
            <div class="detail-row vertical">
              <span class="detail-label">Bio</span>
              <pre class="detail-value pre">{{ settings.about_bio || '(none)' }}</pre>
            </div>
            <div class="detail-row vertical">
              <span class="detail-label">Travel Philosophy (one per line)</span>
              <pre class="detail-value pre">{{ settings.about_philosophy || '(none)' }}</pre>
            </div>
            <div class="detail-row vertical">
              <span class="detail-label">Languages (name — level, one per line)</span>
              <pre class="detail-value pre">{{ settings.about_languages || '(none)' }}</pre>
            </div>
          </div>
        </div>
      </div>

      <!-- Edit mode -->
      <div v-else class="edit-mode">
        <form @submit.prevent="save" class="settings-form">
          <!-- Site Tab -->
          <div v-if="activeTab === 'site'" class="settings-card">
            <div class="card-header">
              <div class="card-icon">🌐</div>
              <div>
                <h3>Edit Site Settings</h3>
                <p>General website configuration</p>
              </div>
            </div>
            <div class="card-body">
              <div class="form-group">
                <label>Site Name</label>
                <input v-model="settings.site_name" type="text" placeholder="Wendy's China Tour" />
              </div>
              <div class="form-group">
                <label>Tagline (hero subtitle)</label>
                <textarea v-model="settings.site_tagline" rows="2" placeholder="Personalized tours in Beijing, Shanghai & Hong Kong"></textarea>
              </div>
              <div class="form-group">
                <label>Footer Text</label>
                <textarea v-model="settings.footer_text" rows="2" placeholder="© 2024 Wendy's China Tour. All rights reserved."></textarea>
              </div>
            </div>
          </div>

          <!-- Contact Tab -->
          <div v-if="activeTab === 'contact'" class="settings-card">
            <div class="card-header">
              <div class="card-icon">📞</div>
              <div>
                <h3>Edit Contact Information</h3>
                <p>How visitors can reach you</p>
              </div>
            </div>
            <div class="card-body">
              <div class="form-row">
                <div class="form-group">
                  <label>WeChat ID</label>
                  <input v-model="settings.contact_wechat" type="text" placeholder="wendy_tours" />
                </div>
                <div class="form-group">
                  <label>WhatsApp Number</label>
                  <input v-model="settings.contact_whatsapp" type="text" placeholder="+86 138 0000 0000" />
                </div>
              </div>
              <div class="form-group">
                <label>Email</label>
                <input v-model="settings.contact_email" type="email" placeholder="contact@wendytours.com" />
              </div>
              <div class="form-group">
                <label>Response Time</label>
                <input v-model="settings.response_time" type="text" placeholder="e.g. Usually within 2–4 hours" />
              </div>
            </div>
          </div>

          <!-- About Tab -->
          <div v-if="activeTab === 'about'" class="settings-card">
            <div class="card-header">
              <div class="card-icon">👤</div>
              <div>
                <h3>Edit About Page Content</h3>
                <p>Information about you</p>
              </div>
            </div>
            <div class="card-body">
              <div class="form-group">
                <label>About Photo</label>
                <div class="photo-upload-area">
                  <!-- Preview -->
                  <div v-if="settings.about_photo_url || photoPreview" class="photo-preview">
                    <img :src="photoPreview || settings.about_photo_url" alt="About photo preview" />
                    <button type="button" class="remove-photo-btn" @click="clearPhoto" title="Remove photo">✕</button>
                  </div>
                  <!-- Upload area -->
                  <div v-else class="upload-placeholder">
                    <span class="upload-icon">📷</span>
                    <p>Click to upload or drag and drop</p>
                    <p class="upload-hint">JPG, PNG, GIF, WebP (max 5MB)</p>
                  </div>
                  <input
                    type="file"
                    accept="image/jpeg,image/png,image/gif,image/webp"
                    @change="handlePhotoUpload"
                    class="photo-file-input"
                    :disabled="photoUploading"
                  />
                  <div v-if="photoUploading" class="uploading-indicator">Uploading...</div>
                </div>
              </div>
              <div class="form-group">
                <label>About Bio (paragraphs)</label>
                <textarea v-model="settings.about_bio" rows="6" placeholder="Born and raised in Beijing, I've spent the last decade showing visitors from around the world..."></textarea>
              </div>
              <div class="form-group">
                <label>Travel Philosophy (one per line)</label>
                <textarea v-model="settings.about_philosophy" rows="5" placeholder="I love showing visitors the real, local side of China&#10;Street food markets, hutong alleys &amp; hidden gems&#10;Travel at your own pace - no rushing, no tourist traps&#10;Every trip is designed around what sparks your curiosity"></textarea>
              </div>
              <div class="form-group">
                <label>Languages (name — level, one per line)</label>
                <textarea v-model="settings.about_languages" rows="3" placeholder="Mandarin — Native&#10;English — Fluent (IELTS 8.0)"></textarea>
              </div>
            </div>
          </div>

          <div class="form-actions">
            <button type="button" class="btn btn-outline" @click="cancel">Cancel</button>
            <button type="submit" class="btn btn-primary" :disabled="saving">
              {{ saving ? 'Saving...' : 'Save Changes' }}
            </button>
          </div>
        </form>
      </div>
    </template>
  </div>
</template>

<style scoped>
.site-settings {
  max-width: 900px;
}

.page-header {
  margin-bottom: 24px;
}
.page-header h1 {
  font-size: 1.75rem;
  font-weight: 700;
  color: #1a1a2e;
  margin: 0 0 4px 0;
}
.page-subtitle {
  color: #6b7280;
  font-size: 0.95rem;
  margin: 0;
}

.loading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 300px;
  color: #666;
}
.loading-spinner {
  width: 36px;
  height: 36px;
  border: 3px solid #f3f3f3;
  border-top: 3px solid var(--color-primary, #C41E3A);
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin-bottom: 12px;
}
@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

/* Alerts */
.alert {
  padding: 12px 16px;
  border-radius: 8px;
  font-size: 0.9rem;
  margin-bottom: 20px;
}
.alert-error {
  background: #fdecea;
  color: #c0392b;
  border-left: 3px solid #c0392b;
}
.alert-success {
  background: #eafaf1;
  color: #27ae60;
  border-left: 3px solid #27ae60;
}

/* Tabs */
.tabs-container {
  display: flex;
  gap: 8px;
  margin-bottom: 24px;
  border-bottom: 2px solid #e5e7eb;
  padding-bottom: 0;
}
.tab-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 20px;
  background: none;
  border: none;
  border-bottom: 3px solid transparent;
  margin-bottom: -2px;
  font-size: 0.95rem;
  font-weight: 500;
  color: #6b7280;
  cursor: pointer;
  transition: all 0.2s;
}
.tab-btn:hover:not(.disabled) {
  color: var(--color-primary, #C41E3A);
}
.tab-btn.active {
  color: var(--color-primary, #C41E3A);
  border-bottom-color: var(--color-primary, #C41E3A);
}
.tab-btn.disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
.tab-icon {
  font-size: 1.1rem;
}

/* Settings Card */
.settings-card {
  background: #fff;
  border-radius: 16px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
  overflow: hidden;
  margin-bottom: 24px;
}
.card-header {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 24px;
  background: linear-gradient(135deg, #f9fafb, #f3f4f6);
  border-bottom: 1px solid #e5e7eb;
}
.card-icon {
  font-size: 2rem;
  width: 56px;
  height: 56px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #fff;
  border-radius: 14px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.06);
}
.card-header h3 {
  font-size: 1.2rem;
  font-weight: 600;
  color: #1a1a2e;
  margin: 0 0 2px 0;
}
.card-header p {
  font-size: 0.85rem;
  color: #6b7280;
  margin: 0;
}
.card-body {
  padding: 24px;
}

/* Preview Mode */
.edit-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 20px;
}

.detail-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 14px 0;
  border-bottom: 1px solid #f3f4f6;
}
.detail-row:last-child {
  border-bottom: none;
}
.detail-row.vertical {
  flex-direction: column;
  align-items: flex-start;
}
.detail-label {
  font-size: 0.85rem;
  font-weight: 600;
  color: #6b7280;
  min-width: 140px;
}
.detail-value {
  color: #374151;
  font-size: 0.95rem;
  text-align: right;
}
.detail-value.url {
  word-break: break-all;
  font-size: 0.85rem;
}
.detail-value.pre {
  margin: 8px 0 0;
  line-height: 1.6;
  font-family: inherit;
  white-space: pre-wrap;
  color: #374151;
  font-size: 0.9rem;
  width: 100%;
  text-align: left;
}

.preview-photo {
  margin-top: 12px;
}

.preview-photo img {
  max-width: 150px;
  max-height: 180px;
  border-radius: 8px;
  object-fit: cover;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.no-photo {
  color: #9ca3af;
  font-style: italic;
  margin-top: 8px;
}

/* Edit Mode */
.settings-form {
  max-width: 900px;
}
.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}
.form-group {
  margin-bottom: 20px;
}
.form-group label {
  display: block;
  font-size: 0.85rem;
  font-weight: 600;
  color: #374151;
  margin-bottom: 8px;
}
.form-group input,
.form-group textarea {
  width: 100%;
  padding: 10px 14px;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  font-size: 0.95rem;
  font-family: inherit;
  transition: border-color 0.2s;
  box-sizing: border-box;
}
.form-group input:focus,
.form-group textarea:focus {
  outline: none;
  border-color: var(--color-primary, #C41E3A);
  box-shadow: 0 0 0 3px rgba(196, 30, 58, 0.1);
}
.form-group textarea {
  resize: vertical;
  min-height: 60px;
}

/* Photo upload styles */
.photo-upload-area {
  position: relative;
  width: 200px;
  height: 240px;
  border: 2px dashed #d1d5db;
  border-radius: 12px;
  overflow: hidden;
  cursor: pointer;
  transition: border-color 0.2s, background-color 0.2s;
}

.photo-upload-area:hover {
  border-color: var(--color-primary, #C41E3A);
  background-color: #fafafa;
}

.photo-preview {
  position: relative;
  width: 100%;
  height: 100%;
}

.photo-preview img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.remove-photo-btn {
  position: absolute;
  top: 8px;
  right: 8px;
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: rgba(0, 0, 0, 0.6);
  color: white;
  border: none;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  transition: background 0.2s;
}

.remove-photo-btn:hover {
  background: rgba(196, 30, 58, 0.9);
}

.upload-placeholder {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 16px;
  text-align: center;
}

.upload-icon {
  font-size: 2.5rem;
  margin-bottom: 8px;
}

.upload-placeholder p {
  margin: 4px 0;
  font-size: 0.85rem;
  color: #6b7280;
}

.upload-hint {
  font-size: 0.75rem !important;
  color: #9ca3af !important;
}

.photo-file-input {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  opacity: 0;
  cursor: pointer;
}

.photo-file-input:disabled {
  cursor: not-allowed;
}

.uploading-indicator {
  position: absolute;
  bottom: 8px;
  left: 50%;
  transform: translateX(-50%);
  background: var(--color-primary, #C41E3A);
  color: white;
  padding: 4px 12px;
  border-radius: 4px;
  font-size: 0.8rem;
}

.form-actions {
  display: flex;
  gap: 12px;
  justify-content: flex-end;
  padding-top: 20px;
  border-top: 1px solid #e5e7eb;
}

.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 10px 24px;
  border-radius: 8px;
  font-size: 0.95rem;
  font-weight: 600;
  cursor: pointer;
  border: none;
  transition: all 0.2s;
}
.btn-primary {
  background: var(--color-primary, #C41E3A);
  color: #fff;
}
.btn-primary:hover:not(:disabled) {
  background: #9b1830;
  transform: translateY(-1px);
}
.btn-primary:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}
.btn-outline {
  background: #fff;
  border: 1.5px solid #d1d5db;
  color: #374151;
}
.btn-outline:hover {
  border-color: #9ca3af;
  background: #f9fafb;
}

@media (max-width: 768px) {
  .tabs-container {
    overflow-x: auto;
  }
  .tab-btn {
    padding: 10px 14px;
    font-size: 0.85rem;
  }
  .form-row {
    grid-template-columns: 1fr;
  }
  .detail-row {
    flex-direction: column;
    align-items: flex-start;
    gap: 4px;
  }
  .detail-value {
    text-align: left;
  }
}
</style>
