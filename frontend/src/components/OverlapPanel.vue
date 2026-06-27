<template>
  <section v-if="hasContent" class="overlap-panel card">
    <div v-if="overlap?.warnings?.length && !pairsWithShared.length && !overlap?.similarity_matrix?.length" class="warn-only">
      <h4>{{ t('app.overlapWarn') }}</h4>
      <p v-for="(w, i) in overlap.warnings" :key="i" class="warn-text">{{ w }}</p>
    </div>

    <div v-else>
    <div class="panel-head">
      <div class="head-row">
        <h4>{{ t('app.overlapDetailTitle') }}</h4>
        <button
          v-if="pairsWithShared.length"
          type="button"
          class="export-btn"
          @click="$emit('export')"
        >{{ t('app.exportOverlap') }}</button>
      </div>
      <p v-if="overlap?.truncated_note" class="truncated-note">{{ overlap.truncated_note }}</p>
    </div>

    <div v-if="pairsWithShared.length" class="pair-list">
      <article
        v-for="(pair, idx) in pairsWithShared"
        :key="`${pair.fund_a_code}-${pair.fund_b_code}-${idx}`"
        class="pair-card"
        :class="severityClass(pair.similarity_pct)"
      >
        <header class="pair-head">
          <div class="pair-title">
            <span class="fund-tag">{{ pair.fund_a_code }}</span>
            <span class="vs">vs</span>
            <span class="fund-tag">{{ pair.fund_b_code }}</span>
          </div>
          <p class="pair-names">{{ shortName(pair.fund_a_name) }} · {{ shortName(pair.fund_b_name) }}</p>
          <p class="pair-meta">
            {{ t('app.overlapSimilarity', { pct: pair.similarity_pct }) }}
            · {{ t('app.overlapSharedCount', { count: pair.shared_count }) }}
          </p>
        </header>

        <table v-if="pair.shared_stocks?.length" class="shared-table">
          <thead>
            <tr>
              <th>{{ t('app.overlapColCode') }}</th>
              <th>{{ t('app.overlapColName') }}</th>
              <th>{{ t('app.overlapColWeightA') }}</th>
              <th>{{ t('app.overlapColWeightB') }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="stock in pair.shared_stocks" :key="stock.stock_code">
              <td class="mono">{{ stock.stock_code }}</td>
              <td>{{ stock.stock_name }}</td>
              <td class="mono">{{ formatWeight(stock.weight_a) }}</td>
              <td class="mono">{{ formatWeight(stock.weight_b) }}</td>
            </tr>
          </tbody>
        </table>
        <p v-else class="empty-pair">{{ t('app.overlapNoShared') }}</p>
      </article>
    </div>

    <div v-if="overlap?.similarity_matrix?.length" class="matrix-block">
      <h5>{{ t('app.overlapMatrixTitle') }}</h5>
      <OverlapMatrix
        :codes="overlap.codes"
        :names="overlap.names"
        :matrix="overlap.similarity_matrix"
      />
    </div>

    <div v-if="overlap?.warnings?.length" class="warn-block">
      <h5>{{ t('app.overlapWarn') }}</h5>
      <p v-for="(w, i) in overlap.warnings" :key="i" class="warn-text">{{ w }}</p>
    </div>
    </div>
  </section>
</template>

<script setup>
import { computed } from 'vue'
import { useI18n } from '../i18n'
import OverlapMatrix from './OverlapMatrix.vue'

const props = defineProps({
  overlap: { type: Object, default: null },
})

defineEmits(['export'])

const { t } = useI18n()

const hasContent = computed(() => {
  const o = props.overlap
  if (!o) return false
  return Boolean(
    o.overlap_pairs?.length
    || o.similarity_matrix?.length
    || o.warnings?.length,
  )
})

const pairsWithShared = computed(() => {
  const pairs = props.overlap?.overlap_pairs || []
  return pairs.filter((p) => p.shared_count > 0)
})

function shortName(name) {
  if (!name) return ''
  return name.length > 14 ? `${name.slice(0, 14)}…` : name
}

function formatWeight(w) {
  if (w == null || Number(w) === 0) return '—'
  return `${Number(w).toFixed(2)}%`
}

function severityClass(pct) {
  if (pct >= 60) return 'high'
  if (pct >= 40) return 'mid'
  return 'low'
}
</script>

<style scoped>
.overlap-panel {
  margin-bottom: 20px;
}

.warn-only h4 {
  font-size: 15px;
  margin-bottom: 8px;
}

.warn-only {
  padding: 4px 0;
}

.panel-head h4 {
  font-size: 15px;
  margin-bottom: 0;
}

.head-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 4px;
}

.export-btn {
  background: transparent;
  border: 1px solid var(--border);
  color: var(--text-secondary);
  padding: 4px 10px;
  border-radius: 6px;
  font-size: 11px;
  white-space: nowrap;
}

.truncated-note {
  font-size: 12px;
  color: var(--gold);
  margin-bottom: 12px;
}

.pair-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-bottom: 16px;
}

.pair-card {
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 12px 14px;
  background: var(--bg-elevated);
}

.pair-card.high {
  border-color: rgba(239, 68, 68, 0.45);
  background: rgba(239, 68, 68, 0.08);
}

.pair-card.mid {
  border-color: rgba(245, 158, 11, 0.4);
  background: rgba(245, 158, 11, 0.06);
}

.pair-title {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 4px;
}

.fund-tag {
  font-family: var(--font-mono);
  font-size: 12px;
  padding: 2px 8px;
  border-radius: 6px;
  background: var(--bg-card);
  border: 1px solid var(--border);
  color: var(--green);
}

.vs {
  font-size: 11px;
  color: var(--text-secondary);
}

.pair-names {
  font-size: 12px;
  color: var(--text-secondary);
  margin-bottom: 4px;
}

.pair-meta {
  font-size: 13px;
  font-weight: 600;
  margin-bottom: 10px;
}

.shared-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 12px;
}

.shared-table th,
.shared-table td {
  padding: 6px 8px;
  border-bottom: 1px solid var(--border);
  text-align: left;
}

.shared-table th {
  color: var(--text-secondary);
  font-weight: 500;
}

.mono {
  font-family: var(--font-mono);
}

.empty-pair {
  font-size: 12px;
  color: var(--text-secondary);
}

.matrix-block {
  margin-top: 8px;
  padding-top: 12px;
  border-top: 1px solid var(--border);
}

.matrix-block h5,
.warn-block h5 {
  font-size: 13px;
  margin-bottom: 8px;
}

.warn-block {
  margin-top: 14px;
  padding-top: 12px;
  border-top: 1px solid var(--border);
}

.warn-text {
  font-size: 13px;
  color: var(--red);
  margin: 6px 0;
  line-height: 1.5;
}
</style>
