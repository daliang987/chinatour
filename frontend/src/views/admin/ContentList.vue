<script setup>
/**
 * Generic content list component used by Destinations, Features, Reviews pages.
 * Props: title, apiPath, fields (array of {key, label, type}), initialForm
 */
import { ref, onMounted } from 'vue'

const props = defineProps({
  title: String,
  apiPath: String,
  // Each field: { key, label, type='text'|'number'|'select', options?, placeholder? }
  fields: Array,
  sortKey: { type: String, default: 'order_index' },
  // When true, fetches all items including inactive (for admin pages)
  includeInactive: { type: Boolean, default: false },
})

const items = ref([])
const loading = ref(true)
const editing = ref(null)
const showForm = ref(false)
const form = ref({})
const saving = ref(false)
const error = ref('')
const successMsg = ref('')

async function fetchItems(urlSuffix) {
  const url = urlSuffix || `/api/content/${props.apiPath}${props.includeInactive ? '?include_inactive=true' : ''}`
  try {
    const res = await fetch(url)
    if (res.ok) items.value = await res.json()
  } catch {} finally { loading.value = false }
}

onMounted(() => fetchItems())

function startAdd() {
  form.value = {}
  props.fields.forEach(f => { form.value[f.key] = (f.default !== undefined ? f.default : (f.type === 'boolean' ? false : '')) })
  showForm.value = true
}

function startEdit(item) {
  editing.value = item.id
  form.value = { ...item }
  showForm.value = true
}

async function save() {
  saving.value = true; error.value = '';
  const id = form.value.id
  const payload = Object.fromEntries(Object.entries(form.value).filter(([_, v]) => v !== null && v !== undefined && v !== ''))
  try {
    const url = id ? `/api/content/${props.apiPath}/${id}` : `/api/content/${props.apiPath}`
    const method = id ? 'PUT' : 'POST'
    const res = await fetch(url, {
      method,
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    })
    if (res.ok) {
      loading.value = true
      await fetchItems()
      showForm.value = false
      editing.value = null
    } else {
      const data = await res.json().catch(() => ({}))
      error.value = data.detail || 'Failed to save.'
    }
  } catch { error.value = 'Network error.' }
  finally { saving.value = false }
}

async function del(id) {
  if (!confirm('Delete this item?')) return
  await fetch(`/api/content/${props.apiPath}/${id}`, { method: 'DELETE' })
  loading.value = true
  await fetchItems()
}
</script>

<template>
  <div>
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:24px;">
      <h1>{{ title }}</h1>
      <button class="btn btn-primary" @click="startAdd">+ Add New</button>
    </div>

    <div v-if="loading" style="color:#999">Loading...</div>
    <div v-else-if="items.length === 0" style="color:#999;text-align:center;padding:40px;">No items yet. Click "+ Add New" to create one.</div>
    <div v-else class="data-table-wrapper">
      <table class="data-table">
        <thead>
          <tr>
            <th v-for="f in fields" :key="f.key">{{ f.label }}</th>
            <th style="width:120px;">Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="item in items" :key="item.id">
            <td v-for="f in fields" :key="f.key">
              {{ f.type === 'boolean' ? (item[f.key] ? 'Yes' : 'No') : item[f.key] }}
            </td>
            <td>
              <button class="edit-btn" @click="startEdit(item)">Edit</button>
              <button class="del-btn" @click="del(item.id)">Delete</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Form Dialog -->
    <div v-if="showForm" class="dialog-overlay" @mousedown.self="showForm = false">
      <div class="dialog">
        <h3>{{ editing ? 'Edit' : 'Add' }} {{ title }}</h3>
        <form @submit.prevent="save">
          <div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;">
            <!-- Small fields side by side -->
            <template v-for="f in fields" :key="f.key">
              <template v-if="f.type === 'number' || f.type === 'boolean'">
                <div class="form-group">
                  <label v-if="f.type !== 'boolean'">{{ f.label }}</label>
                  <div v-if="f.type === 'boolean'" style="display:flex;align-items:center;gap:8px;margin-top:4px;">
                    <input type="checkbox" v-model="form[f.key]" id="fg-{{f.key}}" />
                    <label :for="'fg-'+f.key" style="margin:0;font-weight:normal;text-transform:none;">{{ f.label }}</label>
                  </div>
                  <input v-else v-model.number="form[f.key]" type="number" />
                </div>
              </template>
            </template>
          </div>
          <!-- Full-width fields -->
          <div v-for="f in fields" :key="f.key" class="form-group"
               :style="f.type === 'number' || f.type === 'boolean' ? '' : {}">
            <label>{{ f.label }}</label>
            <textarea v-if="f.type === 'textarea'" v-model="form[f.key]" rows="5"></textarea>
            <select v-else-if="f.options" v-model="form[f.key]">
              <option v-for="opt in f.options" :key="opt" :value="opt">{{ opt }}</option>
            </select>
            <input v-else-if="f.type === 'text'" v-model="form[f.key]" type="text" :placeholder="f.placeholder" />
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
.data-table td { padding: 12px 16px; font-size: 0.9rem; border-bottom: 1px solid #f5f5f5; }
.data-table tr:hover td { background: #fafafa; }

.edit-btn, .del-btn { padding: 4px 10px; font-size: 0.8rem; border-radius: 4px; cursor: pointer; border: 1px solid #ddd; background: none; margin-right: 4px; }
.del-btn { color: #c0392b; border-color: #e74c3c; }

.dialog-overlay {
  position: fixed; inset: 0; background: rgba(0,0,0,0.4); display: flex; align-items: center; justify-content: center; z-index: 300;
}
.dialog {
  background: #fff; border-radius: 12px; padding: 28px; width: 95%; max-width: 640px; max-height: 85vh; overflow-y: auto;
}
.dialog h3 { margin-bottom: 20px; }

.form-group { margin-bottom: 16px; }
.form-group label { display: block; font-size: 0.85rem; font-weight: 600; margin-bottom: 6px; color: #555; }
.form-group input[type="text"], .form-group input[type="number"], .form-group textarea, .form-group select {
  width: 100%; padding: 8px 12px; border: 1px solid #ddd; border-radius: 6px; font-size: 0.9rem; font-family: inherit; box-sizing: border-box;
}
.form-group input:focus, .form-group textarea:focus, .form-group select:focus {
  outline: none; border-color: var(--color-primary, #C41E3A);
}
.form-group textarea { resize: vertical; min-height: 80px; }

.btn { padding: 8px 20px; border-radius: 6px; font-size: 0.9rem; font-weight: 600; cursor: pointer; border: 2px solid transparent; }
.btn-primary { background: var(--color-primary, #C41E3A); color: #fff; }
.btn-outline { background: transparent; border-color: var(--color-primary, #C41E3A); color: var(--color-primary, #C41E3A); }
.form-error { color: #c0392b; background: #fdecea; padding: 8px; border-radius: 6px; font-size: 0.85rem; margin-bottom: 8px; }
</style>
