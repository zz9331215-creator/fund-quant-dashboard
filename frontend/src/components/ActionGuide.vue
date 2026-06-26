<template>
  <div class="action-card" :class="actionClass">
    <div class="action-header">
      <span class="action-badge">{{ badge }}</span>
      <div>
        <h3>{{ t('action.title') }}</h3>
        <span class="scenario">{{ guide.scenario }}</span>
      </div>
      <span class="confidence">
        {{ t('action.confidence') }} {{ (guide.confidence * 100).toFixed(0) }}%
      </span>
    </div>
    <p class="conclusion">{{ guide.conclusion }}</p>
    <div class="action-box">
      <strong>{{ t('action.command') }}</strong>
      <p>{{ guide.action }}</p>
      <code>{{ guide.action_code }}</code>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useI18n } from '../i18n'

const props = defineProps({
  guide: { type: Object, default: () => ({}) },
})

const { t } = useI18n()

const actionClass = computed(() => {
  const code = props.guide?.action_code || ''
  if (code.includes('BUY')) return 'buy'
  if (code.includes('REDUCE') || code.includes('ROTATE')) return 'sell'
  if (code.includes('PAUSE')) return 'pause'
  return 'hold'
})

const badge = computed(() => props.guide?.action_code || 'INFO')
</script>

<style scoped>
.action-card {
  border-radius: 16px;
  padding: 24px;
  border: 2px solid var(--border);
  background: linear-gradient(135deg, var(--bg-card) 0%, var(--bg-elevated) 100%);
}

.action-card.buy {
  border-color: var(--green);
  box-shadow: 0 0 30px var(--green-dim);
}

.action-card.sell {
  border-color: var(--red);
  box-shadow: 0 0 30px var(--red-dim);
}

.action-card.pause {
  border-color: var(--gold);
  box-shadow: 0 0 30px var(--gold-dim);
}

.action-header {
  display: flex;
  align-items: flex-start;
  gap: 14px;
  margin-bottom: 16px;
}

.action-badge {
  font-family: var(--font-mono);
  font-size: 12px;
  font-weight: 700;
  background: var(--bg-elevated);
  border: 1px solid var(--border);
  padding: 8px 10px;
  border-radius: 8px;
  color: var(--green);
  min-width: 80px;
  text-align: center;
}

.action-header h3 {
  font-size: 18px;
  margin-bottom: 4px;
}

.scenario {
  font-size: 13px;
  color: var(--text-secondary);
}

.confidence {
  margin-left: auto;
  font-family: var(--font-mono);
  font-size: 13px;
  color: var(--text-secondary);
}

.conclusion {
  font-size: 15px;
  line-height: 1.7;
  margin-bottom: 16px;
}

.action-box {
  background: var(--bg-primary);
  border-radius: 10px;
  padding: 16px;
}

.action-box strong {
  color: var(--gold);
  display: block;
  margin-bottom: 8px;
}

.action-box code {
  display: inline-block;
  margin-top: 10px;
  font-family: var(--font-mono);
  font-size: 12px;
  background: var(--bg-elevated);
  padding: 4px 10px;
  border-radius: 6px;
  color: var(--green);
}
</style>
