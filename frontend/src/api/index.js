import axios from 'axios'
import { locale } from '../i18n'

const api = axios.create({
  baseURL: '/api',
  timeout: 180000,
})

function currentLang() {
  return locale.value === 'en' ? 'en' : 'zh'
}

export function analyzeFund(fundCode, portfolioCodes = [], holdings = []) {
  return api.post('/analyze', {
    fund_code: fundCode,
    portfolio_codes: portfolioCodes,
    holdings,
    lang: currentLang(),
  })
}

export function getScenarios() {
  return api.get('/scenarios', { params: { lang: currentLang() } })
}

export function getPortfolioPresets() {
  return api.get('/portfolio/presets')
}

export function getPortfolioHoldings() {
  return api.get('/portfolio/holdings')
}

export function savePortfolioHoldings(funds) {
  return api.put('/portfolio/holdings', { funds })
}

export function refreshHoldingsDaily(funds, force = false) {
  return api.post('/portfolio/holdings/refresh-daily', { funds, force })
}

export function syncAlipayHoldings(funds, imported) {
  return api.post('/portfolio/holdings/sync-alipay', { funds, imported })
}

export function runStressTest(fundCodes, scenario) {
  return api.post('/stress-test', {
    fund_codes: fundCodes,
    scenario,
    lang: currentLang(),
  })
}

export function checkOverlap(fundCodes) {
  return api.post('/portfolio/overlap', {
    fund_codes: fundCodes,
    lang: currentLang(),
  })
}

export default api
