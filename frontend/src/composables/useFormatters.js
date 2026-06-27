import { computed } from 'vue'
import { locale } from '../i18n'

export function useFormatters() {
  const moneyLocale = computed(() => (locale.value === 'en' ? 'en-US' : 'zh-CN'))

  function formatMoney(n) {
    if (n == null || Number.isNaN(Number(n))) return '--'
    return Number(n).toLocaleString(moneyLocale.value, {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    })
  }

  function formatSignedMoney(n) {
    if (n == null || Number.isNaN(Number(n))) return '--'
    const v = Number(n)
    const prefix = v > 0 ? '+' : ''
    return prefix + formatMoney(v)
  }

  function formatPct(n) {
    if (n == null || Number.isNaN(Number(n))) return '--'
    const v = Number(n)
    const prefix = v > 0 ? '+' : ''
    return `${prefix}${v.toFixed(2)}%`
  }

  function pnlClass(n) {
    if (n == null || Number(n) === 0) return 'neutral'
    return Number(n) > 0 ? 'up' : 'down'
  }

  return { formatMoney, formatSignedMoney, formatPct, pnlClass }
}
