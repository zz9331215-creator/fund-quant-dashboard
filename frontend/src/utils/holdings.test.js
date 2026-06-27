import { describe, expect, it } from 'vitest'
import { normalizeFund } from './holdings.js'

describe('normalizeFund', () => {
  it('normalizes numeric fields', () => {
    const f = normalizeFund({
      code: ' 008282 ',
      name: 'Test',
      market_value: '123.456',
      daily_pnl: null,
    })
    expect(f.code).toBe('008282')
    expect(f.market_value).toBe(123.46)
    expect(f.daily_pnl).toBeNull()
  })
})
