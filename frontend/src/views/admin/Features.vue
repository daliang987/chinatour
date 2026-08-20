<script setup>
import { ref, onMounted } from 'vue'

const features = ref([])
const loading = ref(true)
const showForm = ref(false)
const editingId = ref(null)
const form = ref({ title: '', icon: '', description: '', order_index: 0, active: true })
const saving = ref(false)
const error = ref('')

const iconOptions = [
  { label: '💬 Chat / Communication', value: '&#x1F4AC;' },
  { label: '📅 Calendar / Scheduling', value: '&#x1F4C5;' },
  { label: '🎭 Culture / Local Experience', value: '&#x1F3AD;&#xFE0F;' },
  { label: '💰 Money / Value', value: '&#x1F4B6;' },
  { label: '🗺️ Map / Guiding', value: '&#x1F5FA;&#xFE0F;' },
  { label: '🚗 Transport', value: '&#x1F697;' },
  { label: '🏨 Hotel / Accommodation', value: '&#x1F3E8;' },
  { label: '🍜 Food / Cuisine', value: '&#x1F35C;' },
  { label: '📸 Photography', value: '&#x1F4F8;' },
  { label: '🎯 Customized / Tailored', value: '&#x1F3AF;' },
  { label: '⭐ Quality / Premium', value: '&#x2B50;' },
  { label: '❤️ Heart / Care', value: '&#x2764;&#xFE0F;' },
  { label: '🌍 Globe / International', value: '&#x1F30D;' },
  { label: '✈️ Airplane / Travel', value: '&#x2708;&#xFE0F;' },
  { label: '🏛️ Museum / History', value: '&#x1F3DB;&#xFE0F;' },
  { label: '🎒 Backpack / Adventure', value: '&#x1F392;' },
  { label: '🧳 Luggage / Trip', value: '&#x1F9F3;' },
  { label: '🏞️ Nature / Scenery', value: '&#x1F3DE;&#xFE0F;' },
  { label: '🎎 Cultural / Traditional', value: '&#x1F38E;' },
  { label: '🐉 Dragon / Chinese Culture', value: '&#x1F409;' },
]

onMounted(async () => {
  try {
    const res = await fetch('/api/content/features?include_inactive=true')
    if (res.ok) features.value = await res.json()
  } catch {} finally { loading.value = false }
})

async function saveFeature() {
  saving.value = true; error.value = ''
  try {
    const id = form.value.id
    const url = id ? `/api/content/features/${id}` : '/api/content/features'
    const method = id ? 'PUT' : 'POST'
    const payload = { ...form.value }
    delete payload.id
    const res = await fetch(url, {
      method,
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    })
    if (res.ok) { showForm.value = false; location.reload() }
    else error.value = 'Failed.'
  } catch { error.value = 'Network error.' }
  finally { saving.value = false }
}

async function toggleActive(f) {
  f.active = !f.active
  await fetch(`/api/content/features/${f.id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ active: f.active }),
  })
}

function startAdd() {
  editingId.value = null
  form.value = { title: '', icon: '', description: '', order_index: 0, active: true }
  showForm.value = true
}

function startEdit(f) {
  editingId.value = f.id
  form.value = {
    id: f.id,
    title: f.title || '',
    icon: f.icon || '',
    description: f.description || '',
    order_index: f.order_index ?? 0,
    active: f.active ?? true,
  }
  showForm.value = true
}

async function del(id) {
  if (!confirm('Delete this feature?')) return
  await fetch(`/api/content/features/${id}`, { method: 'DELETE' })
  location.reload()
}
</script>

<template>
  <div>
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:24px;">
      <h1>Features</h1>
      <button class="btn btn-primary" @click="startAdd">+ Add New</button>
    </div>

    <div v-if="loading" style="color:#999">Loading...</div>
    <div v-else-if="features.length === 0" style="color:#999;text-align:center;padding:40px;">No features yet.</div>
    <div v-else class="data-table-wrapper">
      <table class="data-table">
        <thead>
          <tr>
            <th style="width:50px;">Icon</th>
            <th>Title</th>
            <th>Description</th>
            <th style="width:80px;">Order</th>
            <th style="width:100px;">Status</th>
            <th style="width:160px;">Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="f in features" :key="f.id">
            <td style="font-size:1.4rem;" v-html="f.icon"></td>
            <td><strong>{{ f.title }}</strong></td>
            <td style="max-width:300px;color:var(--color-text-light);font-size:0.9rem;">{{ f.description }}</td>
            <td>{{ f.order_index }}</td>
            <td>
              <span class="status-badge" :class="{ active: f.active }" @click="toggleActive(f)" style="cursor:pointer;" :title="f.active ? 'Click to hide' : 'Click to show'">
                {{ f.active ? 'Visible' : 'Hidden' }}
              </span>
            </td>
            <td>
              <button class="edit-btn" @click="startEdit(f)">Edit</button>
              <button class="del-btn" @click="del(f.id)">Delete</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Feature add/edit dialog -->
    <div v-if="showForm" class="dialog-overlay" @mousedown.self="showForm=false">
      <div class="dialog" style="max-width:600px;">
        <h3>{{ editingId ? 'Edit Feature' : 'Add New Feature' }}</h3>
        <form @submit.prevent="saveFeature">
          <div class="form-row">
            <div class="form-group"><label>Title</label><input v-model="form.title" type="text" placeholder="English-Speaking Guide" /></div>
            <div class="form-group">
              <label>Icon</label>
              <select v-model="form.icon">
                <option value="" disabled>-- Select Icon --</option>
                <option v-for="opt in iconOptions" :key="opt.value" :value="opt.value" v-html="opt.label"></option>
              </select>
            </div>
          </div>
          <div class="form-group"><label>Description</label><textarea v-model="form.description" rows="3" placeholder="Fluent English communication..."></textarea></div>
          <div class="form-row">
            <div class="form-group"><label>Order</label><input v-model.number="form.order_index" type="number" min="0" /></div>
            <div class="form-group" style="display:flex;align-items:flex-end;padding-bottom:4px;">
              <label style="display:inline-flex;align-items:center;gap:8px;font-weight:normal;margin-bottom:0;">
                <input type="checkbox" v-model="form.active" /> Active (visible on homepage)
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
.form-group input, .form-group textarea, .form-group select { width: 100%; padding: 8px 10px; border: 1px solid #ddd; border-radius: 6px; font-family: inherit; font-size: 0.9rem; box-sizing: border-box; background: #fff; }
.dialog-overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.4); display: flex; align-items: center; justify-content: center; z-index: 300; }
.dialog { background: #fff; border-radius: 12px; padding: 28px; width: 90%; max-height: 90vh; overflow-y: auto; }
.form-error { color: #c0392b; background: #fdecea; padding: 8px; border-radius: 6px; font-size: 0.85rem; margin-bottom: 8px; }

@media (max-width: 600px) {
  .form-row { grid-template-columns: 1fr; }
}
</style>
