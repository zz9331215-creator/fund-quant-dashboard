const STORAGE_KEY = 'fq-macro-cache-v1'
const TTL_MS = 30 * 60 * 1000

export function buildMacroCacheKey(fundCode, portfolioFunds, lang) {
  const codes = (portfolioFunds || [])
    .map((f) => f.code)
    .filter(Boolean)
    .sort()
    .join(',')
  return `${lang}:${fundCode}:${codes}`
}

export function getCachedMacro(key) {
  try {
    const raw = sessionStorage.getItem(STORAGE_KEY)
    if (!raw) return null
    const store = JSON.parse(raw)
    const entry = store[key]
    if (!entry) return null
    if (Date.now() - entry.savedAt > TTL_MS) {
      delete store[key]
      sessionStorage.setItem(STORAGE_KEY, JSON.stringify(store))
      return null
    }
    return entry
  } catch {
    return null
  }
}

export function setCachedMacro(key, data) {
  try {
    const raw = sessionStorage.getItem(STORAGE_KEY)
    const store = raw ? JSON.parse(raw) : {}
    store[key] = { data, savedAt: Date.now() }
    sessionStorage.setItem(STORAGE_KEY, JSON.stringify(store))
  } catch {
    /* ignore quota errors */
  }
}

export function isMacroStale(intel, maxAgeMs = TTL_MS) {
  if (!intel?.updated_at) return true
  const ts = Date.parse(intel.updated_at)
  if (Number.isNaN(ts)) return true
  return Date.now() - ts > maxAgeMs
}
