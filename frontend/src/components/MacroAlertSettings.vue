<template>
  <section class="alert-settings card">
    <div class="settings-head">
      <h4>{{ t('app.alertSettingsTitle') }}</h4>
      <p class="hint">{{ t('app.alertSettingsHint') }}</p>
    </div>

    <div class="setting-row">
      <label class="toggle-label">
        <input v-model="desktopEnabled" type="checkbox" @change="onDesktopToggle" />
        {{ t('app.alertDesktop') }}
      </label>
      <span v-if="permission === 'granted'" class="status-ok">{{ t('app.alertPermGranted') }}</span>
      <span v-else-if="permission === 'denied'" class="status-warn">{{ t('app.alertPermDenied') }}</span>
      <button v-else type="button" class="btn-sm" @click="enableDesktop">{{ t('app.alertEnableNotify') }}</button>
    </div>

    <div class="setting-row">
      <label>{{ t('app.alertDaysBefore') }}</label>
      <select v-model.number="alertDays" @change="savePrefs">
        <option :value="1">{{ t('app.alertDay1') }}</option>
        <option :value="2">{{ t('app.alertDay2') }}</option>
        <option :value="3">{{ t('app.alertDay3') }}</option>
      </select>
      <button type="button" class="btn-sm" :disabled="checking" @click="checkNow">
        {{ checking ? t('app.alertChecking') : t('app.alertCheckNow') }}
      </button>
    </div>

    <ul v-if="alerts.length" class="alert-preview">
      <li v-for="(a, i) in alerts" :key="i">
        <span class="alert-type" :class="a.alert_type">{{ a.alert_type.toUpperCase() }}</span>
        <span>{{ a.date }}</span>
        <span>{{ a.title }}</span>
      </li>
    </ul>
    <p v-else-if="checkedOnce && alertError" class="empty-alerts err">{{ alertError }}</p>
    <p v-else-if="checkedOnce" class="empty-alerts">{{ t('app.alertNone') }}</p>

    <div class="email-block">
      <h5>{{ t('app.alertEmailTitle') }}</h5>
      <p class="hint">
        {{ smtpReady ? t('app.alertSmtpReady') : t('app.alertEmailHint') }}
      </p>
      <div class="email-row">
        <input v-model="email" type="email" :placeholder="t('app.alertEmailPlaceholder')" />
        <button type="button" class="btn-sm" :disabled="sending || !email" @click="sendDigest">
          {{ sending ? t('app.alertSending') : t('app.alertSendDigest') }}
        </button>
      </div>
      <p v-if="emailMsg" class="email-msg" :class="emailOk ? 'ok' : 'err'">{{ emailMsg }}</p>
    </div>
  </section>
</template>

<script setup>
import { ref, watch } from 'vue'
import { getMacroAlerts, getMacroEmailStatus, sendMacroDigestEmail } from '../api'
import { useMacroAlerts } from '../composables/useMacroAlerts'
import { useI18n } from '../i18n'
import { formatApiError } from '../utils/apiError'

const props = defineProps({
  fundCode: { type: String, default: '008282' },
  portfolioFunds: { type: Array, default: () => [] },
})

const { t } = useI18n()

const desktopEnabled = ref(false)
const alertDays = ref(1)
const email = ref('')
const checking = ref(false)
const checkedOnce = ref(false)
const sending = ref(false)
const emailMsg = ref('')
const emailOk = ref(false)
const smtpReady = ref(false)
const alertError = ref('')

const {
  alerts,
  permission,
  prefs,
  requestPermission,
  pollAlerts,
  saveAlertPrefs,
} = useMacroAlerts(
  () => props.fundCode,
  () => props.portfolioFunds,
)

watch(prefs, (p) => {
  desktopEnabled.value = p.desktopEnabled
  alertDays.value = Math.max(1, p.alertDays || 1)
  email.value = p.email || ''
}, { immediate: true, deep: true })

watch(() => props.fundCode, loadSmtpStatus, { immediate: true })

async function loadSmtpStatus() {
  try {
    const { data } = await getMacroEmailStatus()
    smtpReady.value = Boolean(data.smtp_configured)
  } catch {
    smtpReady.value = false
  }
}

function savePrefs() {
  saveAlertPrefs({
    desktopEnabled: desktopEnabled.value,
    alertDays: alertDays.value,
    email: email.value,
  })
}

async function onDesktopToggle() {
  if (desktopEnabled.value && permission.value !== 'granted') {
    const ok = await requestPermission()
    if (!ok) {
      desktopEnabled.value = false
    }
  }
  savePrefs()
  if (desktopEnabled.value) await pollAlerts(true)
}

async function enableDesktop() {
  const ok = await requestPermission()
  if (ok) {
    desktopEnabled.value = true
    savePrefs()
    await pollAlerts(true)
  }
}

async function checkNow() {
  checking.value = true
  checkedOnce.value = true
  alertError.value = ''
  try {
    const days = Math.max(1, alertDays.value || 1)
    const { data } = await getMacroAlerts(days)
    alerts.value = data.alerts || []
    if (desktopEnabled.value && permission.value === 'granted') {
      for (const a of alerts.value) {
        if (typeof Notification !== 'undefined') {
          new Notification(a.title, { body: a.body, tag: `${a.alert_type}:${a.date}` })
        }
      }
    }
  } catch (err) {
    alerts.value = []
    alertError.value = formatApiError(err, t('app.alertCheckFailed'))
  } finally {
    checking.value = false
  }
}

async function sendDigest() {
  sending.value = true
  emailMsg.value = ''
  try {
    await sendMacroDigestEmail(email.value, props.fundCode, props.portfolioFunds)
    emailOk.value = true
    emailMsg.value = t('app.alertEmailSent')
    saveAlertPrefs({ email: email.value })
  } catch (err) {
    emailOk.value = false
    emailMsg.value = formatApiError(err, t('app.alertEmailFailed'))
  } finally {
    sending.value = false
  }
}
</script>

<style scoped>
.alert-settings { margin-bottom: 20px; }
.settings-head h4 { font-size: 15px; margin-bottom: 4px; }
.hint { font-size: 11px; color: var(--text-secondary); margin-bottom: 12px; line-height: 1.4; }

.setting-row {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
  margin-bottom: 12px;
  font-size: 13px;
}

.toggle-label { display: flex; align-items: center; gap: 8px; cursor: pointer; }

select, input[type="email"] {
  padding: 6px 10px;
  border-radius: 6px;
  border: 1px solid var(--border);
  background: var(--bg-elevated);
  color: inherit;
  font-size: 12px;
}

.btn-sm {
  font-size: 11px;
  padding: 5px 10px;
  border-radius: 6px;
  border: 1px solid var(--border);
  background: var(--bg-elevated);
  cursor: pointer;
}

.btn-sm:hover:not(:disabled) { border-color: rgba(34, 197, 94, 0.4); color: var(--green); }
.btn-sm:disabled { opacity: 0.5; cursor: not-allowed; }

.status-ok { font-size: 11px; color: var(--green); }
.status-warn { font-size: 11px; color: var(--gold); }

.alert-preview {
  margin: 0 0 14px;
  padding-left: 18px;
  font-size: 12px;
  line-height: 1.6;
}

.alert-type {
  font-size: 9px;
  font-weight: 700;
  padding: 2px 5px;
  border-radius: 4px;
  margin-right: 6px;
}

.alert-type.fomc { background: rgba(59, 130, 246, 0.15); color: #60a5fa; }
.alert-type.nfp { background: rgba(245, 158, 11, 0.15); color: var(--gold); }
.alert-type.mag7 { background: rgba(168, 85, 247, 0.15); color: #c084fc; }

.empty-alerts { font-size: 12px; color: var(--text-secondary); margin-bottom: 12px; }
.empty-alerts.err { color: var(--red); }

.email-block { border-top: 1px solid var(--border); padding-top: 12px; }
.email-block h5 { font-size: 13px; margin-bottom: 4px; }

.email-row { display: flex; gap: 8px; flex-wrap: wrap; margin-top: 8px; }
.email-row input { flex: 1; min-width: 180px; }

.email-msg { font-size: 12px; margin-top: 8px; }
.email-msg.ok { color: var(--green); }
.email-msg.err { color: var(--red); }
</style>
