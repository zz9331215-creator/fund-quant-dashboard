<template>
  <section class="macro-intel card">
    <div class="intel-head">
      <div>
        <h4>{{ t('app.macroIntelTitle') }}</h4>
        <p v-if="intel?.updated_at" class="updated">
          {{ t('app.macroUpdated', { time: formatTime(intel.updated_at) }) }}
          <span v-if="intel.source_status === 'offline'" class="source-offline"> · {{ t('app.macroSourceOffline') }}</span>
          <span v-else class="source-live"> · {{ t('app.macroSourceLive') }}</span>
        </p>
        <p v-else-if="loading" class="updated">{{ loadingHint }}</p>
      </div>
      <div class="head-actions">
        <button type="button" class="btn-ghost" :disabled="loading" @click="refresh(true)">
          {{ t('app.macroRefresh') }}
        </button>
        <span v-if="intel?.outlook?.bias" class="bias-badge" :class="intel.outlook.bias">{{ biasLabel }}</span>
      </div>
    </div>

    <div v-if="loading && !intel" class="loading-box">
      <div class="sk-line"></div>
      <div class="sk-line short"></div>
      <div class="sk-line"></div>
      <p v-if="loadingSlow" class="slow-hint">{{ t('app.macroLoadingSlow') }}</p>
    </div>

    <template v-else-if="intel">
      <div class="outlook-box">
        <p class="outlook-summary">{{ intel.outlook?.summary }}</p>
        <ul v-if="intel.outlook?.drivers?.length" class="drivers">
          <li v-for="(d, i) in intel.outlook.drivers" :key="i">{{ d }}</li>
        </ul>
        <p class="horizon">{{ intel.outlook?.horizon }}</p>
      </div>

      <div v-if="intel.fund_notes?.length" class="block">
        <h5>{{ t('app.macroFundFocus') }}</h5>
        <ul class="note-list">
          <li v-for="(n, i) in intel.fund_notes" :key="i">{{ n }}</li>
        </ul>
      </div>

      <div v-if="intel.upcoming_watch?.length" class="block">
        <h5>{{ t('app.macroUpcoming') }}</h5>
        <div class="event-list">
          <article v-for="(ev, i) in intel.upcoming_watch" :key="i" class="event-card">
            <div class="event-top">
              <span class="region-tag" :class="ev.region">{{ regionLabel(ev.region) }}</span>
              <span class="event-date">{{ ev.date }}</span>
              <span v-if="ev.scheduled" class="sched-tag">{{ t('app.macroScheduledTag') }}</span>
              <span v-if="ev.importance === 'high'" class="imp-high">{{ t('app.macroHighImp') }}</span>
            </div>
            <p class="event-title">{{ ev.title }}</p>
            <p class="event-why">{{ ev.why_watch }}</p>
            <p v-if="ev.forecast != null" class="event-nums">
              {{ t('app.macroForecast') }} {{ ev.forecast }}
              <template v-if="ev.previous != null"> · {{ t('app.macroPrevious') }} {{ ev.previous }}</template>
            </p>
          </article>
        </div>
      </div>

      <div v-if="intel.recent_releases?.length" class="block">
        <h5>{{ t('app.macroRecent') }}</h5>
        <div class="release-table-wrap">
          <table class="release-table">
            <thead>
              <tr>
                <th>{{ t('app.macroColEvent') }}</th>
                <th>{{ t('app.macroColDate') }}</th>
                <th>{{ t('app.macroColActual') }}</th>
                <th>{{ t('app.macroColImpact') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(row, i) in intel.recent_releases" :key="i">
                <td>
                  <span class="region-tag sm" :class="row.region">{{ regionLabel(row.region) }}</span>
                  {{ shortTitle(row.title) }}
                </td>
                <td class="mono">{{ row.date }}</td>
                <td class="mono">{{ formatActual(row) }}</td>
                <td>{{ row.impact }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <div v-if="intel.holdings_watch?.length" class="block">
        <h5>{{ t('app.macroHoldingsWatch') }}</h5>
        <ul class="holdings-watch">
          <li v-for="(h, i) in intel.holdings_watch" :key="i">
            <span class="mono">{{ h.stock_code }}</span>
            <span>{{ h.stock_name }}</span>
            <span v-if="h.report_date" class="report-date">{{ t('app.macroReportDate', { date: h.report_date }) }}</span>
            <span class="reason">{{ h.reason }}</span>
          </li>
        </ul>
      </div>

      <div v-if="intel.headlines?.length" class="block">
        <h5>{{ t('app.macroHeadlines') }}</h5>
        <ul class="headlines">
          <li v-for="(h, i) in intel.headlines" :key="i">
            <span class="region-tag sm" :class="h.region">{{ regionLabel(h.region) }}</span>
            <a v-if="h.url" :href="h.url" target="_blank" rel="noopener">{{ h.title }}</a>
            <span v-else>{{ h.title }}</span>
            <p class="headline-rel">{{ h.fund_relevance }}</p>
          </li>
        </ul>
      </div>

      <p class="disclaimer">{{ t('app.macroDisclaimer') }}</p>
    </template>

    <p v-else-if="error" class="error-text">
      {{ error }}
      <button type="button" class="btn-link" @click="refresh(false)">{{ t('app.macroRefresh') }}</button>
    </p>
  </section>
</template>

<script setup>
import { computed, onUnmounted, ref, watch } from 'vue'
import { getMacroIntel } from '../api'
import { useI18n } from '../i18n'
import { formatApiError } from '../utils/apiError'
import {
  buildMacroCacheKey,
  getCachedMacro,
  isMacroStale,
  setCachedMacro,
} from '../utils/macroCache'

const props = defineProps({
  fundCode: { type: String, default: '' },
  initialIntel: { type: Object, default: null },
  portfolioFunds: { type: Array, default: () => [] },
})

const { t, locale } = useI18n()

const intel = ref(props.initialIntel && Object.keys(props.initialIntel).length ? props.initialIntel : null)
const loading = ref(false)
const loadingSlow = ref(false)
const error = ref('')
let slowTimer = null

const loadingHint = computed(() => (
  loadingSlow.value ? t('app.macroLoadingSlow') : t('app.macroLoading')
))

function startSlowTimer() {
  clearSlowTimer()
  loadingSlow.value = false
  slowTimer = setTimeout(() => {
    loadingSlow.value = true
  }, 8000)
}

function clearSlowTimer() {
  if (slowTimer) {
    clearTimeout(slowTimer)
    slowTimer = null
  }
  loadingSlow.value = false
}

onUnmounted(clearSlowTimer)

const cacheKey = computed(() => buildMacroCacheKey(
  props.fundCode?.trim(),
  props.portfolioFunds,
  locale.value === 'en' ? 'en' : 'zh',
))

const biasLabel = computed(() => {
  const b = intel.value?.outlook?.bias
  if (b === 'positive') return t('app.macroBiasPositive')
  if (b === 'cautious') return t('app.macroBiasCautious')
  return t('app.macroBiasNeutral')
})

async function refresh(force = false) {
  const code = props.fundCode?.trim()
  if (!code) {
    intel.value = null
    return
  }

  if (!force) {
    const cached = getCachedMacro(cacheKey.value)
    if (cached?.data) {
      intel.value = cached.data
      if (!isMacroStale(cached.data)) return
    } else if (intel.value && !isMacroStale(intel.value)) {
      return
    }
  }

  loading.value = true
  error.value = ''
  startSlowTimer()
  try {
    const { data } = await getMacroIntel(code, props.portfolioFunds, force)
    intel.value = data
    setCachedMacro(cacheKey.value, data)
  } catch (err) {
    error.value = formatApiError(err, t('app.macroLoadFailed'))
    if (!intel.value) intel.value = null
  } finally {
    loading.value = false
    clearSlowTimer()
  }
}

watch(
  () => [props.fundCode, props.portfolioFunds, props.initialIntel],
  () => {
    if (props.initialIntel && Object.keys(props.initialIntel).length) {
      intel.value = props.initialIntel
    }
    refresh(false)
  },
  { immediate: true, deep: true },
)

watch(locale, () => refresh(false))

function regionLabel(region) {
  if (region === 'us') return t('app.macroRegionUs')
  if (region === 'cn') return t('app.macroRegionCn')
  return region
}

function formatTime(iso) {
  if (!iso) return '--'
  try {
    return new Date(iso).toLocaleString()
  } catch {
    return iso.slice(0, 16).replace('T', ' ')
  }
}

function shortTitle(title) {
  if (!title) return ''
  return title.length > 18 ? `${title.slice(0, 18)}…` : title
}

function formatActual(row) {
  const parts = []
  if (row.actual != null) parts.push(row.actual)
  if (row.forecast != null) parts.push(`/${row.forecast}`)
  return parts.join('') || '—'
}
</script>

<style scoped>
.macro-intel { margin-bottom: 20px; }

.intel-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
  margin-bottom: 12px;
}

.intel-head h4 { font-size: 16px; margin-bottom: 4px; }

.head-actions { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }

.btn-ghost {
  font-size: 11px;
  padding: 4px 10px;
  border-radius: 6px;
  border: 1px solid var(--border);
  background: var(--bg-elevated);
  color: var(--text-secondary);
  cursor: pointer;
}

.btn-ghost:hover:not(:disabled) { color: var(--green); border-color: rgba(34, 197, 94, 0.4); }
.btn-ghost:disabled { opacity: 0.5; cursor: not-allowed; }

.updated { font-size: 11px; color: var(--text-secondary); }
.source-offline { color: var(--gold); }
.source-live { color: var(--green); }

.bias-badge {
  font-size: 12px;
  padding: 4px 12px;
  border-radius: 999px;
  border: 1px solid var(--border);
  white-space: nowrap;
}

.bias-badge.positive { color: var(--green); border-color: rgba(34, 197, 94, 0.4); background: var(--green-dim); }
.bias-badge.neutral { color: var(--text-secondary); }
.bias-badge.cautious { color: var(--gold); border-color: rgba(245, 158, 11, 0.4); background: var(--gold-dim); }

.loading-box { padding: 8px 0 16px; }
.sk-line {
  height: 12px;
  border-radius: 6px;
  margin-bottom: 8px;
  background: linear-gradient(90deg, var(--bg-elevated) 25%, var(--border) 50%, var(--bg-elevated) 75%);
  background-size: 200% 100%;
  animation: shimmer 1.4s infinite;
}
.sk-line.short { width: 60%; }

.slow-hint {
  font-size: 12px;
  color: var(--gold);
  margin-top: 10px;
  line-height: 1.5;
}

@keyframes shimmer {
  0% { background-position: 200% 0; }
  100% { background-position: -200% 0; }
}

.outlook-box {
  background: var(--bg-elevated);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 14px;
  margin-bottom: 16px;
}

.outlook-summary { font-size: 14px; line-height: 1.6; margin-bottom: 8px; }

.drivers { margin: 0 0 8px 18px; font-size: 12px; color: var(--text-secondary); }
.drivers li { margin: 4px 0; }

.horizon { font-size: 11px; color: var(--gold); }

.block { margin-bottom: 16px; }
.block h5 { font-size: 13px; margin-bottom: 8px; }

.note-list, .headlines, .holdings-watch {
  margin: 0;
  padding-left: 18px;
  font-size: 13px;
  line-height: 1.5;
}

.note-list li, .headlines li, .holdings-watch li { margin: 6px 0; }

.event-list { display: flex; flex-direction: column; gap: 8px; }

.event-card {
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 10px 12px;
  background: var(--bg-elevated);
}

.event-top { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; margin-bottom: 6px; }

.region-tag {
  font-size: 10px;
  padding: 2px 6px;
  border-radius: 4px;
  font-weight: 600;
}

.region-tag.us { background: rgba(59, 130, 246, 0.15); color: #60a5fa; }
.region-tag.cn { background: rgba(239, 68, 68, 0.12); color: var(--red); }
.region-tag.sm { font-size: 9px; margin-right: 4px; }

.event-date, .event-nums { font-size: 11px; color: var(--text-secondary); font-family: var(--font-mono); }

.sched-tag { font-size: 10px; color: var(--text-secondary); }

.imp-high { font-size: 10px; color: var(--red); }

.event-title { font-size: 13px; font-weight: 600; margin-bottom: 4px; }
.event-why { font-size: 12px; color: var(--text-secondary); line-height: 1.4; }

.release-table-wrap { overflow-x: auto; }

.release-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 12px;
}

.release-table th, .release-table td {
  padding: 8px;
  border-bottom: 1px solid var(--border);
  text-align: left;
  vertical-align: top;
}

.release-table th { color: var(--text-secondary); font-weight: 500; }

.mono { font-family: var(--font-mono); }

.headlines a { color: var(--green); text-decoration: none; }
.headlines a:hover { text-decoration: underline; }

.headline-rel { font-size: 11px; color: var(--text-secondary); margin-top: 2px; }

.holdings-watch .reason { display: block; font-size: 11px; color: var(--text-secondary); margin-top: 2px; }
.report-date { font-size: 11px; color: var(--gold); margin-left: 6px; }

.disclaimer {
  font-size: 11px;
  color: var(--text-secondary);
  margin-top: 8px;
  line-height: 1.4;
}

.error-text { font-size: 13px; color: var(--red); }
.btn-link {
  margin-left: 8px;
  background: none;
  border: none;
  color: var(--green);
  cursor: pointer;
  font-size: 12px;
}
</style>
