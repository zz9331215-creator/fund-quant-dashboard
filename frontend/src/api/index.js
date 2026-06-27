import axios from 'axios'
import { locale } from '../i18n'

const api = axios.create({
  baseURL: '/api',
  timeout: 180000,
})

function currentLang() {
  return locale.value === 'en' ? 'en' : 'zh'
}

function isRetryable(error) {
  if (!error.response) return true
  const status = error.response.status
  return status >= 502 && status <= 504
}

export async function withRetry(fn, retries = 2, delayMs = 1500) {
  let lastError
  for (let attempt = 0; attempt <= retries; attempt += 1) {
    try {
      return await fn()
    } catch (err) {
      lastError = err
      if (attempt >= retries || !isRetryable(err)) throw err
      await new Promise((r) => setTimeout(r, delayMs * (attempt + 1)))
    }
  }
  throw lastError
}

export function checkHealth() {
  return api.get('/health', {
    params: { lang: currentLang() },
    timeout: 8000,
  })
}

export function analyzeFund(fundCode, portfolioCodes = [], holdings = []) {
  return withRetry(() => api.post('/analyze', {
    fund_code: fundCode,
    portfolio_codes: portfolioCodes,
    holdings,
    lang: currentLang(),
  }))
}

export function getScenarios() {
  return api.get('/scenarios', { params: { lang: currentLang() } })
}

export function getMacroEmailStatus() {
  return api.get('/macro/email/status', { timeout: 8000 })
}

export function getMacroAlerts(days = 1) {
  return api.get('/macro/alerts', {
    params: { days, lang: currentLang() },
    timeout: 30000,
  })
}

export function sendMacroDigestEmail(toEmail, fundCode, portfolioFunds = []) {
  return withRetry(() => api.post('/macro/email/send', {
    to_email: toEmail,
    fund_code: fundCode,
    portfolio_funds: portfolioFunds,
    lang: currentLang(),
  }, { timeout: 120000 }))
}

export function getMacroIntel(fundCode, portfolioFunds = [], force = false) {
  return withRetry(() => api.post('/macro/intel', {
    fund_code: fundCode,
    portfolio_funds: portfolioFunds,
    lang: currentLang(),
    force_refresh: force,
  }, {
    timeout: 120000,
  }))
}

export function getPortfolioPresets() {
  return api.get('/portfolio/presets')
}

export function getPortfolioHoldings() {
  return api.get('/portfolio/holdings')
}

export function getPortfolioAllocation(funds) {
  return api.post('/portfolio/allocation', {
    funds,
    lang: currentLang(),
  })
}

export function refreshHoldingsDaily(funds, force = false) {
  return withRetry(() => api.post('/portfolio/holdings/refresh-daily', { funds, force }))
}

export function syncAlipayHoldings(funds, imported) {
  return api.post('/portfolio/holdings/sync-alipay', { funds, imported })
}

export function runStressTest(fundCodes, scenario) {
  return withRetry(() => api.post('/stress-test', {
    fund_codes: fundCodes,
    scenario,
    lang: currentLang(),
  }))
}

export default api
