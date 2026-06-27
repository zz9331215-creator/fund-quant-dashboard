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
          <BackendStatus @status-change="backendStatus = $event" />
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
          <div v-if="recentFunds.length" class="recent-funds">
            <span class="recent-label">{{ t('app.recentFunds') }}</span>
            <button
              v-for="f in recentFunds"
              :key="f.code"
              type="button"
              class="recent-chip"
              :class="{ active: fundCode === f.code }"
              :title="f.name"
              @click="onRecentFund(f.code)"
            >{{ f.code }}</button>
          </div>
        </div>
      </div>
      <div v-if="backendStatus === 'offline'" class="offline-banner">
        {{ t('app.backendOfflineHint') }}
        <code>http://127.0.0.1:8000</code>
        — {{ t('app.backendOfflineAction') }}
      </div>
      <div class="type-notice">{{ t('app.fundTypeNotice') }}</div>
      <div v-if="macroBanner.length" class="macro-banner">
        <span class="banner-label">{{ t('app.monitoring') }}</span>
        <span v-for="(item, i) in macroBanner" :key="i" class="banner-item">{{ item }}</span>
      </div>
    </header>

    <PortfolioPanel
      :funds="portfolioFunds"
      :slices="allocationSlices"
      :summary="portfolioSummary"
      :active-code="fundCode"
      :show-edit-form="showEditForm"
      :edit-rows="editRows"
      :import-text="importText"
      :refreshing="refreshingDaily"
      :status-text="holdingsStatus.text"
      :category-options="categoryOptions"
      @open-import="openImportPanel"
      @toggle-edit="toggleEditForm"
      @reload="loadHoldings"
      @export="exportHoldings"
      @import="importAlipayData"
      @refresh-daily="autoRefreshDaily"
      @add-row="addEditRow"
      @remove-row="removeEditRow"
      @save="saveHoldings"
      @reset="resetHoldings"
      @select-fund="onSelectFund"
      @update:import-text="importText = $event"
    />

    <AnalysisSkeleton v-if="loading && !result" />

    <main v-if="result && !loading" class="main">
      <section class="fund-header card">
        <div>
          <h2>{{ result.fund_name }}</h2>
          <span class="fund-code">{{ result.fund_code }}</span>
          <span v-if="analysisFromCache" class="cache-badge">{{ t('app.fromCache') }}</span>
          <span v-if="analysisRefreshing" class="cache-badge refreshing">{{ t('app.refreshingCache') }}</span>
        </div>
        <div class="fund-header-actions">
          <button type="button" class="load-btn secondary" @click="exportAnalysis">
            {{ t('app.exportAnalysis') }}
          </button>
          <div class="alpha-score" :class="alphaClass">
            <span class="alpha-num">{{ result.alpha_score }}</span>
            <span class="alpha-label">{{ t('app.alphaScore') }}</span>
            <span class="alpha-level">{{ result.alpha_level }}</span>
          </div>
        </div>
      </section>

      <DataQualityBanner v-if="result.data_quality" :data-quality="result.data_quality" />

      <PositionMetrics :metrics="positionMetrics" />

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
              <GaugeChart
                v-if="result.gauges.news"
                :label="result.gauges.news.label"
                :value="result.gauges.news.value"
                :unit="result.gauges.news.unit || ''"
                :level="result.gauges.news.level"
                :description="result.gauges.news.description"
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

      <MacroIntelPanel
        :fund-code="result.fund_code"
        :initial-intel="result.macro_intel"
        :portfolio-funds="portfolioFunds"
      />

      <MacroAlertSettings
        :fund-code="result.fund_code"
        :portfolio-funds="portfolioFunds"
      />

      <OverlapPanel :overlap="result.portfolio_overlap" @export="exportOverlap" />

      <StressTestSection
        :scenarios="scenarios"
        :scenario="stressScenario"
        :stress-result="stressResult"
        :loading="stressLoading"
        @update:scenario="onStressScenarioChange"
        @run="runStress"
      />
    </main>

    <div v-else-if="!loading" class="empty-state">
      <div class="empty-icon">[+]</div>
      <h2>{{ t('app.emptyTitle') }}</h2>
      <p>{{ t('app.emptySub') }}</p>
      <p class="empty-hint">{{ t('app.selectFundHint') }}</p>
    </div>

    <ErrorToast
      v-if="error"
      :message="error"
      :can-retry="!!lastFailedAction"
      @dismiss="clearError"
      @retry="retryLastAction"
    />
  </div>
</template>

<script setup>
import { computed, defineAsyncComponent, onMounted, onUnmounted, ref, watch } from 'vue'
import { analyzeFund, getScenarios, runStressTest } from './api'
import { useI18n } from './i18n'
import { usePortfolioHoldings } from './composables/usePortfolioHoldings'
import {
  buildAnalysisCacheKey,
  getCachedAnalysis,
  setCachedAnalysis,
} from './utils/analysisCache'
import { exportAnalysisJson, exportOverlapCsv } from './utils/export'
import { getRecentFunds, pushRecentFund } from './utils/fundHistory'
import ValuePyramid from './components/ValuePyramid.vue'
import ActionGuide from './components/ActionGuide.vue'
import MacroIntelPanel from './components/MacroIntelPanel.vue'
import MacroAlertSettings from './components/MacroAlertSettings.vue'
import DataQualityBanner from './components/DataQualityBanner.vue'
import OverlapPanel from './components/OverlapPanel.vue'
import BackendStatus from './components/BackendStatus.vue'
import ErrorToast from './components/ErrorToast.vue'
import AnalysisSkeleton from './components/AnalysisSkeleton.vue'
import PortfolioPanel from './components/PortfolioPanel.vue'
import PositionMetrics from './components/PositionMetrics.vue'
import StressTestSection from './components/StressTestSection.vue'

const GaugeChart = defineAsyncComponent(() => import('./components/GaugeChart.vue'))

const { locale, t, setLocale } = useI18n()

const fundCode = ref('008282')
const portfolioInput = ref('')
const loading = ref(false)
const stressLoading = ref(false)
const error = ref('')
const lastFailedAction = ref(null)
const result = ref(null)
const scenarios = ref([])
const stressScenario = ref('liquidity_crush')
const stressResult = ref(null)
const analysisFromCache = ref(false)
const analysisRefreshing = ref(false)
const recentFunds = ref(getRecentFunds())
const backendStatus = ref('checking')

let analyzeFn = async () => {}

function setError(msg, action = null) {
  error.value = msg
  lastFailedAction.value = action
}

function clearError() {
  error.value = ''
  lastFailedAction.value = null
}

async function retryLastAction() {
  const action = lastFailedAction.value
  clearError()
  if (action) await action()
}

const {
  portfolioFunds,
  allocationSlices,
  showEditForm,
  editRows,
  importText,
  refreshingDaily,
  categoryOptions,
  portfolioSummary,
  holdingsStatus,
  getPortfolioCodes,
  autoRefreshDaily,
  importAlipayData,
  loadHoldings,
  toggleEditForm,
  openImportPanel,
  addEditRow,
  removeEditRow,
  saveHoldings,
  resetHoldings,
  selectFund,
  exportHoldings,
  refreshAllocation,
  startDailyRefreshTimer,
  stopDailyRefreshTimer,
} = usePortfolioHoldings({
  fundCode,
  result,
  locale,
  t,
  setError,
  clearError,
  reanalyze: (force) => analyzeFn(force),
})

watch(portfolioFunds, (funds) => {
  portfolioInput.value = funds.map((f) => f.code).join(',')
}, { deep: true })

const macroBanner = computed(() => result.value?.macro_banner || [])
const positionMetrics = computed(() => result.value?.position_metrics || null)

function exportAnalysis() {
  if (result.value) {
    exportAnalysisJson(
      result.value,
      `analysis-${result.value.fund_code}-${new Date().toISOString().slice(0, 10)}.json`,
    )
  }
}

function exportOverlap() {
  if (result.value?.portfolio_overlap) {
    exportOverlapCsv(
      result.value.portfolio_overlap,
      `overlap-${result.value.fund_code}-${new Date().toISOString().slice(0, 10)}.csv`,
    )
  }
}

function parsePortfolio() {
  if (portfolioFunds.value.length) {
    return getPortfolioCodes(fundCode.value.trim())
  }
  if (!portfolioInput.value.trim()) return []
  return portfolioInput.value.split(/[,£¬\s]+/).filter(Boolean)
}

function currentCacheKey(code) {
  return buildAnalysisCacheKey(
    code,
    parsePortfolio(),
    portfolioFunds.value,
    locale.value,
  )
}

function applyAnalysisData(data) {
  result.value = data
  stressResult.value = data.stress_test
  pushRecentFund(data.fund_code, data.fund_name)
  recentFunds.value = getRecentFunds()
}

function onRecentFund(code) {
  fundCode.value = code
  handleAnalyze()
}

async function refreshAnalysisInBackground(cacheKey, code) {
  analysisRefreshing.value = true
  try {
    const { data } = await analyzeFund(code, parsePortfolio(), portfolioFunds.value)
    setCachedAnalysis(cacheKey, data)
    if (currentCacheKey(code) === cacheKey) {
      applyAnalysisData(data)
      analysisFromCache.value = false
    }
  } catch {
    /* silent background refresh */
  } finally {
    analysisRefreshing.value = false
  }
}

function onSelectFund(code) {
  selectFund(code)
  handleAnalyze()
}

function onStressScenarioChange(value) {
  stressScenario.value = value
  runStress()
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

async function handleAnalyze(force = false) {
  if (!fundCode.value.trim()) {
    setError(t('app.errCodeRequired'))
    return
  }
  const code = fundCode.value.trim()
  const cacheKey = currentCacheKey(code)

  if (!force) {
    const cached = getCachedAnalysis(cacheKey)
    if (cached?.data) {
      applyAnalysisData(cached.data)
      analysisFromCache.value = true
      clearError()
      refreshAnalysisInBackground(cacheKey, code)
      return
    }
  }

  loading.value = true
  analysisFromCache.value = false
  clearError()
  try {
    const { data } = await analyzeFund(code, parsePortfolio(), portfolioFunds.value)
    applyAnalysisData(data)
    setCachedAnalysis(cacheKey, data)
  } catch (e) {
    setError(e.response?.data?.detail || e.message || t('app.errAnalyzeFailed'), () => handleAnalyze())
  } finally {
    loading.value = false
  }
}
analyzeFn = handleAnalyze

async function runStress() {
  if (!fundCode.value.trim()) return
  stressLoading.value = true
  try {
    const codes = [fundCode.value, ...parsePortfolio()]
    const { data } = await runStressTest(codes, stressScenario.value)
    stressResult.value = data
  } catch {
    setError(t('app.errStressFailed'), () => runStress())
  } finally {
    stressLoading.value = false
  }
}

watch(locale, async () => {
  await loadScenarios()
  await refreshAllocation()
  if (result.value) {
    await handleAnalyze(true)
  }
})

onMounted(async () => {
  await loadScenarios()
  await loadHoldings()
  if (fundCode.value.trim()) {
    await handleAnalyze()
  }
  startDailyRefreshTimer()
})

onUnmounted(() => {
  stopDailyRefreshTimer()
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

.header-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px;
}

.fund-header-actions {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-left: auto;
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

.recent-funds {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
  justify-content: flex-end;
}

.recent-label {
  font-size: 11px;
  color: var(--text-secondary);
}

.recent-chip {
  background: var(--bg-card);
  border: 1px solid var(--border);
  color: var(--text-secondary);
  padding: 3px 8px;
  border-radius: 6px;
  font-family: var(--font-mono);
  font-size: 11px;
}

.recent-chip.active {
  border-color: var(--green);
  color: var(--green);
  background: var(--green-dim);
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
  margin-right: 8px;
}

.cache-badge {
  display: inline-block;
  font-size: 11px;
  padding: 2px 8px;
  border-radius: 999px;
  background: var(--gold-dim);
  color: var(--gold);
  border: 1px solid rgba(245, 158, 11, 0.35);
  margin-top: 6px;
  margin-right: 6px;
}

.cache-badge.refreshing {
  background: var(--bg-elevated);
  color: var(--text-secondary);
  border-color: var(--border);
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
  grid-template-columns: repeat(2, 1fr);
  gap: 8px;
}

@media (min-width: 1100px) {
  .gauges-grid {
    grid-template-columns: repeat(4, 1fr);
  }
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

.offline-banner {
  background: rgba(239, 68, 68, 0.12);
  border: 1px solid rgba(239, 68, 68, 0.35);
  border-radius: 8px;
  padding: 10px 14px;
  margin-bottom: 10px;
  font-size: 13px;
  color: var(--red);
  line-height: 1.5;
}

.offline-banner code {
  font-family: var(--font-mono);
  font-size: 12px;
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

.portfolio-charts {
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid var(--border);
}

.portfolio-charts h4 {
  font-size: 14px;
  margin-bottom: 8px;
}

.overlap-section {
  margin-bottom: 20px;
}

.overlap-section h4 {
  font-size: 14px;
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
