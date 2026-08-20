<script setup>
import { ref, onMounted } from 'vue'

const destinations = ref([])
const loading = ref(true)
const showForm = ref(false)
const editingId = ref(null)
const form = ref({ name: '', icon: '', description: '', order_index: 0, active: true })
const saving = ref(false)
const error = ref('')

const iconOptions = [
  { label: '🏛️ Museum / Historical', value: '&#x1F3DB;&#xFE0F;' },
  { label: '🏙️ City / Urban', value: '&#x1F3D9;&#xFE0F;' },
  { label: '🏖️ Beach / Coastal', value: '&#x1F3D6;&#xFE0F;' },
  { label: '🏔️ Mountain', value: '&#x1F3D4;&#xFE0F;' },
  { label: '🏰 Castle / Palace', value: '&#x1F3F0;' },
  { label: '🌃 Night City', value: '&#x1F303;' },
  { label: '🌆 Skyline', value: '&#x1F306;' },
  { label: '🗺️ Map / Explore', value: '&#x1F5FA;&#xFE0F;' },
  { label: '✈️ Airplane / Travel', value: '&#x2708;&#xFE0F;' },
  { label: '🚄 Bullet Train', value: '&#x1F684;' },
  { label: '🚗 Car / Road Trip', value: '&#x1F697;' },
  { label: '🎭 Culture / Arts', value: '&#x1F3AD;&#xFE0F;' },
  { label: '🍜 Food / Cuisine', value: '&#x1F35C;' },
  { label: '📸 Photography', value: '&#x1F4F8;' },
  { label: '🌍 Globe / World', value: '&#x1F30D;' },
  { label: '🐉 Dragon / Chinese', value: '&#x1F409;' },
  { label: '🎎 Traditional', value: '&#x1F38E;' },
  { label: '🏮 Lantern / Festival', value: '&#x1F3EE;' },
  { label: '⭐ Star / Popular', value: '&#x2B50;' },
  { label: '🌸 Cherry Blossom', value: '&#x1F338;' },
]

onMounted(async () => {
  try {
    const res = await fetch('/api/content/destinations?include_inactive=true')
    if (res.ok) destinations.value = await res.json()
  } catch {} finally { loading.value = false }
})

async function saveDestination() {
  saving.value = true; error.value = ''
  try {
    const id = form.value.id
    const url = id ? `/api/content/destinations/${id}` : '/api/content/destinations'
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

async function toggleActive(d) {
  d.active = !d.active
  await fetch(`/api/content/destinations/${d.id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ active: d.active }),
  })
}

function startAdd() {
  editingId.value = null
  form.value = { name: '', icon: '', description: '', order_index: 0, active: true }
  showForm.value = true
}

function startEdit(d) {
  editingId.value = d.id
  form.value = {
    id: d.id,
    name: d.name || '',
    icon: d.icon || '',
    description: d.description || '',
    order_index: d.order_index ?? 0,
    active: d.active ?? true,
  }
  showForm.value = true
}

async function del(id) {
  if (!confirm('Delete this destination?')) return
  await fetch(`/api/content/destinations/${id}`, { method: 'DELETE' })
  location.reload()
}
</script>

<template>
  <div>
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:24px;">
      <h1>Destinations</h1>
      <button class="btn btn-primary" @click="startAdd">+ Add New</button>
    </div>

    <div v-if="loading" style="color:#999">Loading...</div>
    <div v-else-if="destinations.length === 0" style="color:#999;text-align:center;padding:40px;">No destinations yet.</div>
    <div v-else class="data-table-wrapper">
      <table class="data-table">
        <thead>
          <tr>
            <th style="width:50px;">Icon</th>
            <th>Name</th>
            <th>Description</th>
            <th style="width:80px;">Order</th>
            <th style="width:100px;">Status</th>
            <th style="width:160px;">Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="d in destinations" :key="d.id">
            <td style="font-size:1.4rem;" v-html="d.icon"></td>
            <td><strong>{{ d.name }}</strong></td>
            <td style="max-width:300px;color:var(--color-text-light);font-size:0.9rem;">{{ d.description }}</td>
            <td>{{ d.order_index }}</td>
            <td>
              <span class="status-badge" :class="{ active: d.active }" @click="toggleActive(d)" style="cursor:pointer;" :title="d.active ? 'Click to hide' : 'Click to show'">
                {{ d.active ? 'Visible' : 'Hidden' }}
              </span>
            </td>
            <td>
              <button class="edit-btn" @click="startEdit(d)">Edit</button>
              <button class="del-btn" @click="del(d.id)">Delete</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Destination add/edit dialog -->
    <div v-if="showForm" class="dialog-overlay" @mousedown.self="showForm=false">
      <div class="dialog" style="max-width:600px;">
        <h3>{{ editingId ? 'Edit Destination' : 'Add New Destination' }}</h3>
        <form @submit.prevent="saveDestination">
          <div class="form-row">
            <div class="form-group"><label>Name</label><input v-model="form.name" type="text" placeholder="Beijing" /></div>
            <div class="form-group">
              <label>Icon</label>
              <select v-model="form.icon">
                <option value="" disabled>-- Select Icon --</option>
                <option v-for="opt in iconOptions" :key="opt.value" :value="opt.value" v-html="opt.label"></option>
              </select>
            </div>
          </div>
          <div class="form-group"><label>Description</label><textarea v-model="form.description" rows="3" placeholder="Explore the Great Wall, Forbidden City..."></textarea></div>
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
