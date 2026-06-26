import { computed, ref, watch } from 'vue'
import zh from './zh'
import en from './en'

const STORAGE_KEY = 'fund-quant-locale'
const catalogs = { zh, en }

export const locale = ref(localStorage.getItem(STORAGE_KEY) || 'zh')

watch(locale, (val) => {
  localStorage.setItem(STORAGE_KEY, val)
  document.documentElement.lang = val === 'en' ? 'en' : 'zh-CN'
  document.title = catalogs[val]?.app?.title || catalogs.zh.app.title
})

export function useI18n() {
  const messages = computed(() => catalogs[locale.value] || catalogs.zh)

  function t(path, params = {}) {
    const keys = path.split('.')
    let val = messages.value
    for (const k of keys) {
      val = val?.[k]
    }
    if (typeof val !== 'string') return path
    return val.replace(/\{(\w+)\}/g, (_, key) => params[key] ?? `{${key}}`)
  }

  function setLocale(lang) {
    locale.value = lang === 'en' ? 'en' : 'zh'
  }

  function toggleLocale() {
    setLocale(locale.value === 'zh' ? 'en' : 'zh')
  }

  return { locale, t, setLocale, toggleLocale }
}

// init document lang on load
document.documentElement.lang = locale.value === 'en' ? 'en' : 'zh-CN'
document.title = catalogs[locale.value]?.app?.title || catalogs.zh.app.title
