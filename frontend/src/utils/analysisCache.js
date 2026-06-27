const STORAGE_KEY = 'fq-analysis-cache-v1'
const MAX_ENTRIES = 20
const TTL_MS = 30 * 60 * 1000

function holdingsFingerprint(holdings) {
  return (holdings || [])
    .map((f) => `${f.code}:${f.market_value ?? ''}:${f.daily_pnl ?? ''}:${f.holding_pnl ?? ''}`)
    .sort()
    .join('|')
}

export function buildAnalysisCacheKey(fundCode, portfolioCodes, holdings, lang) {
  const portfolio = [...(portfolioCodes || [])].sort().join(',')
  const hold = holdingsFingerprint(holdings)
  return `${lang}:${fundCode}:${portfolio}:${hold}`
}

export function getCachedAnalysis(key) {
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

export function setCachedAnalysis(key, data) {
  try {
    const raw = sessionStorage.getItem(STORAGE_KEY)
    const store = raw ? JSON.parse(raw) : {}
    store[key] = { data, savedAt: Date.now() }
    const keys = Object.keys(store)
    if (keys.length > MAX_ENTRIES) {
      keys
        .sort((a, b) => (store[a].savedAt || 0) - (store[b].savedAt || 0))
        .slice(0, keys.length - MAX_ENTRIES)
        .forEach((k) => delete store[k])
    }
    sessionStorage.setItem(STORAGE_KEY, JSON.stringify(store))
  } catch {
    /* ignore quota errors */
  }
}

export function clearAnalysisCache() {
  sessionStorage.removeItem(STORAGE_KEY)
}
