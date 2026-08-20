<script setup>
import { ref, onMounted } from 'vue'

const reviews = ref([])
const loading = ref(true)
const showForm = ref(false)
const editingId = ref(null)
const form = ref({
  platform: 'x',
  username: '',
  rating: 5,
  text: '',
  source_name: '',
  source_url: '',
  show_rating: true,
  order_index: 0,
  active: false,
})
const saving = ref(false)
const error = ref('')

const platforms = [
  { value: 'x', label: 'X (Twitter)' },
  { value: 'google', label: 'Google' },
  { value: 'tripadvisor', label: 'TripAdvisor' },
  { value: 'facebook', label: 'Facebook' },
  { value: 'instagram', label: 'Instagram' },
  { value: 'other', label: 'Other' },
]

onMounted(async () => {
  try {
    const res = await fetch('/api/content/reviews?all_items=true')
    if (res.ok) reviews.value = await res.json()
  } catch {} finally { loading.value = false }
})

async function saveReview() {
  saving.value = true; error.value = ''
  try {
    const id = form.value.id
    const url = id ? `/api/content/reviews/${id}` : '/api/content/reviews'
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

async function toggleActive(r) {
  r.active = !r.active
  await fetch(`/api/content/reviews/${r.id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ active: r.active }),
  })
}

function startAdd() {
  editingId.value = null
  form.value = {
    platform: 'x',
    username: '',
    rating: 5,
    text: '',
    source_name: '',
    source_url: '',
    show_rating: true,
    order_index: 0,
    active: true,
  }
  showForm.value = true
}

function startEdit(r) {
  editingId.value = r.id
  form.value = {
    id: r.id,
    platform: r.platform || 'x',
    username: r.username || '',
    rating: r.rating ?? 5,
    text: r.text || '',
    source_name: r.source_name || '',
    source_url: r.source_url || '',
    show_rating: r.show_rating ?? true,
    order_index: r.order_index ?? 0,
    active: r.active ?? false,
  }
  showForm.value = true
}

async function del(id) {
  if (!confirm('Delete this review?')) return
  await fetch(`/api/content/reviews/${id}`, { method: 'DELETE' })
  location.reload()
}
</script>

<template>
  <div>
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:24px;">
      <h1>Client Reviews</h1>
      <button class="btn btn-primary" @click="startAdd">+ Add New</button>
    </div>

    <div v-if="loading" style="color:#999">Loading...</div>
    <div v-else-if="reviews.length === 0" style="color:#999;text-align:center;padding:40px;">No reviews yet.</div>
    <div v-else class="data-table-wrapper">
      <table class="data-table">
        <thead>
          <tr>
            <th style="width:80px;">Platform</th>
            <th style="width:120px;">Username</th>
            <th>Review Text</th>
            <th style="width:80px;">Order</th>
            <th style="width:100px;">Status</th>
            <th style="width:160px;">Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="r in reviews" :key="r.id">
            <td><span class="platform-badge" :class="r.platform">{{ r.platform || 'other' }}</span></td>
            <td style="color:#888;font-size:0.85rem;">{{ r.username || '—' }}</td>
            <td style="max-width:400px;color:var(--color-text-light);font-size:0.9rem;line-height:1.5;">{{ r.text }}</td>
            <td>{{ r.order_index }}</td>
            <td>
              <span class="status-badge" :class="{ active: r.active }" @click="toggleActive(r)" style="cursor:pointer;" :title="r.active ? 'Click to hide' : 'Click to show'">
                {{ r.active ? 'Visible' : 'Hidden' }}
              </span>
            </td>
            <td>
              <button class="edit-btn" @click="startEdit(r)">Edit</button>
              <button class="del-btn" @click="del(r.id)">Delete</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Review add/edit dialog -->
    <div v-if="showForm" class="dialog-overlay" @mousedown.self="showForm=false">
      <div class="dialog" style="max-width:600px;">
        <h3>{{ editingId ? 'Edit Review' : 'Add New Review' }}</h3>
        <form @submit.prevent="saveReview">
          <div class="form-row">
            <div class="form-group">
              <label>Platform</label>
              <select v-model="form.platform">
                <option v-for="p in platforms" :key="p.value" :value="p.value">{{ p.label }}</option>
              </select>
            </div>
            <div class="form-group">
              <label>Username</label>
              <input v-model="form.username" type="text" placeholder="@username" />
            </div>
          </div>
          <div class="form-row">
            <div class="form-group">
              <label>Rating</label>
              <div class="star-rating">
                <button
                  type="button"
                  v-for="n in 5"
                  :key="n"
                  class="star"
                  :class="{ filled: n <= form.rating }"
                  @click="form.rating = n"
                >★</button>
              </div>
            </div>
            <div class="form-group">
              <label>Order</label>
              <input v-model.number="form.order_index" type="number" min="0" />
            </div>
          </div>
          <div class="form-group">
            <label>Review Text</label>
            <textarea v-model="form.text" rows="5" placeholder="What did the traveler say..."></textarea>
          </div>
          <div class="form-row">
            <div class="form-group">
              <label>Source Name</label>
              <input v-model="form.source_name" type="text" placeholder="John Smith" />
            </div>
            <div class="form-group">
              <label>Source URL (optional)</label>
              <input v-model="form.source_url" type="url" placeholder="https://x.com/..." />
            </div>
          </div>
          <div class="form-group" style="margin-top:-4px;display:flex;align-items:center;">
            <label style="display:inline-flex;align-items:center;gap:8px;font-weight:normal;margin-bottom:0;cursor:pointer;">
              <input type="checkbox" v-model="form.show_rating" class="cb-input" /> Show star rating on card
            </label>
          </div>
          <div class="form-group" style="margin-top:-4px;display:flex;align-items:center;">
            <label style="display:inline-flex;align-items:center;gap:8px;font-weight:normal;margin-bottom:0;cursor:pointer;">
              <input type="checkbox" v-model="form.active" class="cb-input" /> Active (visible on homepage)
            </label>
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

.platform-badge {
  display: inline-block;
  padding: 3px 8px;
  border-radius: 4px;
  font-size: 0.75rem;
  font-weight: 600;
  text-transform: uppercase;
  background: #f0f0f0;
  color: #666;
}
.platform-badge.x {
  background: #000;
  color: #fff;
}
.platform-badge.google {
  background: #4285f4;
  color: #fff;
}
.platform-badge.tripadvisor {
  background: #00af87;
  color: #fff;
}
.platform-badge.facebook {
  background: #1877f2;
  color: #fff;
}
.platform-badge.instagram {
  background: linear-gradient(45deg, #f09433, #e6683c, #dc2743, #cc2366, #bc1888);
  color: #fff;
}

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
.form-group input, .form-group textarea, .form-group select { width: 100%; padding: 8px 10px; border: 1px solid #ddd; border-radius: 6px; font-family: inherit; box-sizing: border-box; }
.cb-input { width: auto !important; padding: 0 !important; flex-shrink: 0; cursor: pointer; }
.dialog-overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.4); display: flex; align-items: center; justify-content: center; z-index: 300; }
.dialog { background: #fff; border-radius: 12px; padding: 28px; width: 90%; max-height: 90vh; overflow-y: auto; }
.form-error { color: #c0392b; background: #fdecea; padding: 8px; border-radius: 6px; font-size: 0.85rem; margin-bottom: 8px; }

.star-rating {
  display: flex;
  gap: 4px;
}
.star {
  background: none;
  border: none;
  font-size: 1.8rem;
  cursor: pointer;
  color: #ddd;
  padding: 0;
  line-height: 1;
}
.star.filled {
  color: #fbbf24;
}

@media (max-width: 600px) {
  .form-row { grid-template-columns: 1fr; }
}
</style>
