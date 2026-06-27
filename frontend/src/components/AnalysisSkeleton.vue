<template>
  <div class="analysis-skeleton">
    <div class="sk-card sk-header">
      <div class="sk-line sk-title"></div>
      <div class="sk-line sk-sub"></div>
      <div class="sk-score"></div>
    </div>
    <div class="sk-metrics">
      <div v-for="i in 3" :key="i" class="sk-card sk-metric"></div>
    </div>
    <div class="sk-gauges">
      <div v-for="i in 3" :key="i" class="sk-card sk-gauge"></div>
    </div>
    <p class="sk-hint">{{ t('app.analyzingHint') }}</p>
  </div>
</template>

<script setup>
import { useI18n } from '../i18n'

const { t } = useI18n()
</script>

<style scoped>
.analysis-skeleton {
  margin-bottom: 20px;
}

.sk-card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 20px;
}

.sk-header {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  align-items: center;
  margin-bottom: 16px;
}

.sk-line {
  height: 14px;
  border-radius: 6px;
  background: linear-gradient(90deg, var(--bg-elevated) 25%, var(--border) 50%, var(--bg-elevated) 75%);
  background-size: 200% 100%;
  animation: shimmer 1.4s infinite;
}

.sk-title {
  width: 220px;
  height: 22px;
}

.sk-sub {
  width: 80px;
}

.sk-score {
  margin-left: auto;
  width: 72px;
  height: 72px;
  border-radius: 50%;
  background: linear-gradient(90deg, var(--bg-elevated) 25%, var(--border) 50%, var(--bg-elevated) 75%);
  background-size: 200% 100%;
  animation: shimmer 1.4s infinite;
}

.sk-metrics {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
  margin-bottom: 16px;
}

.sk-metric {
  height: 88px;
}

.sk-gauges {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
}

.sk-gauge {
  height: 200px;
}

.sk-hint {
  text-align: center;
  font-size: 12px;
  color: var(--text-secondary);
  margin-top: 16px;
}

@keyframes shimmer {
  0% { background-position: 200% 0; }
  100% { background-position: -200% 0; }
}

@media (max-width: 900px) {
  .sk-metrics,
  .sk-gauges {
    grid-template-columns: 1fr;
  }
}
</style>
