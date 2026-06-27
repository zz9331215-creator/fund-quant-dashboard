import { describe, expect, it, beforeEach } from 'vitest'
import { parseAlipayPaste } from './alipayImport.js'

describe('parseAlipayPaste', () => {
  it('parses comma-separated line', () => {
    const rows = parseAlipayPaste('008282,736.96,32.47,256.96,55.86')
    expect(rows).toHaveLength(1)
    expect(rows[0].code).toBe('008282')
    expect(rows[0].market_value).toBe(736.96)
    expect(rows[0].daily_pnl).toBe(32.47)
    expect(rows[0].holding_pnl).toBe(256.96)
    expect(rows[0].holding_pnl_pct).toBe(55.86)
  })

  it('merges with existing fund metadata', () => {
    const existing = [{ code: '008282', name: 'Test Fund', category: 'chip' }]
    const rows = parseAlipayPaste('008282,100,1,2,3', existing)
    expect(rows[0].name).toBe('Test Fund')
    expect(rows[0].category).toBe('chip')
  })

  it('returns empty for invalid input', () => {
    expect(parseAlipayPaste('')).toEqual([])
    expect(parseAlipayPaste('no codes here')).toEqual([])
  })
})
