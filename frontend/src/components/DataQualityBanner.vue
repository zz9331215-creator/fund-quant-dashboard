<template>
  <div v-if="messages.length" class="dq-banner" :class="level">
    <span class="dq-title">{{ title }}</span>
    <ul>
      <li v-for="(msg, i) in messages" :key="i">{{ msg }}</li>
    </ul>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useI18n } from '../i18n'

const props = defineProps({
  dataQuality: { type: Object, default: () => ({}) },
})

const { t } = useI18n()

const level = computed(() => props.dataQuality?.level || 'ok')

const messages = computed(() => {
  const warnings = props.dataQuality?.warnings || []
  const map = {
    nav_mock: t('app.dqNavMock'),
    holdings_mock: t('app.dqHoldingsMock'),
    holdings_qdii_proxy: t('app.dqHoldingsQdiiProxy'),
    value_estimated: t('app.dqValueEstimated'),
  }
  return warnings.map((w) => map[w]).filter(Boolean)
})

const title = computed(() => {
  if (level.value === 'critical') return t('app.dqTitleCritical')
  if (level.value === 'warn') return t('app.dqTitleWarn')
  return ''
})
</script>

<style scoped>
.dq-banner {
  border-radius: 8px;
  padding: 12px 16px;
  margin-bottom: 16px;
  font-size: 13px;
}

.dq-banner.warn {
  background: rgba(245, 158, 11, 0.12);
  border: 1px solid rgba(245, 158, 11, 0.35);
  color: var(--gold);
}

.dq-banner.critical {
  background: rgba(239, 68, 68, 0.12);
  border: 1px solid rgba(239, 68, 68, 0.35);
  color: var(--red);
}

.dq-title {
  font-weight: 600;
  display: block;
  margin-bottom: 6px;
}

.dq-banner ul {
  margin: 0;
  padding-left: 18px;
}

.dq-banner li {
  margin: 2px 0;
}
</style>
