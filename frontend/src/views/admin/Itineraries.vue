<script setup>
import { ref, onMounted, computed } from 'vue'

const itineraries = ref([])
const loading = ref(true)
const showForm = ref(false)
const editingId = ref(null)
const form = ref(createEmptyForm())
const saving = ref(false)
const error = ref('')

// For textarea binding — includes/excludes as newline strings
const includesText = computed({
  get: () => (form.value.includes || []).join('\n'),
  set: v => { form.value.includes = v.split('\n').map(s => s.trim()).filter(Boolean) },
})

const excludesText = computed({
  get: () => (form.value.excludes || []).join('\n'),
  set: v => { form.value.excludes = v.split('\n').map(s => s.trim()).filter(Boolean) },
})

function createEmptyForm() {
  return { title: '', tag: '', days: null, price_text: '', includes: [], excludes: [], published: false, order_index: 0, days_list: [] }
}

onMounted(async () => {
  try { const res = await fetch('/api/content/itineraries?all_items=true'); if (res.ok) itineraries.value = await res.json() }
  catch {} finally { loading.value = false }
})

async function save() {
  saving.value = true; error.value = ''
  try {
    const id = form.value.id
    const url = id ? `/api/content/itineraries/${id}` : '/api/content/itineraries'
    const method = id ? 'PUT' : 'POST'
    // Sync day items from textareas before sending
    syncDayItems()
    const payload = { ...form.value }; delete payload.id
    payload.includes = (payload.includes || []).filter(x => x.trim())
    payload.excludes = (payload.excludes || []).filter(x => x.trim())
    payload.days_list = (payload.days_list || []).filter(d => d.title && (d.items || []).some(i => i.trim()))
    const res = await fetch(url, { method, headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) })
    if (!res.ok) { const e = await res.text(); error.value = e }
    else { showForm.value = false; location.reload() }
  } catch { error.value = 'Network error.' }
  finally { saving.value = false }
}

function startAdd() { editingId.value = null; form.value = createEmptyForm(); showForm.value = true }

function startEdit(t) {
  editingId.value = t.id
  form.value = {
    id: t.id, title: t.title, tag: t.tag || '', days: t.days, price_text: t.price_text || '',
    includes: [...(t.includes || [])], excludes: [...(t.excludes || [])],
    published: t.published, order_index: t.order_index,
    days_list: t.days_list ? JSON.parse(JSON.stringify(t.days_list)) : [],
    _dayTexts: t.days_list ? t.days_list.map(d => (d.items || []).join('\n')) : [],
  }
  showForm.value = true
}

async function togglePublished(t) {
  t.published = !t.published
  await fetch(`/api/content/itineraries/${t.id}`, { method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ published: t.published }) })
}

async function del(id) { if (!confirm('Delete this itinerary?')) return; await fetch(`/api/content/itineraries/${id}`, { method: 'DELETE' }); location.reload() }

// Day helpers
function addDay() {
  const idx = (form.value.days_list || []).length + 1
  form.value.days_list.push({ day_label: `Day ${idx}`, title: '', items: [''] })
  form.value._dayTexts.push('')
}

function removeDay(idx) {
  form.value.days_list.splice(idx, 1)
  form.value._dayTexts.splice(idx, 1)
  form.value.days_list.forEach((d, i) => d.day_label = `Day ${i + 1}`)
}

function addItem(dayIdx) { form.value.days_list[dayIdx].items.push('') }

function removeItem(dayIdx, itemIdx) { form.value.days_list[dayIdx].items.splice(itemIdx, 1) }

function syncDayItems() {
  const texts = form.value._dayTexts || []
  form.value.days_list.forEach((day, i) => { day.items = (texts[i] || '').split('\n').map(s => s.trim()).filter(Boolean) || [''] })
}
</script>

<template>
  <div>
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:24px;">
      <h1>Sample Itineraries</h1>
      <button class="btn btn-primary" @click="startAdd">+ Add Itinerary</button>
    </div>

    <div v-if="loading" style="color:#999">Loading...</div>
    <div v-else-if="!itineraries.length" style="color:#999;text-align:center;padding:40px;">No itineraries yet.</div>
    <div v-else class="data-table-wrapper">
      <table class="data-table">
        <thead>
          <tr><th>Title</th><th>Tag</th><th>Days</th><th>Status</th><th>Day Details</th><th style="width:180px;">Actions</th></tr>
        </thead>
        <tbody>
          <tr v-for="t in itineraries" :key="t.id">
            <td><strong>{{ t.title }}</strong></td>
            <td style="font-size:0.85rem;color:#888">{{ t.tag }}</td>
            <td>{{ t.days }}</td>
            <td>
              <span class="status-badge" :class="{ active: t.published }" @click="togglePublished(t)" style="cursor:pointer;" :title="t.published ? 'Click to unpublish' : 'Click to publish'">
                {{ t.published ? 'Published' : 'Unpublished' }}
              </span>
            </td>
            <td>{{ t.days_list?.length || 0 }}</td>
            <td>
              <button class="edit-btn" @click="startEdit(t)">Edit</button>
              <button class="del-btn" @click="del(t.id)">Delete</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div v-if="showForm" class="dialog-overlay" @mousedown.self="showForm=false">
      <div class="dialog" style="max-width:800px;">
        <h3>{{ editingId ? 'Edit Itinerary' : 'Add New Itinerary' }}</h3>
        <form @submit.prevent="save">
          <div class="form-row">
            <div class="form-group"><label>Title *</label><input v-model="form.title" type="text" required placeholder="Beijing Essentials — 3 Days" /></div>
            <div class="form-group"><label>Tag</label><input v-model="form.tag" type="text" placeholder="Most Popular" /></div>
          </div>
          <div class="form-row">
            <div class="form-group"><label>Days Count</label><input v-model.number="form.days" type="number" min="1" /></div>
            <div class="form-group"><label>Price Text</label><input v-model="form.price_text" type="text" placeholder="From $450/person" /></div>
          </div>
          <div class="form-group">
            <label>Includes (one per line)</label>
            <textarea v-model="includesText" rows="3" placeholder="Hotel pickup&#10;All entrance fees"></textarea>
          </div>
          <div class="form-group">
            <label>Excludes (one per line)</label>
            <textarea v-model="excludesText" rows="3" placeholder="Flights&#10;Meals"></textarea>
          </div>

          <div class="days-section">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
              <label style="font-size:0.9rem;font-weight:600;color:#555;">Daily Schedule</label>
              <button type="button" class="add-highlight-btn" @click="addDay">+ Add Day</button>
            </div>
            <div v-if="!form.days_list?.length" style="color:#999;font-size:0.85rem;padding:8px 0;">No days added. Click "+ Add Day" to build schedule.</div>
            <div v-for="(day, dIdx) in form.days_list" :key="dIdx" class="day-entry">
              <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
                <strong style="font-size:0.9rem;color:#333;">{{ day.day_label }}</strong>
                <button type="button" class="remove-highlight-btn" @click="removeDay(dIdx)">✕ Remove Day</button>
              </div>
              <div class="form-row">
                <div class="form-group"><label>Day Label</label><input v-model="day.day_label" type="text" placeholder="Day 1" /></div>
                <div class="form-group"><label>Title</label><input v-model="day.title" type="text" placeholder="City Center" /></div>
              </div>
              <div class="form-group">
                <label>Activities (one per line)</label>
                <textarea :value="form._dayTexts?.[dIdx] || ''" @input="form._dayTexts[dIdx] = $event.target.value" rows="4" placeholder="Tiananmen Square&#10;Jingshan Park sunset view&#10;Peking Duck dinner"></textarea>
              </div>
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
.form-group input, .form-group textarea { width: 100%; padding: 8px 10px; border: 1px solid #ddd; border-radius: 6px; font-family: inherit; box-sizing: border-box; }
.dialog-overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.4); display: flex; align-items: center; justify-content: center; z-index: 300; }
.dialog { background: #fff; border-radius: 12px; padding: 28px; width: 90%; max-height: 90vh; overflow-y: auto; }
.form-error { color: #c0392b; background: #fdecea; padding: 8px; border-radius: 6px; font-size: 0.85rem; margin-bottom: 8px; }
.days-section { margin-top: 20px; padding: 16px; background: #fafafa; border-radius: 8px; border: 1px solid #eee; }
.add-highlight-btn { padding: 4px 12px; font-size: 0.8rem; background: var(--color-primary, #C41E3A); color: #fff; border: none; border-radius: 4px; cursor: pointer; }
.day-entry { padding: 12px; margin-bottom: 12px; background: #fff; border: 1px solid #e5e5e5; border-radius: 8px; }
.remove-highlight-btn { padding: 4px 10px; font-size: 0.8rem; color: #c0392b; border: 1px solid #e74c3c; background: none; border-radius: 4px; cursor: pointer; }
@media (max-width: 600px) { .form-row { grid-template-columns: 1fr; } }
</style>
