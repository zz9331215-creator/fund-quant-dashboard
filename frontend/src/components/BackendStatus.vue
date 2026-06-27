<template>
  <span class="backend-status" :class="status" :title="title" @click="onClick">
    <span class="dot"></span>
    {{ label }}
  </span>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { checkHealth, withRetry } from '../api'
import { useI18n } from '../i18n'

const emit = defineEmits(['status-change'])

const { t } = useI18n()

const status = ref('checking')
const lastOk = ref(null)
const failCount = ref(0)
let timer = null

const label = computed(() => {
  if (status.value === 'online') return t('app.backendOnline')
  if (status.value === 'offline') return t('app.backendOffline')
  return t('app.backendChecking')
})

const title = computed(() => {
  if (status.value === 'offline') return t('app.backendOfflineHint')
  if (lastOk.value) return `${t('app.backendOnline')} - ${lastOk.value}`
  return label.value
})

async function ping() {
  try {
    await withRetry(() => checkHealth(), 1, 800)
    status.value = 'online'
    failCount.value = 0
    lastOk.value = new Date().toLocaleTimeString()
  } catch {
    failCount.value += 1
    status.value = failCount.value >= 2 ? 'offline' : 'checking'
  }
  emit('status-change', status.value)
}

function onClick() {
  if (status.value === 'offline') ping()
}

onMounted(() => {
  ping()
  timer = setInterval(ping, 20000)
})

onUnmounted(() => {
  if (timer) clearInterval(timer)
})
</script>

<style scoped>
.backend-status {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  padding: 4px 10px;
  border-radius: 999px;
  border: 1px solid var(--border);
  color: var(--text-secondary);
  white-space: nowrap;
  cursor: default;
}

.backend-status.offline {
  cursor: pointer;
}

.dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--text-secondary);
}

.backend-status.checking .dot {
  animation: pulse 1.2s ease-in-out infinite;
}

.backend-status.online {
  color: var(--green);
  border-color: rgba(34, 197, 94, 0.35);
}

.backend-status.online .dot {
  background: var(--green);
}

.backend-status.offline {
  color: var(--red);
  border-color: rgba(239, 68, 68, 0.35);
}

.backend-status.offline .dot {
  background: var(--red);
}

@keyframes pulse {
  0%, 100% { opacity: 0.4; }
  50% { opacity: 1; }
}
</style>
