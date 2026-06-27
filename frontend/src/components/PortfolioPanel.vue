<template>
  <section class="card portfolio-panel">
    <div class="portfolio-head">
      <div>
        <h3>{{ t('app.alipayTitle') }}</h3>
        <p v-if="funds.length" class="portfolio-meta">
          {{ t('app.portfolioCount', { count: funds.length }) }}
          ， {{ t('app.selectFundHint') }}
          <span v-if="summary.totalValue"> ， {{ t('app.portfolioTotal', { value: formatMoney(summary.totalValue) }) }}</span>
        </p>
      </div>
      <div class="portfolio-actions">
        <button type="button" class="load-btn primary" @click="$emit('open-import')">
          {{ t('app.importAlipayBtn') }}
        </button>
        <button type="button" class="load-btn" @click="$emit('toggle-edit')">
          {{ showEditForm ? t('app.hideEditor') : t('app.editHoldings') }}
        </button>
        <button type="button" class="load-btn secondary" @click="$emit('reload')">
          {{ t('app.loadAlipay') }}
        </button>
        <button v-if="funds.length" type="button" class="load-btn secondary" @click="$emit('export')">
          {{ t('app.exportHoldings') }}
        </button>
      </div>
    </div>
    <p v-if="funds.length" class="portfolio-summary">
      {{ t('app.portfolioDaily', { value: formatSignedMoney(summary.dailyPnl) }) }}
      ， {{ t('app.portfolioHolding', { value: formatSignedMoney(summary.holdingPnl) }) }}
      <span v-if="refreshing" class="sync-status"> ， {{ t('app.refreshingDaily') }}</span>
      <span v-else-if="statusText" class="sync-status"> ， {{ statusText }}</span>
    </p>
    <div v-if="showEditForm" class="holdings-editor">
      <p class="editor-hint">{{ t('app.editorHint') }}</p>
      <div class="import-block">
        <label class="import-label">{{ t('app.importAlipayTitle') }}</label>
        <textarea
          :value="importText"
          class="import-textarea"
          :placeholder="t('app.importAlipayPlaceholder')"
          rows="4"
          @input="$emit('update:importText', $event.target.value)"
        />
        <div class="import-actions">
          <button type="button" class="load-btn primary" :disabled="refreshing" @click="$emit('import')">
            {{ t('app.importAlipayBtn') }}
          </button>
          <button type="button" class="load-btn secondary" :disabled="refreshing" @click="$emit('refresh-daily', false)">
            {{ t('app.refreshDailyBtn') }}
          </button>
          <button type="button" class="load-btn secondary" :disabled="refreshing" @click="$emit('refresh-daily', true)">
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
              <td><button type="button" class="row-del" @click="$emit('remove-row', idx)">〜</button></td>
            </tr>
          </tbody>
        </table>
      </div>
      <div class="editor-actions">
        <button type="button" class="load-btn" @click="$emit('add-row')">{{ t('app.addFund') }}</button>
        <button type="button" class="load-btn primary" @click="$emit('save')">{{ t('app.saveHoldings') }}</button>
        <button type="button" class="load-btn secondary" @click="$emit('reset')">{{ t('app.resetDefaults') }}</button>
      </div>
    </div>
    <div v-if="funds.length" class="fund-chips">
      <button
        v-for="f in funds"
        :key="f.code"
        type="button"
        class="fund-chip"
        :class="{ active: activeCode === f.code }"
        :title="f.name"
        @click="$emit('select-fund', f.code)"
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
    <div v-if="funds.length && slices.length" class="portfolio-charts card">
      <h4>{{ t('app.allocationTitle') }}</h4>
      <AllocationChart :slices="slices" />
    </div>
  </section>
</template>

<script setup>
import { defineAsyncComponent } from 'vue'
import { useI18n } from '../i18n'
import { useFormatters } from '../composables/useFormatters'

const AllocationChart = defineAsyncComponent(() => import('./AllocationChart.vue'))

defineProps({
  funds: { type: Array, default: () => [] },
  slices: { type: Array, default: () => [] },
  summary: { type: Object, default: () => ({ totalValue: 0, dailyPnl: 0, holdingPnl: 0 }) },
  activeCode: { type: String, default: '' },
  showEditForm: { type: Boolean, default: false },
  editRows: { type: Array, default: () => [] },
  importText: { type: String, default: '' },
  refreshing: { type: Boolean, default: false },
  statusText: { type: String, default: '' },
  categoryOptions: { type: Array, default: () => [] },
})

defineEmits([
  'open-import',
  'toggle-edit',
  'reload',
  'export',
  'import',
  'refresh-daily',
  'add-row',
  'remove-row',
  'save',
  'reset',
  'select-fund',
  'update:importText',
])

const { t } = useI18n()
const { formatMoney, formatSignedMoney, formatPct, pnlClass } = useFormatters()
</script>

<style scoped>
.portfolio-panel { margin-bottom: 20px; }
.portfolio-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
  margin-bottom: 12px;
}
.portfolio-head h3 { font-size: 16px; margin-bottom: 4px; }
.portfolio-actions { display: flex; gap: 8px; flex-wrap: wrap; }
.portfolio-meta { font-size: 12px; color: var(--text-secondary); }
.portfolio-summary { font-size: 12px; color: var(--text-secondary); margin-bottom: 10px; }
.sync-status { color: var(--green); }
.load-btn {
  background: var(--bg-elevated);
  border: 1px solid var(--border);
  color: var(--text-primary);
  padding: 8px 14px;
  border-radius: 8px;
  white-space: nowrap;
}
.load-btn.secondary { background: transparent; border-color: var(--border); color: var(--text-secondary); }
.load-btn.primary { background: var(--green); color: #000; border-color: var(--green); }
.holdings-editor { margin-top: 12px; padding-top: 12px; border-top: 1px solid var(--border); }
.editor-hint { font-size: 12px; color: var(--text-secondary); margin-bottom: 10px; }
.import-block {
  margin-bottom: 14px;
  padding: 12px;
  border: 1px dashed var(--border);
  border-radius: 8px;
  background: var(--bg-elevated);
}
.import-label { display: block; font-size: 12px; color: var(--text-secondary); margin-bottom: 8px; }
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
.import-actions { display: flex; gap: 8px; flex-wrap: wrap; margin-top: 10px; }
.import-hint { font-size: 11px; color: var(--text-secondary); margin-top: 8px; }
.editor-scroll { overflow-x: auto; margin-bottom: 10px; }
.holdings-table { width: 100%; border-collapse: collapse; font-size: 12px; }
.holdings-table th, .holdings-table td {
  padding: 6px 4px;
  border-bottom: 1px solid var(--border);
  text-align: left;
}
.holdings-table th { color: var(--text-secondary); font-weight: 500; white-space: nowrap; }
.cell-input {
  width: 100%;
  background: var(--bg-elevated);
  border: 1px solid var(--border);
  color: var(--text-primary);
  border-radius: 6px;
  padding: 6px 8px;
  font-size: 12px;
}
.code-input { width: 72px; font-family: var(--font-mono); }
.name-input { min-width: 160px; }
.num-input { width: 88px; font-family: var(--font-mono); }
.row-del { background: transparent; border: none; color: var(--red); font-size: 18px; cursor: pointer; padding: 0 6px; }
.editor-actions { display: flex; gap: 8px; flex-wrap: wrap; }
.fund-chips { display: flex; flex-wrap: wrap; gap: 8px; max-height: 220px; overflow-y: auto; }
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
.fund-chip.active { border-color: var(--green); background: var(--green-dim); }
.chip-code { font-family: var(--font-mono); font-size: 12px; color: var(--green); }
.chip-name {
  font-size: 11px;
  color: var(--text-secondary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  max-width: 200px;
}
.chip-pnl, .chip-hold { font-size: 10px; font-family: var(--font-mono); }
.chip-pnl.up, .chip-hold.up { color: var(--red); }
.chip-pnl.down, .chip-hold.down { color: var(--green); }
.chip-pnl.neutral, .chip-hold.neutral { color: var(--text-secondary); }
.portfolio-charts { margin-top: 16px; padding-top: 16px; border-top: 1px solid var(--border); }
.portfolio-charts h4 { font-size: 14px; margin-bottom: 8px; }
</style>
