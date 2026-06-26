<template>
  <div class="pyramid">
    <h3 class="section-title">{{ t('pyramid.title') }}</h3>
    <p class="section-sub">{{ t('pyramid.subtitle') }}</p>
    <div class="cards">
      <div
        v-for="(card, i) in cards"
        :key="i"
        class="card pyramid-card"
        :class="`status-${card.status}`"
      >
        <div class="card-head">
          <span class="card-title">{{ card.title }}</span>
          <span :class="['score', `status-${card.status}`]">
            {{ card.score }}{{ t('pyramid.scoreUnit') }}
          </span>
        </div>
        <div class="card-details">
          <span v-for="(val, key) in flatDetails(card.details)" :key="key" class="detail-tag">
            {{ formatDetailKey(key) }}: {{ val }}
          </span>
        </div>
        <p class="card-tip">{{ card.tip }}</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useI18n } from '../i18n'

defineProps({
  cards: { type: Array, default: () => [] },
})

const { t } = useI18n()

function formatDetailKey(key) {
  return t(`detailKeys.${key}`) !== `detailKeys.${key}` ? t(`detailKeys.${key}`) : key
}

function flatDetails(details) {
  const out = {}
  for (const [k, v] of Object.entries(details || {})) {
    if (Array.isArray(v)) {
      out[k] = v.length ? v.join('; ') : t('pyramid.none')
    } else if (typeof v === 'boolean') {
      out[k] = v ? t('pyramid.yes') : t('pyramid.no')
    } else {
      out[k] = v
    }
  }
  return out
}
</script>

<style scoped>
.section-title {
  font-size: 18px;
  margin-bottom: 4px;
}

.section-sub {
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 16px;
}

.cards {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.pyramid-card {
  border-left: 3px solid var(--border);
  transition: border-color 0.2s;
}

.pyramid-card.status-pass { border-left-color: var(--green); }
.pyramid-card.status-warn { border-left-color: var(--gold); }
.pyramid-card.status-fail { border-left-color: var(--red); }

.card-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.card-title {
  font-weight: 600;
  font-size: 14px;
}

.score {
  font-family: var(--font-mono);
  font-weight: 600;
  font-size: 18px;
}

.card-details {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 8px;
}

.detail-tag {
  font-size: 11px;
  font-family: var(--font-mono);
  background: var(--bg-elevated);
  padding: 3px 8px;
  border-radius: 6px;
  color: var(--text-secondary);
}

.card-tip {
  font-size: 12px;
  color: var(--gold);
  font-style: italic;
}
</style>
