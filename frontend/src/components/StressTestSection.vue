<template>
  <section class="card stress-section">
    <h4>{{ t('app.stressTitle') }}</h4>
    <div class="stress-controls">
      <select :value="scenario" @change="$emit('update:scenario', $event.target.value)">
        <option v-for="s in scenarios" :key="s.key" :value="s.key">{{ s.label }}</option>
      </select>
      <button type="button" :disabled="loading" @click="$emit('run')">{{ t('app.rerunStress') }}</button>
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
</template>

<script setup>
import { useI18n } from '../i18n'

defineProps({
  scenarios: { type: Array, default: () => [] },
  scenario: { type: String, default: 'liquidity_crush' },
  stressResult: { type: Object, default: null },
  loading: { type: Boolean, default: false },
})

defineEmits(['update:scenario', 'run'])

const { t } = useI18n()
</script>

<style scoped>
.stress-section h4 { margin-bottom: 12px; }
.stress-controls { display: flex; gap: 10px; margin-bottom: 16px; }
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
.stress-summary { font-size: 15px; margin-bottom: 12px; }
.stress-summary strong { color: var(--red); font-family: var(--font-mono); font-size: 20px; }
.stress-row {
  display: grid;
  grid-template-columns: 1fr auto auto;
  gap: 16px;
  padding: 10px 0;
  border-bottom: 1px solid var(--border);
  font-size: 13px;
}
.loss { color: var(--red); font-family: var(--font-mono); font-weight: 600; }
.recovery { color: var(--text-secondary); }
.disclaimer { font-size: 11px; color: var(--text-secondary); margin-top: 12px; }
</style>
