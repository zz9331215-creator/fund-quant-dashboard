<template>
  <div class="app">
    <header class="header">
      <div class="header-top">
        <div class="brand">
          <span class="logo">FQ</span>
          <div>
            <h1>{{ t('app.title') }}</h1>
            <p>{{ t('app.subtitle') }}</p>
          </div>
        </div>
        <div class="header-actions">
          <div class="lang-switch">
            <button
              type="button"
              :class="{ active: locale === 'zh' }"
              @click="setLocale('zh')"
            >{{ t('app.langZh') }}</button>
            <button
              type="button"
              :class="{ active: locale === 'en' }"
              @click="setLocale('en')"
            >EN</button>
          </div>
          <form class="search-form" @submit.prevent="handleAnalyze">
            <input
              v-model="fundCode"
              :placeholder="t('app.fundPlaceholder')"
              maxlength="6"
            />
            <input
              v-model="portfolioInput"
              :placeholder="t('app.portfolioPlaceholder')"
              class="portfolio-input"
            />
            <button type="submit" :disabled="loading">
              {{ loading ? t('app.analyzing') : t('app.analyze') }}
            </button>
          </form>
        </div>
      </div>
      <div class="type-notice">{{ t('app.fundTypeNotice') }}</div>
      <div v-if="macroBanner.length" class="macro-banner">
        <span class="banner-label">{{ t('app.monitoring') }}</span>
        <span v-for="(item, i) in macroBanner" :key="i" class="banner-item">{{ item }}</span>
      </div>
    </header>

    <section class="card portfolio-panel">
      <div class="portfolio-head">
        <div>
          <h3>{{ t('app.alipayTitle') }}</h3>
          <p v-if="portfolioFunds.length" class="portfolio-meta">
            {{ t('app.portfolioCount', { count: portfolioFunds.length }) }}
            · {{ t('app.selectFundHint') }}
            <span v-if="portfolioSummary.totalValue"> · {{ t('app.portfolioTotal', { value: formatMoney(portfolioSummary.totalValue) }) }}</span>
          </p>
        </div>
        <div class="portfolio-actions">
          <button type="button" class="load-btn primary" @click="openImportPanel">
            {{ t('app.importAlipayBtn') }}
          </button>
          <button type="button" class="load-btn" @click="toggleEditForm">
            {{ showEditForm ? t('app.hideEditor') : t('app.editHoldings') }}
          </button>
          <button type="button" class="load-btn secondary" @click="loadHoldings">
            {{ t('app.loadAlipay') }}
          </button>
        </div>
      </div>
      <p v-if="portfolioFunds.length" class="portfolio-summary">
        {{ t('app.portfolioDaily', { value: formatSignedMoney(portfolioSummary.dailyPnl) }) }}
        · {{ t('app.portfolioHolding', { value: formatSignedMoney(portfolioSummary.holdingPnl) }) }}
        <span v-if="refreshingDaily" class="sync-status"> · {{ t('app.refreshingDaily') }}</span>
        <span v-else-if="holdingsStatus.text" class="sync-status"> · {{ holdingsStatus.text }}</span>
      </p>
      <div v-if="showEditForm" class="holdings-editor">
        <p class="editor-hint">{{ t('app.editorHint') }}</p>
        <div class="import-block">
          <label class="import-label">{{ t('app.importAlipayTitle') }}</label>
          <textarea
            v-model="importText"
            class="import-textarea"
            :placeholder="t('app.importAlipayPlaceholder')"
            rows="4"
          />
          <div class="import-actions">
            <button type="button" class="load-btn primary" :disabled="refreshingDaily" @click="importAlipayData">
              {{ t('app.importAlipayBtn') }}
            </button>
            <button type="button" class="load-btn secondary" :disabled="refreshingDaily" @click="autoRefreshDaily(false)">
              {{ t('app.refreshDailyBtn') }}
            </button>
            <button type="button" class="load-btn secondary" :disabled="refreshingDaily" @click="autoRefreshDaily(true)">
              {{ t('app.forceRefreshDailyBtn') }}
            </button>
          </div>
          <p class="import-hint">{{ t('app.importAlipayHint') }}</p>
        </div>
        <div class="editor-scroll">
          <table class="holdings-table">
            <thead>
              <tr>
                <th>{{ t('app.colCode') }}</th>
                <th>{{ t('app.colName') }}</th>
                <th>{{ t('app.colCategory') }}</th>
                <th>{{ t('app.colMarketValue') }}</th>
                <th>{{ t('app.colDailyPnl') }}</th>
                <th>{{ t('app.colHoldingPnl') }}</th>
                <th>{{ t('app.colHoldingPct') }}</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(row, idx) in editRows" :key="idx">
                <td><input v-model="row.code" maxlength="6" class="cell-input code-input" /></td>
                <td><input v-model="row.name" class="cell-input name-input" /></td>
                <td>
                  <select v-model="row.category" class="cell-input">
                    <option v-for="c in categoryOptions" :key="c.value" :value="c.value">{{ c.label }}</option>
                  </select>
                </td>
                <td><input v-model.number="row.market_value" type="number" step="0.01" class="cell-input num-input" /></td>
                <td><input v-model.number="row.daily_pnl" type="number" step="0.01" class="cell-input num-input" /></td>
                <td><input v-model.number="row.holding_pnl" type="number" step="0.01" class="cell-input num-input" /></td>
                <td><input v-model.number="row.holding_pnl_pct" type="number" step="0.01" class="cell-input num-input" /></td>
                <td><button type="button" class="row-del" @click="removeEditRow(idx)">×</button></td>
              </tr>
            </tbody>
          </table>
        </div>
        <div class="editor-actions">
          <button type="button" class="load-btn" @click="addEditRow">{{ t('app.addFund') }}</button>
          <button type="button" class="load-btn primary" @click="saveHoldings">{{ t('app.saveHoldings') }}</button>
          <button type="button" class="load-btn secondary" @click="resetHoldings">{{ t('app.resetDefaults') }}</button>
        </div>
      </div>
      <div v-if="portfolioFunds.length" class="fund-chips">
        <button
          v-for="f in portfolioFunds"
          :key="f.code"
          type="button"
          class="fund-chip"
          :class="{ active: fundCode === f.code }"
          :title="f.name"
          @click="selectFund(f.code)"
        >
          <span class="chip-code">{{ f.code }}</span>
          <span class="chip-name">{{ f.name }}</span>
          <span v-if="f.daily_pnl != null" class="chip-pnl" :class="pnlClass(f.daily_pnl)">
            {{ t('app.chipDaily') }} {{ formatSignedMoney(f.daily_pnl) }}
          </span>
          <span v-if="f.holding_pnl != null" class="chip-hold" :class="pnlClass(f.holding_pnl)">
            {{ t('app.chipHolding') }} {{ formatSignedMoney(f.holding_pnl) }}
            <template v-if="f.holding_pnl_pct != null"> ({{ formatPct(f.holding_pnl_pct) }})</template>
          </span>
        </button>
      </div>
    </section>

    <div v-if="loading" class="loading-bar">
      <div class="loading-spinner"></div>
      <p>{{ t('app.analyzing') }}</p>
      <p class="loading-hint">{{ t('app.analyzingHint') }}</p>
    </div>

    <main v-if="result && !loading" class="main">
      <section class="fund-header card">
        <div>
          <h2>{{ result.fund_name }}</h2>
          <span class="fund-code">{{ result.fund_code }}</span>
        </div>
        <div class="alpha-score" :class="alphaClass">
          <span class="alpha-num">{{ result.alpha_score }}</span>
          <span class="alpha-label">{{ t('app.alphaScore') }}</span>
          <span class="alpha-level">{{ result.alpha_level }}</span>
        </div>
      </section>

      <section v-if="positionMetrics" class="position-metrics card">
        <div class="metric-card">
          <span class="metric-label">{{ t('app.dailyReturn') }}</span>
          <template v-if="positionMetrics.holding?.daily_pnl != null">
            <span class="metric-main" :class="pnlClass(positionMetrics.holding.daily_pnl)">
              {{ formatSignedMoney(positionMetrics.holding.daily_pnl) }}
            </span>
            <span class="metric-sub" :class="pnlClass(positionMetrics.daily_return_pct)">
              {{ formatPct(positionMetrics.daily_return_pct) }}
            </span>
          </template>
          <template v-else>
            <span class="metric-main" :class="pnlClass(positionMetrics.daily_return_pct)">
              {{ formatPct(positionMetrics.daily_return_pct) }}
            </span>
            <span class="metric-sub">{{ t('app.navOnlyHint') }}</span>
          </template>
          <span v-if="positionMetrics.nav_daily_return_pct != null && positionMetrics.holding?.has_user_data" class="metric-sub muted">
            {{ t('app.navCompare') }} {{ formatPct(positionMetrics.nav_daily_return_pct) }}
          </span>
        </div>
        <div class="metric-card">
          <span class="metric-label">{{ t('app.relatedSectors') }}</span>
          <div class="sector-tags">
            <span v-for="s in positionMetrics.sectors" :key="s.key" class="sector-tag">{{ s.label }}</span>
            <span v-if="!positionMetrics.sectors?.length" class="sector-tag muted">{{ positionMetrics.primary_sector }}</span>
          </div>
          <span v-if="positionMetrics.top_holdings?.length" class="metric-sub">
            {{ t('app.topHoldings') }}: {{ positionMetrics.top_holdings.join(' / ') }}
          </span>
        </div>
        <div class="metric-card">
          <span class="metric-label">{{ t('app.holdingReturn') }}</span>
          <template v-if="positionMetrics.holding?.has_user_data">
            <span class="metric-main" :class="pnlClass(positionMetrics.holding.holding_pnl)">
              {{ formatSignedMoney(positionMetrics.holding.holding_pnl) }}
            </span>
            <span v-if="positionMetrics.holding.holding_pnl_pct != null" class="metric-sub" :class="pnlClass(positionMetrics.holding.holding_pnl_pct)">
              {{ formatPct(positionMetrics.holding.holding_pnl_pct) }}
            </span>
            <span v-if="positionMetrics.holding.market_value != null" class="metric-sub">
              {{ t('app.marketValue') }} {{ formatMoney(positionMetrics.holding.market_value) }}
            </span>
          </template>
          <template v-else>
            <span class="metric-main muted">--</span>
            <span class="metric-sub">{{ t('app.holdingNoData') }}</span>
          </template>
        </div>
      </section>

      <div class="grid-2">
        <section class="left-panel">
          <ValuePyramid :cards="result.value_pyramid" />
        </section>

        <section class="right-panel">
          <div class="card gauges-panel">
            <h3 class="section-title">{{ t('app.tacticalTitle') }}</h3>
            <p class="section-sub">{{ t('app.tacticalSub') }}</p>
            <div class="gauges-grid">
              <GaugeChart
                :label="result.gauges.valuation.label"
                :value="result.gauges.valuation.value"
                unit="%"
                :level="result.gauges.valuation.level"
                :description="result.gauges.valuation.description"
              />
              <GaugeChart
                :label="result.gauges.sentiment.label"
                :value="result.gauges.sentiment.value"
                unit="C"
                :level="result.gauges.sentiment.level"
                :description="result.gauges.sentiment.description"
              />
              <GaugeChart
                :label="result.gauges.trend.label"
                :value="result.gauges.trend.value"
                :unit="result.gauges.trend.unit"
                :level="result.gauges.trend.level"
                :description="result.gauges.trend.description"
              />
            </div>
          </div>

          <div class="card scores-panel">
            <h4>{{ t('app.scoreBreakdown') }}</h4>
            <div class="score-bars">
              <div v-for="(val, key) in result.raw_scores" :key="key" class="score-row">
                <span class="score-name">{{ t(`scores.${key}`) }}</span>
                <div class="bar-track">
                  <div class="bar-fill" :style="{ width: val + '%' }"></div>
                </div>
                <span class="score-val">{{ val }}</span>
              </div>
            </div>
          </div>
        </section>
      </div>

      <ActionGuide :guide="result.action_guide" />

      <section v-if="result.portfolio_overlap?.warnings?.length" class="card warnings">
        <h4>{{ t('app.overlapWarn') }}</h4>
        <p v-if="result.portfolio_overlap?.truncated_note" class="warn-note">
          {{ result.portfolio_overlap.truncated_note }}
        </p>
        <p v-for="(w, i) in result.portfolio_overlap.warnings" :key="i" class="warn-text">{{ w }}</p>
      </section>

      <section class="card stress-section">
        <h4>{{ t('app.stressTitle') }}</h4>
        <div class="stress-controls">
          <select v-model="stressScenario" @change="runStress">
            <option v-for="s in scenarios" :key="s.key" :value="s.key">{{ s.label }}</option>
          </select>
          <button @click="runStress" :disabled="stressLoading">{{ t('app.rerunStress') }}</button>
        </div>
        <div v-if="stressResult" class="stress-result">
          <p class="stress-summary">
            {{ t('app.stressSummary', { scenario: stressResult.scenario_label }) }}
            <strong>{{ stressResult.portfolio_avg_loss_pct }}%</strong>
          </p>
          <div class="stress-table">
            <div v-for="f in stressResult.funds" :key="f.fund_code" class="stress-row">
              <span>{{ f.fund_name }}</span>
              <span class="loss">{{ f.simulated_loss_pct }}%</span>
              <span class="recovery">{{ t('app.recoveryDays', { days: f.estimated_recovery_days }) }}</span>
            </div>
          </div>
          <p class="disclaimer">{{ stressResult.disclaimer }}</p>
        </div>
      </section>
    </main>

    <div v-else-if="!loading" class="empty-state">
      <div class="empty-icon">[+]</div>
      <h2>{{ t('app.emptyTitle') }}</h2>
      <p>{{ t('app.emptySub') }}</p>
      <p class="empty-hint">{{ t('app.selectFundHint') }}</p>
    </div>

    <div v-if="error" class="error-toast">{{ error }}</div>
  </div>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import {
  analyzeFund,
  getPortfolioHoldings,
  getPortfolioPresets,
  getScenarios,
  refreshHoldingsDaily,
  runStressTest,
  syncAlipayHoldings,
} from './api'
import { useI18n } from './i18n'
import { formatSyncTime, parseAlipayPaste } from './utils/alipayImport'
import { emptyFundRow, loadHoldingsFromStorage, normalizeFund, saveHoldingsToStorage } from './utils/holdings'
import GaugeChart from './components/GaugeChart.vue'
import ValuePyramid from './components/ValuePyramid.vue'
import ActionGuide from './components/ActionGuide.vue'

const { locale, t, setLocale } = useI18n()

const fundCode = ref('008282')
const portfolioInput = ref('')
const loading = ref(false)
const stressLoading = ref(false)
const error = ref('')
const result = ref(null)
const scenarios = ref([])
const stressScenario = ref('liquidity_crush')
const stressResult = ref(null)

const portfolioFunds = ref([])
const showEditForm = ref(false)
const editRows = ref([])
const importText = ref('')
const refreshingDaily = ref(false)
const holdingsMeta = ref({})
let dailyRefreshTimer = null
const AUTO_REFRESH_MS = 5 * 60 * 1000

const categoryOptions = computed(() => [
  { value: 'chip', label: t('categories.chip') },
  { value: 'tech', label: t('categories.tech') },
  { value: 'qdii', label: t('categories.qdii') },
  { value: 'growth', label: t('categories.growth') },
  { value: 'theme', label: t('categories.theme') },
  { value: 'utility', label: t('categories.utility') },
  { value: 'commodity', label: t('categories.commodity') },
  { value: 'gold', label: t('categories.gold') },
  { value: 'medical', label: t('categories.medical') },
])

const macroBanner = computed(() => result.value?.macro_banner || [])
const positionMetrics = computed(() => result.value?.position_metrics || null)

const portfolioSummary = computed(() => {
  const funds = portfolioFunds.value
  if (!funds.length) return { totalValue: 0, dailyPnl: 0, holdingPnl: 0 }
  let totalValue = 0
  let dailyPnl = 0
  let holdingPnl = 0
  for (const f of funds) {
    if (f.market_value != null) totalValue += f.market_value
    if (f.daily_pnl != null) dailyPnl += f.daily_pnl
    if (f.holding_pnl != null) holdingPnl += f.holding_pnl
  }
  return { totalValue, dailyPnl, holdingPnl }
})

const holdingsStatus = computed(() => {
  const meta = holdingsMeta.value || {}
  if (meta.synced_at) {
    return { text: t('app.statusAlipay', { time: formatSyncTime(meta.synced_at, locale.value) }) }
  }
  if (meta.refreshed_at) {
    return { text: t('app.statusNav', { time: formatSyncTime(meta.refreshed_at, locale.value) }) }
  }
  const alipayCount = portfolioFunds.value.filter((f) => f.daily_source === 'alipay').length
  if (alipayCount) {
    return { text: t('app.statusAlipayPartial', { count: alipayCount }) }
  }
  return { text: '' }
})

function formatMoney(n) {
  if (n == null || Number.isNaN(Number(n))) return '--'
  return Number(n).toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

function formatSignedMoney(n) {
  if (n == null || Number.isNaN(Number(n))) return '--'
  const v = Number(n)
  const prefix = v > 0 ? '+' : ''
  return prefix + formatMoney(v)
}

function formatPct(n) {
  if (n == null || Number.isNaN(Number(n))) return '--'
  const v = Number(n)
  const prefix = v > 0 ? '+' : ''
  return `${prefix}${v.toFixed(2)}%`
}

function pnlClass(n) {
  if (n == null || Number(n) === 0) return 'neutral'
  return Number(n) > 0 ? 'up' : 'down'
}

function parsePortfolio() {
    if (portfolioFunds.value.length) {
    const others = portfolioFunds.value
      .map((f) => f.code)
      .filter((c) => c !== fundCode.value.trim())
    return others.slice(0, 4)
  }
  if (!portfolioInput.value.trim()) return []
  return portfolioInput.value.split(/[,?\s]+/).filter(Boolean)
}

function applyFunds(funds, meta = {}) {
  portfolioFunds.value = funds.map(normalizeFund).filter((f) => f.code)
  portfolioInput.value = portfolioFunds.value.map((f) => f.code).join(',')
  editRows.value = portfolioFunds.value.map((f) => ({ ...f }))
  if (meta && Object.keys(meta).length) {
    holdingsMeta.value = { ...holdingsMeta.value, ...meta }
  }
  saveHoldingsToStorage(portfolioFunds.value)
}

async function autoRefreshDaily(force = false) {
  if (!portfolioFunds.value.length || refreshingDaily.value) return
  refreshingDaily.value = true
  try {
    const { data } = await refreshHoldingsDaily(portfolioFunds.value, force)
    applyFunds(data.funds || [], {
      refreshed_at: data.refreshed_at,
      refreshed_count: data.refreshed_count,
    })
    if (result.value) await handleAnalyze()
  } catch {
    /* keep existing data */
  } finally {
    refreshingDaily.value = false
  }
}

async function importAlipayData() {
  const imported = parseAlipayPaste(importText.value, portfolioFunds.value)
  if (!imported.length) {
    error.value = t('app.errImportParse')
    return
  }
  refreshingDaily.value = true
  error.value = ''
  try {
    const { data } = await syncAlipayHoldings(portfolioFunds.value, imported)
    applyFunds(data.funds || [], { synced_at: data.synced_at })
    importText.value = ''
    showEditForm.value = true
    if (result.value) await handleAnalyze()
  } catch {
    error.value = t('app.errImportFailed')
  } finally {
    refreshingDaily.value = false
  }
}

async function loadHoldings() {
  try {
    const cached = loadHoldingsFromStorage()
    if (cached?.length) {
      applyFunds(cached)
    } else {
      try {
        const { data } = await getPortfolioHoldings()
        if (data.funds?.length) {
          applyFunds(data.funds)
        } else {
          const { data: presets } = await getPortfolioPresets()
          applyFunds(presets.funds || [])
        }
      } catch {
        const { data } = await getPortfolioPresets()
        applyFunds(data.funds || [])
      }
    }
    await autoRefreshDaily(false)
  } catch {
    error.value = t('app.errAnalyzeFailed')
  }
}

function toggleEditForm() {
  showEditForm.value = !showEditForm.value
  if (showEditForm.value && !editRows.value.length) {
    editRows.value = portfolioFunds.value.map((f) => ({ ...f }))
  }
}

function openImportPanel() {
  showEditForm.value = true
  if (!editRows.value.length) {
    editRows.value = portfolioFunds.value.map((f) => ({ ...f }))
  }
}

function addEditRow() {
  editRows.value.push(emptyFundRow())
}

function removeEditRow(idx) {
  editRows.value.splice(idx, 1)
}

async function saveHoldings() {
  const funds = editRows.value.map(normalizeFund).filter((f) => f.code)
  if (!funds.length) {
    error.value = t('app.errNoFunds')
    return
  }
  refreshingDaily.value = true
  try {
    const { data } = await syncAlipayHoldings(portfolioFunds.value, funds)
    applyFunds(data.funds || [], { synced_at: data.synced_at })
    showEditForm.value = false
    if (result.value) await handleAnalyze()
  } catch {
    applyFunds(funds, { synced_at: new Date().toISOString() })
    showEditForm.value = false
  } finally {
    refreshingDaily.value = false
  }
}

async function resetHoldings() {
  try {
    const { data } = await getPortfolioPresets()
    applyFunds(data.funds || [])
    await autoRefreshDaily(true)
  } catch {
    error.value = t('app.errAnalyzeFailed')
  }
}

function selectFund(code) {
  fundCode.value = code
  handleAnalyze()
}

const alphaClass = computed(() => {
  const s = result.value?.alpha_score || 0
  if (s >= 75) return 'strong-buy'
  if (s >= 60) return 'buy'
  if (s >= 45) return 'neutral'
  return 'caution'
})

async function loadScenarios() {
  try {
    const { data } = await getScenarios()
    scenarios.value = data.scenarios
  } catch {
    scenarios.value = [
      { key: 'liquidity_crush', label: t('stressFallback.liquidity_crush') },
      { key: 'us_drawdown_20', label: t('stressFallback.us_drawdown_20') },
      { key: 'chip_crash', label: t('stressFallback.chip_crash') },
    ]
  }
}

async function handleAnalyze() {
  if (!fundCode.value.trim()) {
    error.value = t('app.errCodeRequired')
    return
  }
  loading.value = true
  error.value = ''
  try {
    const { data } = await analyzeFund(fundCode.value.trim(), parsePortfolio(), portfolioFunds.value)
    result.value = data
    stressResult.value = data.stress_test
  } catch (e) {
    error.value = e.response?.data?.detail || e.message || t('app.errAnalyzeFailed')
  } finally {
    loading.value = false
  }
}


async function runStress() {
  if (!fundCode.value.trim()) return
  stressLoading.value = true
  try {
    const codes = [fundCode.value, ...parsePortfolio()]
    const { data } = await runStressTest(codes, stressScenario.value)
    stressResult.value = data
  } catch {
    error.value = t('app.errStressFailed')
  } finally {
    stressLoading.value = false
  }
}

watch(locale, async () => {
  await loadScenarios()
  if (result.value) {
    await handleAnalyze()
  }
})

onMounted(async () => {
  await loadScenarios()
  await loadHoldings()
  dailyRefreshTimer = setInterval(() => autoRefreshDaily(false), AUTO_REFRESH_MS)
})

onUnmounted(() => {
  if (dailyRefreshTimer) clearInterval(dailyRefreshTimer)
})
</script>

<style scoped>
.app {
  max-width: 1400px;
  margin: 0 auto;
  padding: 24px;
}

.header {
  margin-bottom: 24px;
}

.header-top {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: flex-start;
  gap: 20px;
  margin-bottom: 16px;
}

.brand {
  display: flex;
  align-items: center;
  gap: 14px;
}

.logo {
  font-size: 20px;
  font-weight: 700;
  font-family: var(--font-mono);
  color: var(--green);
  background: var(--green-dim);
  width: 48px;
  height: 48px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 10px;
  border: 1px solid var(--green);
}

.brand h1 {
  font-size: 22px;
  font-weight: 700;
}

.brand p {
  font-size: 13px;
  color: var(--text-secondary);
}

.header-actions {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 10px;
}

.lang-switch {
  display: flex;
  gap: 4px;
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 3px;
}

.lang-switch button {
  background: transparent;
  border: none;
  color: var(--text-secondary);
  padding: 6px 14px;
  border-radius: 6px;
  font-size: 13px;
  font-weight: 600;
}

.lang-switch button.active {
  background: var(--green);
  color: #000;
}

.search-form {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.search-form input {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 10px 14px;
  color: var(--text-primary);
  font-size: 14px;
  width: 180px;
}

.portfolio-input {
  width: 260px !important;
}

.search-form button {
  background: var(--green);
  color: #000;
  border: none;
  border-radius: 8px;
  padding: 10px 20px;
  font-weight: 600;
}

.search-form button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.macro-banner {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px;
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 10px 16px;
  font-size: 13px;
}

.banner-label {
  color: var(--gold);
  font-weight: 600;
}

.banner-item {
  color: var(--text-secondary);
}

.banner-item + .banner-item::before {
  content: '|';
  margin-right: 12px;
  color: var(--border);
}

.fund-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.fund-header h2 {
  font-size: 24px;
}

.fund-code {
  font-family: var(--font-mono);
  color: var(--text-secondary);
  font-size: 14px;
}

.alpha-score {
  text-align: center;
  padding: 12px 24px;
  border-radius: 12px;
  background: var(--bg-elevated);
}

.alpha-score.strong-buy { background: var(--green-dim); }
.alpha-score.buy { background: rgba(16, 185, 129, 0.08); }
.alpha-score.caution { background: var(--red-dim); }

.alpha-num {
  display: block;
  font-family: var(--font-mono);
  font-size: 42px;
  font-weight: 700;
  line-height: 1;
}

.alpha-label {
  font-size: 12px;
  color: var(--text-secondary);
}

.alpha-level {
  display: block;
  font-size: 14px;
  color: var(--green);
  margin-top: 4px;
}

.grid-2 {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
  margin-bottom: 20px;
}

@media (max-width: 960px) {
  .grid-2 {
    grid-template-columns: 1fr;
  }
}

.section-title {
  font-size: 16px;
  margin-bottom: 4px;
}

.section-sub {
  font-size: 12px;
  color: var(--text-secondary);
  margin-bottom: 12px;
}

.gauges-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
}

@media (max-width: 768px) {
  .gauges-grid {
    grid-template-columns: 1fr;
  }
}

.scores-panel h4 {
  margin-bottom: 12px;
  font-size: 14px;
}

.score-row {
  display: grid;
  grid-template-columns: 110px 1fr 40px;
  align-items: center;
  gap: 10px;
  margin-bottom: 8px;
}

.score-name {
  font-size: 12px;
  color: var(--text-secondary);
}

.bar-track {
  height: 8px;
  background: var(--bg-primary);
  border-radius: 4px;
  overflow: hidden;
}

.bar-fill {
  height: 100%;
  background: linear-gradient(90deg, var(--green), var(--gold));
  border-radius: 4px;
  transition: width 0.5s;
}

.score-val {
  font-family: var(--font-mono);
  font-size: 12px;
  text-align: right;
}

.warnings {
  margin: 20px 0;
  border-color: var(--red);
  background: var(--red-dim);
}

.warn-text {
  color: var(--red);
  font-size: 14px;
  margin-top: 8px;
}

.stress-section h4 {
  margin-bottom: 12px;
}

.stress-controls {
  display: flex;
  gap: 10px;
  margin-bottom: 16px;
}

.stress-controls select {
  background: var(--bg-elevated);
  border: 1px solid var(--border);
  color: var(--text-primary);
  padding: 8px 12px;
  border-radius: 8px;
}

.stress-controls button {
  background: var(--bg-elevated);
  border: 1px solid var(--border);
  color: var(--text-primary);
  padding: 8px 16px;
  border-radius: 8px;
}

.stress-summary {
  font-size: 15px;
  margin-bottom: 12px;
}

.stress-summary strong {
  color: var(--red);
  font-family: var(--font-mono);
  font-size: 20px;
}

.stress-row {
  display: grid;
  grid-template-columns: 1fr auto auto;
  gap: 16px;
  padding: 10px 0;
  border-bottom: 1px solid var(--border);
  font-size: 13px;
}

.loss {
  color: var(--red);
  font-family: var(--font-mono);
  font-weight: 600;
}

.recovery {
  color: var(--text-secondary);
}

.disclaimer {
  font-size: 11px;
  color: var(--text-secondary);
  margin-top: 12px;
}

.empty-state {
  text-align: center;
  padding: 80px 20px;
}

.empty-icon {
  font-size: 48px;
  font-family: var(--font-mono);
  color: var(--green);
  margin-bottom: 16px;
}

.empty-state h2 {
  margin-bottom: 8px;
}

.empty-state p {
  color: var(--text-secondary);
  margin-bottom: 24px;
}

.examples {
  display: flex;
  justify-content: center;
  gap: 10px;
  flex-wrap: wrap;
}

.examples button {
  background: var(--bg-card);
  border: 1px solid var(--border);
  color: var(--text-primary);
  padding: 8px 16px;
  border-radius: 8px;
  font-family: var(--font-mono);
}

.error-toast {
  position: fixed;
  bottom: 24px;
  right: 24px;
  background: var(--red);
  color: #fff;
  padding: 12px 20px;
  border-radius: 8px;
  font-size: 14px;
  z-index: 100;
}

.type-notice {
  background: var(--gold-dim);
  border: 1px solid rgba(245, 158, 11, 0.35);
  border-radius: 8px;
  padding: 10px 16px;
  font-size: 13px;
  color: var(--gold);
  margin-bottom: 12px;
}

.portfolio-panel {
  margin-bottom: 20px;
}

.portfolio-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
  margin-bottom: 12px;
}

.portfolio-head h3 {
  font-size: 16px;
  margin-bottom: 4px;
}

.portfolio-actions {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.load-btn.secondary {
  background: transparent;
  border-color: var(--border);
  color: var(--text-secondary);
}

.load-btn.primary {
  background: var(--green);
  color: #000;
  border-color: var(--green);
}

.import-hint {
  font-size: 11px;
  color: var(--text-secondary);
  margin-top: 8px;
}

.import-block {
  margin-bottom: 14px;
  padding: 12px;
  border: 1px dashed var(--border);
  border-radius: 8px;
  background: var(--bg-elevated);
}

.import-label {
  display: block;
  font-size: 12px;
  color: var(--text-secondary);
  margin-bottom: 8px;
}

.import-textarea {
  width: 100%;
  min-height: 88px;
  background: var(--bg-card);
  border: 1px solid var(--border);
  color: var(--text-primary);
  border-radius: 8px;
  padding: 10px;
  font-size: 12px;
  font-family: var(--font-mono);
  resize: vertical;
}

.import-actions {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  margin-top: 10px;
}

.sync-status {
  color: var(--green);
}

.portfolio-summary {
  font-size: 12px;
  color: var(--text-secondary);
  margin-bottom: 10px;
}

.holdings-editor {
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid var(--border);
}

.editor-hint {
  font-size: 12px;
  color: var(--text-secondary);
  margin-bottom: 10px;
}

.editor-scroll {
  overflow-x: auto;
  margin-bottom: 10px;
}

.holdings-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 12px;
}

.holdings-table th,
.holdings-table td {
  padding: 6px 4px;
  border-bottom: 1px solid var(--border);
  text-align: left;
}

.holdings-table th {
  color: var(--text-secondary);
  font-weight: 500;
  white-space: nowrap;
}

.cell-input {
  width: 100%;
  background: var(--bg-elevated);
  border: 1px solid var(--border);
  color: var(--text-primary);
  border-radius: 6px;
  padding: 6px 8px;
  font-size: 12px;
}

.code-input {
  width: 72px;
  font-family: var(--font-mono);
}

.name-input {
  min-width: 160px;
}

.num-input {
  width: 88px;
  font-family: var(--font-mono);
}

.row-del {
  background: transparent;
  border: none;
  color: var(--red);
  font-size: 18px;
  cursor: pointer;
  padding: 0 6px;
}

.editor-actions {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.metric-sub.muted {
  color: var(--text-secondary);
}

.portfolio-meta {
  font-size: 12px;
  color: var(--text-secondary);
}

.load-btn {
  background: var(--bg-elevated);
  border: 1px solid var(--border);
  color: var(--text-primary);
  padding: 8px 14px;
  border-radius: 8px;
  white-space: nowrap;
}

.fund-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  max-height: 220px;
  overflow-y: auto;
}

.fund-chip {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 2px;
  background: var(--bg-elevated);
  border: 1px solid var(--border);
  color: var(--text-primary);
  padding: 8px 10px;
  border-radius: 8px;
  max-width: 220px;
  text-align: left;
}

.fund-chip.active {
  border-color: var(--green);
  background: var(--green-dim);
}

.chip-code {
  font-family: var(--font-mono);
  font-size: 12px;
  color: var(--green);
}

.chip-name {
  font-size: 11px;
  color: var(--text-secondary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  max-width: 200px;
}

.chip-pnl,
.chip-hold {
  font-size: 10px;
  font-family: var(--font-mono);
}

.chip-pnl.up,
.chip-hold.up,
.metric-main.up,
.metric-sub.up {
  color: var(--red);
}

.chip-pnl.down,
.chip-hold.down,
.metric-main.down,
.metric-sub.down {
  color: var(--green);
}

.chip-pnl.neutral,
.chip-hold.neutral,
.metric-main.neutral {
  color: var(--text-secondary);
}

.position-metrics {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
  margin-bottom: 20px;
}

.metric-card {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.metric-label {
  font-size: 12px;
  color: var(--text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.04em;
}

.metric-main {
  font-size: 24px;
  font-weight: 700;
  font-family: var(--font-mono);
}

.metric-main.muted {
  color: var(--text-secondary);
}

.metric-sub {
  font-size: 12px;
  color: var(--text-secondary);
}

.sector-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.sector-tag {
  font-size: 12px;
  padding: 4px 10px;
  border-radius: 999px;
  background: var(--bg-elevated);
  border: 1px solid var(--border);
  color: var(--text-primary);
}

.sector-tag.muted {
  color: var(--text-secondary);
}

@media (max-width: 900px) {
  .position-metrics {
    grid-template-columns: 1fr;
  }
}

.loading-bar {
  text-align: center;
  padding: 40px 20px;
  margin-bottom: 20px;
}

.loading-spinner {
  width: 36px;
  height: 36px;
  border: 3px solid var(--border);
  border-top-color: var(--green);
  border-radius: 50%;
  margin: 0 auto 12px;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.loading-hint {
  font-size: 12px;
  color: var(--text-secondary);
  margin-top: 8px;
}

.empty-hint {
  color: var(--gold);
  font-size: 14px;
}

.warn-note {
  color: var(--gold);
  font-size: 13px;
  margin-bottom: 8px;
}
</style>
