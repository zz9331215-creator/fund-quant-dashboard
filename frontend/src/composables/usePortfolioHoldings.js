import { computed, ref } from 'vue'
import {
  getPortfolioAllocation,
  getPortfolioHoldings,
  getPortfolioPresets,
  refreshHoldingsDaily,
  syncAlipayHoldings,
} from '../api'
import { formatSyncTime, parseAlipayPaste } from '../utils/alipayImport'
import { exportHoldingsCsv } from '../utils/export'
import {
  emptyFundRow,
  loadHoldingsFromStorage,
  normalizeFund,
  saveHoldingsToStorage,
} from '../utils/holdings'

const AUTO_REFRESH_MS = 5 * 60 * 1000

export function usePortfolioHoldings({ fundCode, result, locale, t, setError, clearError, reanalyze }) {
  const portfolioFunds = ref([])
  const allocationSlices = ref([])
  const showEditForm = ref(false)
  const editRows = ref([])
  const importText = ref('')
  const refreshingDaily = ref(false)
  const holdingsMeta = ref({})
  let dailyRefreshTimer = null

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

  function computeAllocationLocal() {
    const buckets = {}
    let total = 0
    for (const f of portfolioFunds.value) {
      const mv = f.market_value
      if (mv == null || mv <= 0) continue
      const label = t(`categories.${f.category}`) || f.category || 'Other'
      buckets[label] = (buckets[label] || 0) + Number(mv)
      total += Number(mv)
    }
    return Object.entries(buckets)
      .map(([label, value]) => ({
        label,
        value: Math.round(value * 100) / 100,
        pct: total ? Math.round(value / total * 10000) / 100 : 0,
      }))
      .sort((a, b) => b.value - a.value)
  }

  async function refreshAllocation() {
    if (!portfolioFunds.value.length) {
      allocationSlices.value = []
      return
    }
    try {
      const { data } = await getPortfolioAllocation(portfolioFunds.value)
      allocationSlices.value = data.slices || []
    } catch {
      allocationSlices.value = computeAllocationLocal()
    }
  }

  function applyFunds(funds, meta = {}) {
    portfolioFunds.value = funds.map(normalizeFund).filter((f) => f.code)
    editRows.value = portfolioFunds.value.map((f) => ({ ...f }))
    if (meta && Object.keys(meta).length) {
      holdingsMeta.value = { ...holdingsMeta.value, ...meta }
    }
    saveHoldingsToStorage(portfolioFunds.value)
    refreshAllocation()
  }

  function getPortfolioCodes(excludeCode) {
    return portfolioFunds.value
      .map((f) => f.code)
      .filter((c) => c !== excludeCode)
      .slice(0, 4)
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
      if (result.value && reanalyze) await reanalyze()
    } catch {
      setError(t('app.errRefreshFailed'), () => autoRefreshDaily(force))
    } finally {
      refreshingDaily.value = false
    }
  }

  async function importAlipayData() {
    const imported = parseAlipayPaste(importText.value, portfolioFunds.value)
    if (!imported.length) {
      setError(t('app.errImportParse'))
      return
    }
    refreshingDaily.value = true
    clearError()
    try {
      const { data } = await syncAlipayHoldings(portfolioFunds.value, imported)
      applyFunds(data.funds || [], { synced_at: data.synced_at })
      importText.value = ''
      showEditForm.value = true
      if (result.value && reanalyze) await reanalyze(true)
    } catch {
      setError(t('app.errImportFailed'), () => importAlipayData())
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
      setError(t('app.errAnalyzeFailed'), () => loadHoldings())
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
      setError(t('app.errNoFunds'))
      return
    }
    refreshingDaily.value = true
    try {
      const { data } = await syncAlipayHoldings(portfolioFunds.value, funds)
      applyFunds(data.funds || [], { synced_at: data.synced_at })
      showEditForm.value = false
      if (result.value && reanalyze) await reanalyze(true)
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
      setError(t('app.errAnalyzeFailed'), () => resetHoldings())
    }
  }

  function selectFund(code) {
    fundCode.value = code
  }

  function exportHoldings() {
    exportHoldingsCsv(portfolioFunds.value, `holdings-${new Date().toISOString().slice(0, 10)}.csv`)
  }

  function startDailyRefreshTimer() {
    dailyRefreshTimer = setInterval(() => autoRefreshDaily(false), AUTO_REFRESH_MS)
  }

  function stopDailyRefreshTimer() {
    if (dailyRefreshTimer) {
      clearInterval(dailyRefreshTimer)
      dailyRefreshTimer = null
    }
  }

  return {
    portfolioFunds,
    allocationSlices,
    showEditForm,
    editRows,
    importText,
    refreshingDaily,
    holdingsMeta,
    categoryOptions,
    portfolioSummary,
    holdingsStatus,
    applyFunds,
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
  }
}

export { AUTO_REFRESH_MS }
