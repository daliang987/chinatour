import { ref } from 'vue'

const siteName = ref('Wendy\'s China Tour')
const siteTagline = ref('')
const footerText = ref('')
const loaded = ref(false)

export function useSiteSettings() {
  async function loadSiteSettings() {
    if (loaded.value) return
    try {
      const res = await fetch('/api/content/site-settings')
      const data = await res.json()
      if (data) {
        siteName.value = data.site_name || 'Wendy\'s China Tour'
        siteTagline.value = data.site_tagline || ''
        footerText.value = data.footer_text || ''
        loaded.value = true
      }
    } catch {}
  }

  return { siteName, siteTagline, footerText, loadSiteSettings }
}
