import { ref } from 'vue'

// Default values (Classic Red)
const defaults = {
  primaryColor: '#C41E3A',
  primaryDarkColor: '#9B1830',
  textColor: '#2D2D2D',
  textLightColor: '#666666',
  bgColor: '#FFFFFF',
  bgAltColor: '#F8F8F8',
  borderColor: '#E5E5E5',
  heroGradientStart: '#C41E3A',
  heroGradientEnd: '#9B1830',
}

const themeVars = ref({ ...defaults })

function applyCSS(vars) {
  const root = document.documentElement
  const cssMap = {
    primaryColor: '--color-primary',
    primaryDarkColor: '--color-primary-dark',
    textColor: '--color-text',
    textLightColor: '--color-text-light',
    bgColor: '--color-bg',
    bgAltColor: '--color-bg-alt',
    borderColor: '--color-border',
    heroGradientStart: '--hero-gradient-start',
    heroGradientEnd: '--hero-gradient-end',
  }
  for (const [key, cssVar] of Object.entries(cssMap)) {
    if (vars[key]) root.style.setProperty(cssVar, vars[key])
  }
}

export function useTheme() {
  async function loadActiveTheme() {
    try {
      const res = await fetch('/api/theme/active')
      const data = await res.json()
      if (data && data.id) {
        const mapped = {
          primaryColor: data.primary_color,
          primaryDarkColor: data.primary_dark_color,
          textColor: data.text_color,
          textLightColor: data.text_light_color,
          bgColor: data.bg_color,
          bgAltColor: data.bg_alt_color,
          borderColor: data.border_color,
          heroGradientStart: data.hero_gradient_start,
          heroGradientEnd: data.hero_gradient_end,
        }
        themeVars.value = mapped
        applyCSS(mapped)
      }
    } catch {
      // Use defaults
    }
  }

  return { themeVars, loadActiveTheme }
}
