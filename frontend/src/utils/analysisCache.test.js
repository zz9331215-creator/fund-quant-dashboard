import { describe, expect, it, beforeEach, vi } from 'vitest'
import {
  buildAnalysisCacheKey,
  getCachedAnalysis,
  setCachedAnalysis,
  clearAnalysisCache,
} from './analysisCache.js'

describe('analysisCache', () => {
  const store = {}

  beforeEach(() => {
    Object.keys(store).forEach((k) => delete store[k])
    global.sessionStorage = {
      getItem: (k) => (k in store ? store[k] : null),
      setItem: (k, v) => { store[k] = String(v) },
      removeItem: (k) => { delete store[k] },
    }
    clearAnalysisCache()
    vi.useFakeTimers()
    vi.setSystemTime(new Date('2026-06-26T10:00:00Z'))
  })

  it('builds stable cache keys', () => {
    const key1 = buildAnalysisCacheKey('008282', ['014880', '270042'], [{ code: '008282', market_value: 100 }], 'zh')
    const key2 = buildAnalysisCacheKey('008282', ['270042', '014880'], [{ code: '008282', market_value: 100 }], 'zh')
    expect(key1).toBe(key2)
  })

  it('stores and retrieves analysis data', () => {
    const key = buildAnalysisCacheKey('008282', [], [], 'zh')
    setCachedAnalysis(key, { fund_code: '008282', alpha_score: 70 })
    const cached = getCachedAnalysis(key)
    expect(cached.data.alpha_score).toBe(70)
  })

  it('expires entries after TTL', () => {
    const key = buildAnalysisCacheKey('008282', [], [], 'zh')
    setCachedAnalysis(key, { fund_code: '008282' })
    vi.setSystemTime(new Date('2026-06-26T11:00:00Z'))
    expect(getCachedAnalysis(key)).toBeNull()
  })
})
