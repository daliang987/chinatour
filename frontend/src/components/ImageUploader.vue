<script setup>
import { ref } from 'vue'

const props = defineProps({
  modelValue: String,
  placeholder: { type: String, default: 'Click to upload image' },
})

const emit = defineEmits(['update:modelValue'])

const uploading = ref(false)
const error = ref('')
const previewUrl = ref(props.modelValue || '')

async function handleUpload(event) {
  const file = event.target.files[0]
  if (!file) return

  // Validate file type
  const allowedTypes = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
  if (!allowedTypes.includes(file.type)) {
    error.value = 'Please upload a valid image file (JPG, PNG, GIF, or WebP)'
    return
  }

  // Validate file size (5MB max)
  if (file.size > 5 * 1024 * 1024) {
    error.value = 'File size must be less than 5MB'
    return
  }

  uploading.value = true
  error.value = ''

  try {
    const formData = new FormData()
    formData.append('file', file)

    const res = await fetch('/api/upload/image', {
      method: 'POST',
      body: formData,
    })

    if (!res.ok) {
      const data = await res.json()
      throw new Error(data.detail || 'Upload failed')
    }

    const data = await res.json()
    previewUrl.value = data.url
    emit('update:modelValue', data.url)
  } catch (e) {
    error.value = e.message || 'Upload failed'
  } finally {
    uploading.value = false
  }
}

function clearImage() {
  previewUrl.value = ''
  emit('update:modelValue', '')
}
</script>

<template>
  <div class="image-uploader">
    <div v-if="previewUrl" class="preview-container">
      <img :src="previewUrl" alt="Preview" class="preview-image" />
      <div class="preview-actions">
        <button type="button" class="change-btn" @click="$refs.fileInput.click()">
          Change
        </button>
        <button type="button" class="remove-btn" @click="clearImage">
          Remove
        </button>
      </div>
    </div>
    <div v-else class="upload-area" @click="$refs.fileInput.click()">
      <input
        ref="fileInput"
        type="file"
        accept="image/*"
        @change="handleUpload"
        class="file-input"
      />
      <div v-if="uploading" class="uploading">
        <div class="spinner"></div>
        <span>Uploading...</span>
      </div>
      <div v-else class="upload-placeholder">
        <span class="upload-icon">📷</span>
        <span class="upload-text">{{ placeholder }}</span>
      </div>
    </div>
    <div v-if="error" class="upload-error">{{ error }}</div>
  </div>
</template>

<style scoped>
.image-uploader {
  width: 100%;
}

.preview-container {
  position: relative;
  width: 100%;
  padding-top: 56.25%; /* 16:9 aspect ratio */
  border-radius: 8px;
  overflow: hidden;
  background: #f9fafb;
  border: 1px solid #e5e7eb;
}

.preview-image {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.preview-actions {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  display: flex;
  gap: 8px;
  padding: 12px;
  background: linear-gradient(transparent, rgba(0,0,0,0.6));
}

.change-btn,
.remove-btn {
  flex: 1;
  padding: 8px 16px;
  border: none;
  border-radius: 6px;
  font-size: 0.85rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.change-btn {
  background: rgba(255,255,255,0.9);
  color: #374151;
}

.change-btn:hover {
  background: #fff;
}

.remove-btn {
  background: rgba(196, 30, 58, 0.9);
  color: #fff;
}

.remove-btn:hover {
  background: var(--color-primary, #C41E3A);
}

.upload-area {
  position: relative;
  width: 100%;
  padding-top: 56.25%;
  border-radius: 8px;
  border: 2px dashed #d1d5db;
  background: #fafafa;
  cursor: pointer;
  transition: all 0.2s;
  overflow: hidden;
}

.upload-area:hover {
  border-color: var(--color-primary, #C41E3A);
  background: #fff;
}

.file-input {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  opacity: 0;
  cursor: pointer;
}

.upload-placeholder,
.uploading {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
}

.upload-icon {
  font-size: 2rem;
}

.upload-text {
  font-size: 0.9rem;
  color: #6b7280;
}

.spinner {
  width: 24px;
  height: 24px;
  border: 3px solid #f3f3f3;
  border-top: 3px solid var(--color-primary, #C41E3A);
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.uploading span {
  font-size: 0.85rem;
  color: #6b7280;
}

.upload-error {
  margin-top: 8px;
  padding: 8px 12px;
  background: #fdecea;
  color: #c0392b;
  border-radius: 6px;
  font-size: 0.85rem;
}
</style>
