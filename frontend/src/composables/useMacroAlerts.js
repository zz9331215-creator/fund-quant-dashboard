import { onMounted, onUnmounted, ref, watch } from 'vue'
import { getMacroAlerts } from '../api'
import { loadAlertPrefs, markAlertNotified, saveAlertPrefs, wasAlertNotified } from '../utils/alertPrefs'

export function useMacroAlerts(fundCodeRef, portfolioFundsRef) {
  const alerts = ref([])
  const permission = ref(typeof Notification !== 'undefined' ? Notification.permission : 'denied')
  const prefs = ref(loadAlertPrefs())
  let timer = null

  async function requestPermission() {
    if (typeof Notification === 'undefined') return false
    const result = await Notification.requestPermission()
    permission.value = result
    return result === 'granted'
  }

  function showDesktopNotification(alert) {
    if (typeof Notification === 'undefined' || Notification.permission !== 'granted') return
    const key = `${alert.alert_type}:${alert.date}:${alert.title}`
    if (wasAlertNotified(key)) return
    const n = new Notification(alert.title, {
      body: alert.body,
      tag: key,
      requireInteraction: false,
    })
    n.onclick = () => {
      window.focus()
      n.close()
    }
    markAlertNotified(key)
  }

  async function pollAlerts(force = false) {
    prefs.value = loadAlertPrefs()
    if (!prefs.value.desktopEnabled && !force) return
    try {
      const days = Math.max(1, Number(prefs.value.alertDays) || 1)
      const { data } = await getMacroAlerts(days)
      alerts.value = data.alerts || []
      if (prefs.value.desktopEnabled && Notification.permission === 'granted') {
        for (const alert of alerts.value) {
          showDesktopNotification(alert)
        }
      }
      saveAlertPrefs({ lastAlertCheck: Date.now() })
    } catch {
      /* backend offline */
    }
  }

  function startPolling() {
    pollAlerts()
    timer = setInterval(pollAlerts, 60 * 60 * 1000)
  }

  function stopPolling() {
    if (timer) clearInterval(timer)
  }

  onMounted(() => {
    if (prefs.value.desktopEnabled) startPolling()
  })

  onUnmounted(stopPolling)

  watch(
    () => prefs.value.desktopEnabled,
    (enabled) => {
      stopPolling()
      if (enabled) startPolling()
    },
  )

  watch(
    () => [typeof fundCodeRef === 'function' ? fundCodeRef() : fundCodeRef?.value, typeof portfolioFundsRef === 'function' ? portfolioFundsRef() : portfolioFundsRef?.value],
    () => pollAlerts(),
  )

  return {
    alerts,
    permission,
    prefs,
    requestPermission,
    pollAlerts,
    saveAlertPrefs: (patch) => {
      saveAlertPrefs(patch)
      prefs.value = loadAlertPrefs()
    },
  }
}
