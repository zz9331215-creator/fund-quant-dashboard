const STORAGE_KEY = 'fq-recent-funds-v1'
const MAX_RECENT = 8

export function getRecentFunds() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    if (!raw) return []
    const data = JSON.parse(raw)
    return Array.isArray(data) ? data : []
  } catch {
    return []
  }
}

export function pushRecentFund(code, name) {
  if (!code) return
  const normalized = String(code).trim()
  const list = getRecentFunds().filter((f) => f.code !== normalized)
  list.unshift({ code: normalized, name: name || normalized, ts: Date.now() })
  localStorage.setItem(STORAGE_KEY, JSON.stringify(list.slice(0, MAX_RECENT)))
}

export function removeRecentFund(code) {
  const list = getRecentFunds().filter((f) => f.code !== code)
  localStorage.setItem(STORAGE_KEY, JSON.stringify(list))
}
