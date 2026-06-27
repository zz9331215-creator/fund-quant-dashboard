<template>
  <div class="error-toast">
    <span class="msg">{{ message }}</span>
    <div class="actions">
      <button v-if="canRetry" type="button" class="retry-btn" @click="$emit('retry')">
        {{ t('app.retry') }}
      </button>
      <button type="button" class="dismiss-btn" :aria-label="t('app.dismiss')" @click="$emit('dismiss')">&times;</button>
    </div>
  </div>
</template>

<script setup>
import { useI18n } from '../i18n'

defineProps({
  message: { type: String, required: true },
  canRetry: { type: Boolean, default: false },
})

defineEmits(['dismiss', 'retry'])

const { t } = useI18n()
</script>

<style scoped>
.error-toast {
  position: fixed;
  bottom: 24px;
  right: 24px;
  background: var(--red);
  color: #fff;
  padding: 12px 16px;
  border-radius: 8px;
  font-size: 14px;
  z-index: 100;
  display: flex;
  align-items: center;
  gap: 12px;
  max-width: min(420px, calc(100vw - 48px));
}

.msg {
  flex: 1;
  line-height: 1.4;
}

.actions {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-shrink: 0;
}

.retry-btn,
.dismiss-btn {
  border: 1px solid rgba(255, 255, 255, 0.5);
  background: rgba(255, 255, 255, 0.15);
  color: #fff;
  border-radius: 6px;
  cursor: pointer;
  font-size: 12px;
  padding: 4px 10px;
}

.dismiss-btn {
  padding: 2px 8px;
  font-size: 16px;
  line-height: 1;
}

.retry-btn:hover,
.dismiss-btn:hover {
  background: rgba(255, 255, 255, 0.25);
}
</style>
