<script setup>
import { ref, onMounted } from 'vue'

const themes = ref([])
const activeSlug = ref('')
const loading = ref(true)
const savingId = ref(null)
const expandedTheme = ref(null)

const colorGroups = [
  {
    title: 'Brand Colors',
    icon: '🎨',
    fields: [
      { key: 'primary_color', label: 'Primary', desc: 'Buttons, links, highlights' },
      { key: 'primary_dark_color', label: 'Primary Dark', desc: 'Hover states, darker accents' },
    ],
  },
  {
    title: 'Text Colors',
    icon: '✏️',
    fields: [
      { key: 'text_color', label: 'Text', desc: 'Main body text' },
      { key: 'text_light_color', label: 'Text Light', desc: 'Secondary text, captions' },
    ],
  },
  {
    title: 'Background Colors',
    icon: '🖼️',
    fields: [
      { key: 'bg_color', label: 'Background', desc: 'Page background' },
      { key: 'bg_alt_color', label: 'Alt Background', desc: 'Cards, sections' },
      { key: 'border_color', label: 'Border', desc: 'Dividers, outlines' },
    ],
  },
  {
    title: 'Hero Section',
    icon: '🌅',
    fields: [
      { key: 'hero_gradient_start', label: 'Gradient Start', desc: 'Hero banner start' },
      { key: 'hero_gradient_end', label: 'Gradient End', desc: 'Hero banner end' },
    ],
  },
]

onMounted(async () => {
  try {
    const res = await fetch('/api/theme/presets')
    if (res.ok) {
      const data = await res.json()
      themes.value = data
      activeSlug.value = data.find(t => t.is_active)?.slug || ''
    }
  } catch {} finally {
    loading.value = false
  }
})

async function activate(slug) {
  try {
    const res = await fetch(`/api/theme/activate/${slug}`, { method: 'PUT' })
    if (res.ok) {
      activeSlug.value = slug
      themes.value = themes.value.map(t => ({ ...t, is_active: t.slug === slug }))
    }
  } catch {}
}

async function updateColor(theme, field, value) {
  savingId.value = theme.id
  try {
    await fetch(`/api/theme/custom/${theme.id}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ [field]: value }),
    })
    theme[field] = value
  } catch {}
  finally { savingId.value = null }
}

function toggleExpand(id) {
  expandedTheme.value = expandedTheme.value === id ? null : id
}

function getPreviewGradient(t) {
  return `linear-gradient(135deg, ${t.hero_gradient_start}, ${t.hero_gradient_end})`
}
</script>

<template>
  <div class="themes-page">
    <div class="page-header">
      <div>
        <h1>Theme Settings</h1>
        <p class="page-subtitle">Choose a theme and customize colors. Changes take effect immediately.</p>
      </div>
    </div>

    <div v-if="loading" class="loading-state">
      <div class="loading-spinner"></div>
      <p>Loading themes...</p>
    </div>

    <div v-else class="theme-list">
      <div
        v-for="t in themes"
        :key="t.id"
        class="theme-card"
        :class="{ active: activeSlug === t.slug, expanded: expandedTheme === t.id }"
      >
        <!-- Theme Header -->
        <div class="theme-header" @click="toggleExpand(t.id)">
          <div class="theme-header-left">
            <div class="theme-name">
              <h3>{{ t.preset_name }}</h3>
              <span v-if="activeSlug === t.slug" class="active-badge">✓ Active</span>
            </div>
            <div class="theme-palette-preview">
              <div class="mini-swatch" :style="{ background: t.primary_color }"></div>
              <div class="mini-swatch" :style="{ background: t.hero_gradient_start }"></div>
              <div class="mini-swatch" :style="{ background: t.text_color }"></div>
              <div class="mini-swatch" :style="{ background: t.bg_color, border: '1px solid #e5e7eb' }"></div>
              <div class="mini-swatch" :style="{ background: t.bg_alt_color, border: '1px solid #e5e7eb' }"></div>
            </div>
          </div>
          <div class="theme-header-right">
            <button
              v-if="activeSlug !== t.slug"
              class="btn btn-primary btn-sm"
              @click.stop="activate(t.slug)"
            >Activate</button>
            <button class="expand-btn" :class="{ rotated: expandedTheme === t.id }">
              <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
                <path d="M6 8L10 12L14 8" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
              </svg>
            </button>
          </div>
        </div>

        <!-- Preview -->
        <div class="theme-preview-bar" :style="{ background: getPreviewGradient(t) }">
          <div class="preview-overlay">
            <span class="preview-label">Hero Preview</span>
          </div>
        </div>

        <!-- Expanded Color Editor -->
        <div v-if="expandedTheme === t.id" class="color-editor">
          <div v-for="group in colorGroups" :key="group.title" class="color-group">
            <div class="color-group-header">
              <span class="color-group-icon">{{ group.icon }}</span>
              <span class="color-group-title">{{ group.title }}</span>
            </div>
            <div class="color-fields">
              <div v-for="field in group.fields" :key="field.key" class="color-field">
                <div class="color-field-info">
                  <span class="color-field-label">{{ field.label }}</span>
                  <span class="color-field-desc">{{ field.desc }}</span>
                </div>
                <div class="color-field-control">
                  <div class="color-picker-wrapper">
                    <input
                      type="color"
                      :value="t[field.key]"
                      @input="updateColor(t, field.key, $event.target.value)"
                      class="color-input"
                    />
                    <div class="color-swatch" :style="{ background: t[field.key] }">
                      <input
                        type="color"
                        :value="t[field.key]"
                        @input="updateColor(t, field.key, $event.target.value)"
                        class="color-input-overlay"
                      />
                    </div>
                  </div>
                  <input
                    type="text"
                    :value="t[field.key]"
                    @change="updateColor(t, field.key, $event.target.value)"
                    class="color-hex-input"
                    maxlength="7"
                  />
                </div>
              </div>
            </div>
          </div>

          <!-- Live Preview -->
          <div class="live-preview">
            <div class="live-preview-title">Live Preview</div>
            <div class="live-preview-card" :style="{ background: t.bg_color, borderColor: t.border_color }">
              <div class="lp-hero" :style="{ background: getPreviewGradient(t) }">
                <h4 :style="{ color: '#fff' }">Discover China</h4>
                <p :style="{ color: 'rgba(255,255,255,0.85)' }">Personalized tours with a local guide</p>
                <button class="lp-btn" :style="{ background: t.primary_color, color: '#fff' }">Browse Tours</button>
              </div>
              <div class="lp-body" :style="{ background: t.bg_alt_color }">
                <h5 :style="{ color: t.text_color }">Why Travel With Me</h5>
                <p :style="{ color: t.text_light_color }">Experience the best of China with expert local knowledge and personalized service.</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.themes-page { max-width: 900px; }

.page-header { margin-bottom: 24px; }
.page-header h1 { font-size: 1.75rem; font-weight: 700; color: #1a1a2e; margin: 0 0 4px 0; }
.page-subtitle { color: #6b7280; font-size: 0.95rem; margin: 0; }

.loading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 300px;
  color: #666;
}
.loading-spinner {
  width: 36px; height: 36px;
  border: 3px solid #f3f3f3;
  border-top: 3px solid var(--color-primary, #C41E3A);
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin-bottom: 12px;
}
@keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }

.theme-list { display: flex; flex-direction: column; gap: 20px; }

.theme-card {
  background: #fff;
  border-radius: 16px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
  border: 2px solid transparent;
  overflow: hidden;
  transition: all 0.3s;
}
.theme-card.active { border-color: var(--color-primary, #C41E3A); }
.theme-card.expanded { box-shadow: 0 4px 16px rgba(0,0,0,0.1); }

/* Theme Header */
.theme-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 24px;
  cursor: pointer;
  transition: background 0.2s;
}
.theme-header:hover { background: #fafafa; }
.theme-header-left { display: flex; align-items: center; gap: 20px; flex: 1; }
.theme-name h3 { font-size: 1.1rem; font-weight: 600; color: #1a1a2e; margin: 0 0 4px 0; }
.active-badge {
  font-size: 0.75rem;
  font-weight: 600;
  color: #15803d;
  background: #dcfce7;
  padding: 2px 10px;
  border-radius: 10px;
}

.theme-palette-preview { display: flex; gap: 4px; }
.mini-swatch {
  width: 28px; height: 28px;
  border-radius: 6px;
  box-shadow: 0 1px 2px rgba(0,0,0,0.1);
}

.theme-header-right { display: flex; align-items: center; gap: 12px; }
.expand-btn {
  background: none; border: none; color: #6b7280; cursor: pointer;
  transition: transform 0.2s;
  display: flex; align-items: center;
}
.expand-btn.rotated { transform: rotate(180deg); }

.btn-sm { padding: 6px 16px; font-size: 0.85rem; }
.btn-primary {
  background: var(--color-primary, #C41E3A); color: #fff;
  border: none; border-radius: 8px; font-weight: 600; cursor: pointer;
  transition: all 0.2s;
}
.btn-primary:hover { transform: translateY(-1px); }

/* Preview Bar */
.theme-preview-bar {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
}
.preview-overlay {
  background: rgba(0,0,0,0.15);
  padding: 4px 12px;
  border-radius: 6px;
}
.preview-label { color: rgba(255,255,255,0.9); font-size: 0.8rem; font-weight: 500; }

/* Color Editor */
.color-editor {
  padding: 24px;
  border-top: 1px solid #e5e7eb;
}

.color-group {
  margin-bottom: 24px;
}
.color-group:last-of-type { margin-bottom: 0; }

.color-group-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 16px;
}
.color-group-icon { font-size: 1.1rem; }
.color-group-title {
  font-size: 0.95rem;
  font-weight: 600;
  color: #374151;
}

.color-fields {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 16px;
}

.color-field {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  background: #f9fafb;
  border-radius: 10px;
  border: 1px solid #f3f4f6;
  transition: border-color 0.2s;
}
.color-field:hover { border-color: #d1d5db; }

.color-field-info { flex: 1; min-width: 0; }
.color-field-label {
  display: block;
  font-size: 0.85rem;
  font-weight: 600;
  color: #374151;
}
.color-field-desc {
  display: block;
  font-size: 0.75rem;
  color: #9ca3af;
  margin-top: 2px;
}

.color-field-control {
  display: flex;
  align-items: center;
  gap: 10px;
}

.color-picker-wrapper {
  position: relative;
  width: 40px;
  height: 40px;
}
.color-swatch {
  width: 40px;
  height: 40px;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  cursor: pointer;
  overflow: hidden;
  position: relative;
}
.color-input-overlay {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  opacity: 0;
  cursor: pointer;
}
.color-input {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  opacity: 0;
  cursor: pointer;
}

.color-hex-input {
  width: 80px;
  padding: 6px 8px;
  border: 1px solid #d1d5db;
  border-radius: 6px;
  font-size: 0.8rem;
  font-family: 'SF Mono', 'Fira Code', monospace;
  text-align: center;
  color: #374151;
  transition: border-color 0.2s;
}
.color-hex-input:focus {
  outline: none;
  border-color: var(--color-primary, #C41E3A);
  box-shadow: 0 0 0 3px rgba(196, 30, 58, 0.1);
}

/* Live Preview */
.live-preview {
  margin-top: 24px;
  padding-top: 24px;
  border-top: 1px solid #e5e7eb;
}
.live-preview-title {
  font-size: 0.9rem;
  font-weight: 600;
  color: #6b7280;
  margin-bottom: 12px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}
.live-preview-card {
  border-radius: 12px;
  overflow: hidden;
  border: 1px solid;
  box-shadow: 0 4px 12px rgba(0,0,0,0.08);
}
.lp-hero {
  padding: 32px 24px;
  text-align: center;
}
.lp-hero h4 { font-size: 1.3rem; font-weight: 700; margin: 0 0 6px 0; }
.lp-hero p { font-size: 0.85rem; margin: 0 0 16px 0; opacity: 0.85; }
.lp-btn {
  padding: 8px 20px;
  border: none;
  border-radius: 6px;
  font-size: 0.85rem;
  font-weight: 600;
  cursor: pointer;
}
.lp-body {
  padding: 24px;
}
.lp-body h5 { font-size: 1rem; font-weight: 600; margin: 0 0 6px 0; }
.lp-body p { font-size: 0.85rem; margin: 0; line-height: 1.6; }

@media (max-width: 768px) {
  .theme-header { flex-direction: column; align-items: flex-start; gap: 12px; }
  .theme-header-right { width: 100%; justify-content: space-between; }
  .color-fields { grid-template-columns: 1fr; }
}
</style>
