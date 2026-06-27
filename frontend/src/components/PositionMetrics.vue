<template>
  <section v-if="metrics" class="position-metrics card">
    <div class="metric-card">
      <span class="metric-label">{{ t('app.dailyReturn') }}</span>
      <template v-if="metrics.holding?.daily_pnl != null">
        <span class="metric-main" :class="pnlClass(metrics.holding.daily_pnl)">
          {{ formatSignedMoney(metrics.holding.daily_pnl) }}
        </span>
        <span class="metric-sub" :class="pnlClass(metrics.daily_return_pct)">
          {{ formatPct(metrics.daily_return_pct) }}
        </span>
      </template>
      <template v-else>
        <span class="metric-main" :class="pnlClass(metrics.daily_return_pct)">
          {{ formatPct(metrics.daily_return_pct) }}
        </span>
        <span class="metric-sub">{{ t('app.navOnlyHint') }}</span>
      </template>
      <span
        v-if="metrics.nav_daily_return_pct != null && metrics.holding?.has_user_data"
        class="metric-sub muted"
      >
        {{ t('app.navCompare') }} {{ formatPct(metrics.nav_daily_return_pct) }}
      </span>
    </div>
    <div class="metric-card">
      <span class="metric-label">{{ t('app.relatedSectors') }}</span>
      <div class="sector-tags">
        <span v-for="s in metrics.sectors" :key="s.key" class="sector-tag">{{ s.label }}</span>
        <span v-if="!metrics.sectors?.length" class="sector-tag muted">{{ metrics.primary_sector }}</span>
      </div>
      <span v-if="metrics.top_holdings?.length" class="metric-sub">
        {{ t('app.topHoldings') }}: {{ metrics.top_holdings.join(' / ') }}
      </span>
    </div>
    <div class="metric-card">
      <span class="metric-label">{{ t('app.holdingReturn') }}</span>
      <template v-if="metrics.holding?.has_user_data">
        <span class="metric-main" :class="pnlClass(metrics.holding.holding_pnl)">
          {{ formatSignedMoney(metrics.holding.holding_pnl) }}
        </span>
        <span
          v-if="metrics.holding.holding_pnl_pct != null"
          class="metric-sub"
          :class="pnlClass(metrics.holding.holding_pnl_pct)"
        >
          {{ formatPct(metrics.holding.holding_pnl_pct) }}
        </span>
        <span v-if="metrics.holding.market_value != null" class="metric-sub">
          {{ t('app.marketValue') }} {{ formatMoney(metrics.holding.market_value) }}
        </span>
      </template>
      <template v-else>
        <span class="metric-main muted">--</span>
        <span class="metric-sub">{{ t('app.holdingNoData') }}</span>
      </template>
    </div>
  </section>
</template>

<script setup>
import { useI18n } from '../i18n'
import { useFormatters } from '../composables/useFormatters'

defineProps({
  metrics: { type: Object, default: null },
})

const { t } = useI18n()
const { formatMoney, formatSignedMoney, formatPct, pnlClass } = useFormatters()
</script>

<style scoped>
.position-metrics {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
  margin-bottom: 20px;
}
.metric-card { display: flex; flex-direction: column; gap: 6px; }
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
.metric-main.muted { color: var(--text-secondary); }
.metric-main.up, .metric-sub.up { color: var(--red); }
.metric-main.down, .metric-sub.down { color: var(--green); }
.metric-main.neutral { color: var(--text-secondary); }
.metric-sub { font-size: 12px; color: var(--text-secondary); }
.metric-sub.muted { color: var(--text-secondary); }
.sector-tags { display: flex; flex-wrap: wrap; gap: 6px; }
.sector-tag {
  font-size: 12px;
  padding: 4px 10px;
  border-radius: 999px;
  background: var(--bg-elevated);
  border: 1px solid var(--border);
  color: var(--text-primary);
}
.sector-tag.muted { color: var(--text-secondary); }
@media (max-width: 900px) {
  .position-metrics { grid-template-columns: 1fr; }
}
</style>
