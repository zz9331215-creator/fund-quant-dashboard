const STORAGE_KEY = 'fq-holdings-v1'

export function loadHoldingsFromStorage() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    if (!raw) return null
    const data = JSON.parse(raw)
    return Array.isArray(data?.funds) ? data.funds : null
  } catch {
    return null
  }
}

export function saveHoldingsToStorage(funds) {
  localStorage.setItem(STORAGE_KEY, JSON.stringify({ funds, savedAt: Date.now() }))
}

export function clearHoldingsStorage() {
  localStorage.removeItem(STORAGE_KEY)
}

export function emptyFundRow() {
  return {
    code: '',
    name: '',
    category: 'qdii',
    market_value: null,
    daily_pnl: null,
    holding_pnl: null,
    holding_pnl_pct: null,
    cumulative_pnl: null,
  }
}

export function normalizeFund(raw) {
  const num = (v) => {
    if (v === '' || v == null) return null
    const n = Number(v)
    return Number.isFinite(n) ? Math.round(n * 100) / 100 : null
  }
  return {
    code: String(raw.code || '').trim(),
    name: String(raw.name || '').trim(),
    category: String(raw.category || '').trim(),
    market_value: num(raw.market_value),
    daily_pnl: num(raw.daily_pnl),
    holding_pnl: num(raw.holding_pnl),
    holding_pnl_pct: num(raw.holding_pnl_pct),
    cumulative_pnl: num(raw.cumulative_pnl),
    daily_source: raw.daily_source || 'nav',
    synced_at: raw.synced_at || null,
    nav_daily_pct: num(raw.nav_daily_pct),
    daily_refreshed_at: raw.daily_refreshed_at || null,
  }
}
