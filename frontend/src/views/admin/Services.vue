<script setup>
import { ref, onMounted } from 'vue'

const ICON_OPTIONS = [
  { label: '&#x1F35C; Restaurant / Food', value: '&#x1F35C;' },
  { label: '&#x1F6E9;&#xFE0F; Hotel / Accommodation', value: '&#x1F6E9;&#xFE0F;' },
  { label: '&#x1F697; Transfer / Transport', value: '&#x1F697;' },
  { label: '&#x1F3AB; Attraction Tickets', value: '&#x1F3AB;' },
  { label: '&#x1F4D5; Travel Planning', value: '&#x1F4D5;' },
  { label: '&#x2708;&#xFE0F; Flight Booking', value: '&#x2708;&#xFE0F;' },
  { label: '&#x1F5F3;&#xFE0F; Map / Navigation', value: '&#x1F5F3;&#xFE0F;' },
  { label: '&#x1F69B; Shipping / Delivery', value: '&#x1F69B;' },
  { label: '&#x1F3A8; Culture / Entertainment', value: '&#x1F3A8;' },
  { label: '&#x1F48E; Shopping / Beauty', value: '&#x1F48E;' },
  { label: '&#x1F3DF;&#xFE0F; Sports Activities', value: '&#x1F3DF;&#xFE0F;' },
  { label: '&#x1F4DE; 24/7 Support', value: '&#x1F4DE;' },
  { label: '&#x26A1;&#xFE0F; Travel Insurance', value: '&#x26A1;&#xFE0F;' },
  { label: '&#x1F4B3; Budget / Payments', value: '&#x1F4B3;' },
]

const services = ref([])
const loading = ref(true)
const showForm = ref(false)
const editingId = ref(null)
const form = ref({ title: '', icon: '', description: '', image_url: '', order_index: 0, active: true })
const saving = ref(false)
const error = ref('')
const imageUploading = ref(false)

onMounted(async () => {
  try {
    const res = await fetch('/api/content/itinerary-services?include_inactive=true')
    if (res.ok) services.value = await res.json()
  } catch {} finally { loading.value = false }
})

async function save() {
  saving.value = true; error.value = ''
  try {
    const id = form.value.id
    const url = id ? `/api/content/itinerary-services/${id}` : '/api/content/itinerary-services'
    const method = id ? 'PUT' : 'POST'
    const payload = { ...form.value }
    delete payload.id
    const res = await fetch(url, {
      method,
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    })
    if (res.ok) { showForm.value = false; location.reload() }
    else error.value = 'Failed to save.'
  } catch { error.value = 'Network error.' }
  finally { saving.value = false }
}

async function toggleActive(s) {
  s.active = !s.active
  await fetch(`/api/content/itinerary-services/${s.id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ active: s.active }),
  })
}

function startAdd() {
  editingId.value = null
  form.value = { title: '', icon: '', description: '', image_url: '', order_index: 0, active: true }
  showForm.value = true
}

function startEdit(s) {
  editingId.value = s.id
  form.value = {
    id: s.id,
    title: s.title || '',
    icon: s.icon || '',
    description: s.description || '',
    image_url: s.image_url || '',
    order_index: s.order_index ?? 0,
    active: s.active ?? true,
  }
  showForm.value = true
}

async function del(id) {
  if (!confirm('Delete this service?')) return
  await fetch(`/api/content/itinerary-services/${id}`, { method: 'DELETE' })
  location.reload()
}

async function handleImageUpload(event) {
  const file = event.target.files[0]
  if (!file) return

  const allowedTypes = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
  if (!allowedTypes.includes(file.type)) {
    error.value = 'Only JPG, PNG, GIF, WebP images are allowed.'
    setTimeout(() => error.value = '', 3000)
    return
  }
  if (file.size > 5 * 1024 * 1024) {
    error.value = 'File size exceeds 5MB limit.'
    setTimeout(() => error.value = '', 3000)
    return
  }

  imageUploading.value = true
  try {
    const formData = new FormData()
    formData.append('file', file)
    const res = await fetch('/api/upload/image', { method: 'POST', body: formData })
    if (res.ok) {
      const data = await res.json()
      form.value.image_url = data.url
    } else {
      const err = await res.json()
      error.value = err.detail || 'Upload failed.'
      setTimeout(() => error.value = '', 3000)
    }
  } catch {
    error.value = 'Upload failed.'
    setTimeout(() => error.value = '', 3000)
  } finally {
    imageUploading.value = false
    event.target.value = ''
  }
}
</script>

<template>
  <div>
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:24px;">
      <div>
        <h1>Travel Services</h1>
        <p style="color:#888;font-size:0.85rem;margin:4px 0 0;">Food, hotel, transfers & tickets shown on the Itineraries page</p>
      </div>
      <button class="btn btn-primary" @click="startAdd">+ Add Service</button>
    </div>

    <div v-if="loading" style="color:#999">Loading...</div>
    <div v-else-if="services.length === 0" style="color:#999;text-align:center;padding:40px;">No services yet.</div>
    <div v-else class="data-table-wrapper">
      <table class="data-table">
        <thead>
          <tr>
            <th style="width:50px;">Icon</th>
            <th>Title</th>
            <th>Description</th>
            <th style="width:70px;">Image</th>
            <th style="width:70px;">Order</th>
            <th style="width:100px;">Status</th>
            <th style="width:160px;">Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="s in services" :key="s.id">
            <td style="font-size:1.3rem;" v-html="s.icon || '—'"></td>
            <td><strong>{{ s.title }}</strong></td>
            <td style="max-width:320px;color:#888;font-size:0.85rem;">{{ s.description }}</td>
            <td>
              <img v-if="s.image_url" :src="s.image_url" class="thumb" alt="" />
              <span v-else style="color:#ccc;font-size:0.8rem;">none</span>
            </td>
            <td>{{ s.order_index }}</td>
            <td>
              <span class="status-badge" :class="{ active: s.active }" @click="toggleActive(s)" style="cursor:pointer;" :title="s.active ? 'Click to hide' : 'Click to show'">
                {{ s.active ? 'Visible' : 'Hidden' }}
              </span>
            </td>
            <td>
              <button class="edit-btn" @click="startEdit(s)">Edit</button>
              <button class="del-btn" @click="del(s.id)">Delete</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Add/edit dialog -->
    <div v-if="showForm" class="dialog-overlay" @mousedown.self="showForm=false">
      <div class="dialog" style="max-width:600px;">
        <h3>{{ editingId ? 'Edit Service' : 'Add New Service' }}</h3>
        <form @submit.prevent="save">
          <div class="form-row">
            <div class="form-group"><label>Title *</label><input v-model="form.title" type="text" required placeholder="Food Recommendations" /></div>
            <div class="form-group">
              <label>Icon</label>
              <select v-model="form.icon">
                <option value="" disabled>-- Select Icon --</option>
                <option v-for="opt in ICON_OPTIONS" :key="opt.value" :value="opt.value" v-html="opt.label"></option>
              </select>
            </div>
          </div>
          <div class="form-group"><label>Description *</label><textarea v-model="form.description" rows="3" required placeholder="Hand-picked local restaurants..."></textarea></div>
          <div class="form-group">
            <label>Image</label>
            <div class="image-input-row">
              <input v-model="form.image_url" type="text" placeholder="https://... or upload below" class="image-url-input" />
              <div class="upload-btn-wrap">
                <input type="file" accept="image/jpeg,image/png,image/gif,image/webp" @change="handleImageUpload" class="image-file-input" :disabled="imageUploading" />
                <button type="button" class="upload-btn" :disabled="imageUploading">{{ imageUploading ? 'Uploading...' : '📁 Upload' }}</button>
              </div>
            </div>
            <div v-if="form.image_url" class="image-preview">
              <img :src="form.image_url" alt="Service image preview" />
              <button type="button" class="clear-image-btn" @click="form.image_url = ''" title="Clear image">✕</button>
            </div>
          </div>
          <div class="form-row">
            <div class="form-group"><label>Order</label><input v-model.number="form.order_index" type="number" min="0" /></div>
            <div class="form-group" style="display:flex;align-items:center;">
              <label style="display:inline-flex;align-items:center;gap:8px;font-weight:normal;margin-bottom:0;cursor:pointer;">
                <input type="checkbox" v-model="form.active" class="cb-input" /> Active
              </label>
            </div>
          </div>
          <div v-if="error" class="form-error">{{ error }}</div>
          <div style="display:flex;gap:8px;justify-content:flex-end;margin-top:16px;">
            <button type="button" class="btn btn-outline" @click="showForm=false">Cancel</button>
            <button type="submit" class="btn btn-primary" :disabled="saving">{{ saving ? 'Saving...' : 'Save' }}</button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<style scoped>
.data-table-wrapper { background: #fff; border-radius: 12px; overflow-x: auto; box-shadow: 0 1px 4px rgba(0,0,0,0.06); }
.data-table { width: 100%; border-collapse: collapse; }
.data-table th { text-align: left; padding: 12px 16px; font-size: 0.8rem; color: #888; text-transform: uppercase; border-bottom: 1px solid #eee; }
.data-table td { padding: 12px 16px; font-size: 0.9rem; border-bottom: 1px solid #f5f5f5; vertical-align: middle; }
.data-table tr:hover td { background: #fafafa; }
.thumb { width: 48px; height: 36px; object-fit: cover; border-radius: 6px; display: block; }

.status-badge { display: inline-block; padding: 3px 10px; border-radius: 12px; font-size: 0.8rem; font-weight: 600; background: #fee2e2; color: #c0392b; transition: all 0.2s; }
.status-badge.active { background: #dcfce7; color: #15803d; }

.edit-btn { padding: 4px 10px; font-size: 0.8rem; color: #2563eb; border: 1px solid #2563eb; background: none; border-radius: 4px; cursor: pointer; }
.del-btn { padding: 4px 10px; font-size: 0.8rem; color: #c0392b; border: 1px solid #e74c3c; background: none; border-radius: 4px; cursor: pointer; }
.btn { padding: 8px 20px; border-radius: 6px; font-size: 0.9rem; font-weight: 600; cursor: pointer; border: 2px solid transparent; }
.btn-primary { background: var(--color-primary, #C41E3A); color: #fff; }
.btn-outline { background: transparent; border-color: var(--color-primary, #C41E3A); color: var(--color-primary, #C41E3A); }
.form-row { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.form-group { margin-bottom: 12px; }
.form-group label { display: block; font-size: 0.85rem; font-weight: 600; margin-bottom: 4px; }
.form-group input, .form-group textarea, .form-group select { width: 100%; padding: 8px 10px; border: 1px solid #ddd; border-radius: 6px; font-family: inherit; font-size: 0.9rem; box-sizing: border-box; background: #fff; }
.cb-input { flex-shrink: 0; cursor: pointer; }
.dialog-overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.4); display: flex; align-items: center; justify-content: center; z-index: 300; }
.dialog { background: #fff; border-radius: 12px; padding: 28px; width: 90%; max-height: 90vh; overflow-y: auto; }
.form-error { color: #c0392b; background: #fdecea; padding: 8px; border-radius: 6px; font-size: 0.85rem; margin-bottom: 8px; }

.image-input-row { display: flex; gap: 8px; align-items: stretch; }
.image-url-input { flex: 1; }
.upload-btn-wrap { position: relative; flex-shrink: 0; }
.image-file-input { position: absolute; inset: 0; opacity: 0; cursor: pointer; z-index: 2; }
.image-file-input:disabled { cursor: not-allowed; }
.upload-btn { height: 100%; padding: 8px 14px; font-size: 0.85rem; font-weight: 600; background: var(--color-primary, #C41E3A); color: #fff; border: none; border-radius: 6px; cursor: pointer; white-space: nowrap; }
.upload-btn:disabled { opacity: 0.6; cursor: not-allowed; }
.image-preview { position: relative; margin-top: 10px; width: 160px; height: 110px; border-radius: 8px; overflow: hidden; border: 1px solid #eee; }
.image-preview img { width: 100%; height: 100%; object-fit: cover; display: block; }
.clear-image-btn { position: absolute; top: 6px; right: 6px; width: 24px; height: 24px; border-radius: 50%; background: rgba(0,0,0,0.6); color: #fff; border: none; cursor: pointer; font-size: 12px; display: flex; align-items: center; justify-content: center; }
.clear-image-btn:hover { background: rgba(196, 30, 58, 0.9); }

@media (max-width: 600px) { .form-row { grid-template-columns: 1fr; } }
</style>
