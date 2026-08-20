<script setup>
import { ref, onMounted } from 'vue'

const tours = ref([])
const loading = ref(true)
const showTourForm = ref(false)
const editingId = ref(null)
const tourForm = ref({ slug: '', label: '', tagline: '', description: '', image_url: '', highlights: [] })
const saving = ref(false)
const error = ref('')
const imageUploading = ref(false)

onMounted(async () => {
  try {
    const res = await fetch('/api/content/tours?all_items=true')
    if (res.ok) tours.value = await res.json()
  } catch {} finally { loading.value = false }
})

async function saveTour() {
  saving.value = true; error.value = ''
  try {
    const id = tourForm.value.id
    const url = id ? `/api/content/tours/${id}` : '/api/content/tours'
    const method = id ? 'PUT' : 'POST'
    const payload = { ...tourForm.value }
    delete payload.id
    payload.highlights = (payload.highlights || []).filter(h => h.title && h.description)
    const res = await fetch(url, {
      method,
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    })
    if (res.ok) { showTourForm.value = false; location.reload() }
    else error.value = 'Failed.'
  } catch { error.value = 'Network error.' }
  finally { saving.value = false }
}

async function toggleActive(t) {
  t.active = !t.active
  await fetch(`/api/content/tours/${t.id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ active: t.active }),
  })
}

function startAddTour() {
  editingId.value = null
  tourForm.value = { slug: '', label: '', tagline: '', description: '', image_url: '', highlights: [] }
  showTourForm.value = true
}

function startEditTour(t) {
  editingId.value = t.id
  tourForm.value = {
    id: t.id,
    slug: t.slug,
    label: t.label,
    tagline: t.tagline || '',
    description: t.description,
    image_url: t.image_url || '',
    highlights: t.highlights ? JSON.parse(JSON.stringify(t.highlights)) : [],
  }
  showTourForm.value = true
}

async function del(id) {
  if (!confirm('Delete this tour?')) return
  await fetch(`/api/content/tours/${id}`, { method: 'DELETE' })
  location.reload()
}

function addHighlight() {
  tourForm.value.highlights.push({ title: '', description: '', image_url: '', order_index: tourForm.value.highlights.length })
}

function removeHighlight(idx) {
  tourForm.value.highlights.splice(idx, 1)
  tourForm.value.highlights.forEach((h, i) => h.order_index = i)
}

async function handleImageUpload(event) {
  const file = event.target.files[0]
  if (!file) return

  // Validate file type
  const allowedTypes = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
  if (!allowedTypes.includes(file.type)) {
    error.value = 'Only JPG, PNG, GIF, WebP images are allowed.'
    setTimeout(() => error.value = '', 3000)
    return
  }

  // Validate file size (5MB)
  if (file.size > 5 * 1024 * 1024) {
    error.value = 'File size exceeds 5MB limit.'
    setTimeout(() => error.value = '', 3000)
    return
  }

  imageUploading.value = true
  try {
    const formData = new FormData()
    formData.append('file', file)

    const res = await fetch('/api/upload/image', {
      method: 'POST',
      body: formData,
    })

    if (res.ok) {
      const data = await res.json()
      tourForm.value.image_url = data.url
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
    // Reset file input
    event.target.value = ''
  }
}

async function handleHighlightImageUpload(event, idx) {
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

  try {
    const formData = new FormData()
    formData.append('file', file)
    const res = await fetch('/api/upload/image', { method: 'POST', body: formData })
    if (res.ok) {
      const data = await res.json()
      tourForm.value.highlights[idx].image_url = data.url
    } else {
      const err = await res.json()
      error.value = err.detail || 'Upload failed.'
      setTimeout(() => error.value = '', 3000)
    }
  } catch {
    error.value = 'Upload failed.'
    setTimeout(() => error.value = '', 3000)
  } finally {
    event.target.value = ''
  }
}
</script>

<template>
  <div>
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:24px;">
      <h1>Tours</h1>
      <button class="btn btn-primary" @click="startAddTour">+ Add Tour</button>
    </div>

    <div v-if="loading" style="color:#999">Loading...</div>
    <div v-else-if="tours.length === 0" style="color:#999;text-align:center;padding:40px;">No tours yet.</div>
    <div v-else class="data-table-wrapper">
      <table class="data-table">
        <thead>
          <tr>
            <th>Label</th>
            <th>Slug</th>
            <th>Status</th>
            <th>Highlights</th>
            <th style="width:180px;">Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="t in tours" :key="t.id">
            <td><strong>{{ t.label }}</strong></td>
            <td style="color:#888;font-size:0.85rem;">{{ t.slug }}</td>
            <td>
              <span class="status-badge" :class="{ active: t.active }" @click="toggleActive(t)" style="cursor:pointer;" :title="t.active ? 'Click to hide' : 'Click to show'">
                {{ t.active ? 'Visible' : 'Hidden' }}
              </span>
            </td>
            <td>{{ t.highlights?.length || 0 }}</td>
            <td>
              <button class="edit-btn" @click="startEditTour(t)">Edit</button>
              <button class="del-btn" @click="del(t.id)">Delete</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Tour edit/add dialog -->
    <div v-if="showTourForm" class="dialog-overlay" @mousedown.self="showTourForm=false">
      <div class="dialog" style="max-width:700px;">
        <h3>{{ editingId ? 'Edit Tour' : 'Add New Tour' }}</h3>
        <form @submit.prevent="saveTour">
          <div class="form-row">
            <div class="form-group"><label>Slug</label><input v-model="tourForm.slug" type="text" placeholder="beijing" /></div>
            <div class="form-group"><label>Label</label><input v-model="tourForm.label" type="text" placeholder="Beijing" /></div>
          </div>
          <div class="form-group"><label>Tagline</label><input v-model="tourForm.tagline" type="text" /></div>
          <div class="form-group"><label>Description</label><textarea v-model="tourForm.description" rows="4"></textarea></div>
          <div class="form-row">
            <div class="form-group">
              <label>Tour Image</label>
              <div class="image-input-row">
                <input v-model="tourForm.image_url" type="text" placeholder="https://... or upload below" class="image-url-input" />
                <div class="upload-btn-wrap">
                  <input
                    type="file"
                    accept="image/jpeg,image/png,image/gif,image/webp"
                    @change="handleImageUpload"
                    class="image-file-input"
                    :disabled="imageUploading"
                  />
                  <button type="button" class="upload-btn" :disabled="imageUploading">
                    {{ imageUploading ? 'Uploading...' : '📁 Upload' }}
                  </button>
                </div>
              </div>
              <div v-if="tourForm.image_url" class="image-preview">
                <img :src="tourForm.image_url" alt="Tour image preview" />
                <button type="button" class="clear-image-btn" @click="tourForm.image_url = ''" title="Clear image">✕</button>
              </div>
            </div>
            <div class="form-group"><label>Order Index</label><input v-model.number="tourForm.order_index" type="number" min="0" /></div>
          </div>

          <!-- Highlights sub-section -->
          <div class="highlights-section">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
              <label style="font-size:0.9rem;font-weight:600;color:#555;">Highlights (activities)</label>
              <button type="button" class="add-highlight-btn" @click="addHighlight">+ Add Highlight</button>
            </div>
            <div v-if="!tourForm.highlights?.length" style="color:#999;font-size:0.85rem;padding:8px 0;">No highlights yet. Click "+ Add Highlight" to add activities.</div>
            <div v-for="(hl, idx) in tourForm.highlights" :key="idx" class="highlight-entry">
              <div class="form-row">
                <div class="form-group"><label>Title</label><input v-model="hl.title" type="text" placeholder="Great Wall of China" /></div>
                <div class="form-group"><label>Order</label><input v-model.number="hl.order_index" type="number" min="0" /></div>
              </div>
              <div class="form-group"><label>Description</label><textarea v-model="hl.description" rows="2" placeholder="Hike the restored sections..."></textarea></div>
              <div class="form-group">
                <label>Image</label>
                <div class="image-input-row">
                  <input v-model="hl.image_url" type="text" placeholder="https://... or upload" class="image-url-input" />
                  <div class="upload-btn-wrap">
                    <input type="file" accept="image/jpeg,image/png,image/gif,image/webp" @change="handleHighlightImageUpload($event, idx)" class="image-file-input" />
                    <button type="button" class="upload-btn">📁 Upload</button>
                  </div>
                </div>
                <div v-if="hl.image_url" class="hl-image-preview">
                  <img :src="hl.image_url" alt="Highlight preview" />
                  <button type="button" class="clear-image-btn" @click="hl.image_url = ''" title="Clear image">✕</button>
                </div>
              </div>
              <button type="button" class="remove-highlight-btn" @click="removeHighlight(idx)">✕ Remove</button>
            </div>
          </div>

          <div v-if="error" class="form-error">{{ error }}</div>
          <div style="display:flex;gap:8px;justify-content:flex-end;margin-top:16px;">
            <button type="button" class="btn btn-outline" @click="showTourForm=false">Cancel</button>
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

.status-badge {
  display: inline-block;
  padding: 3px 10px;
  border-radius: 12px;
  font-size: 0.8rem;
  font-weight: 600;
  background: #fee2e2;
  color: #c0392b;
  transition: all 0.2s;
}
.status-badge.active {
  background: #dcfce7;
  color: #15803d;
}

.edit-btn { padding: 4px 10px; font-size: 0.8rem; color: #2563eb; border: 1px solid #2563eb; background: none; border-radius: 4px; cursor: pointer; }
.del-btn { padding: 4px 10px; font-size: 0.8rem; color: #c0392b; border: 1px solid #e74c3c; background: none; border-radius: 4px; cursor: pointer; }
.btn { padding: 8px 20px; border-radius: 6px; font-size: 0.9rem; font-weight: 600; cursor: pointer; border: 2px solid transparent; }
.btn-primary { background: var(--color-primary, #C41E3A); color: #fff; }
.btn-outline { background: transparent; border-color: var(--color-primary, #C41E3A); color: var(--color-primary, #C41E3A); }
.form-row { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.form-group { margin-bottom: 12px; }
.form-group label { display: block; font-size: 0.85rem; font-weight: 600; margin-bottom: 4px; }
.form-group input, .form-group textarea { width: 100%; padding: 8px 10px; border: 1px solid #ddd; border-radius: 6px; font-family: inherit; box-sizing: border-box; }
.dialog-overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.4); display: flex; align-items: center; justify-content: center; z-index: 300; }
.dialog { background: #fff; border-radius: 12px; padding: 28px; width: 90%; max-height: 90vh; overflow-y: auto; }
.form-error { color: #c0392b; background: #fdecea; padding: 8px; border-radius: 6px; font-size: 0.85rem; margin-bottom: 8px; }

/* Highlights section */
.highlights-section {
  margin-top: 20px;
  padding: 16px;
  background: #fafafa;
  border-radius: 8px;
  border: 1px solid #eee;
}
.add-highlight-btn {
  padding: 4px 12px;
  font-size: 0.8rem;
  background: var(--color-primary, #C41E3A);
  color: #fff;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}
.highlight-entry {
  padding: 12px;
  margin-bottom: 12px;
  background: #fff;
  border: 1px solid #e5e5e5;
  border-radius: 8px;
}
.remove-highlight-btn {
  margin-top: 8px;
  padding: 4px 10px;
  font-size: 0.8rem;
  color: #c0392b;
  border: 1px solid #e74c3c;
  background: none;
  border-radius: 4px;
  cursor: pointer;
}

/* Image input with upload */
.image-input-row {
  display: flex;
  gap: 8px;
  align-items: stretch;
}
.image-url-input {
  flex: 1;
}
.upload-btn-wrap {
  position: relative;
  flex-shrink: 0;
}
.image-file-input {
  position: absolute;
  inset: 0;
  opacity: 0;
  cursor: pointer;
  z-index: 2;
}
.image-file-input:disabled {
  cursor: not-allowed;
}
.upload-btn {
  height: 100%;
  padding: 8px 14px;
  font-size: 0.85rem;
  font-weight: 600;
  background: var(--color-primary, #C41E3A);
  color: #fff;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  white-space: nowrap;
}
.upload-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}
.image-preview {
  position: relative;
  margin-top: 10px;
  width: 160px;
  height: 110px;
  border-radius: 8px;
  overflow: hidden;
  border: 1px solid #eee;
}
.image-preview img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}
.clear-image-btn {
  position: absolute;
  top: 6px;
  right: 6px;
  width: 24px;
  height: 24px;
  border-radius: 50%;
  background: rgba(0, 0, 0, 0.6);
  color: #fff;
  border: none;
  cursor: pointer;
  font-size: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
}
.clear-image-btn:hover {
  background: rgba(196, 30, 58, 0.9);
}

.hl-image-preview {
  position: relative;
  margin-top: 10px;
  width: 120px;
  height: 80px;
  border-radius: 8px;
  overflow: hidden;
  border: 1px solid #eee;
}
.hl-image-preview img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

@media (max-width: 600px) {
  .form-row { grid-template-columns: 1fr; }
}
</style>
