const STORAGE_KEY = 'fq-macro-alert-prefs-v1'

const DEFAULTS = {
  desktopEnabled: false,
  alertDays: 1,
  email: '',
  dailyEmailEnabled: false,
  lastAlertCheck: 0,
  notifiedKeys: [],
}

function sanitizePrefs(prefs) {
  const days = Number(prefs.alertDays)
  return {
    ...prefs,
    alertDays: Number.isFinite(days) && days >= 1 ? Math.min(14, Math.round(days)) : 1,
  }
}

export function loadAlertPrefs() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    if (!raw) return { ...DEFAULTS }
    return sanitizePrefs({ ...DEFAULTS, ...JSON.parse(raw) })
  } catch {
    return { ...DEFAULTS }
  }
}

export function saveAlertPrefs(prefs) {
  localStorage.setItem(STORAGE_KEY, JSON.stringify({ ...loadAlertPrefs(), ...prefs }))
}

export function markAlertNotified(key) {
  const prefs = loadAlertPrefs()
  const keys = [...new Set([...(prefs.notifiedKeys || []), key])].slice(-100)
  saveAlertPrefs({ notifiedKeys: keys, lastAlertCheck: Date.now() })
}

export function wasAlertNotified(key) {
  return (loadAlertPrefs().notifiedKeys || []).includes(key)
}

export function clearNotifiedAlerts() {
  saveAlertPrefs({ notifiedKeys: [] })
}
