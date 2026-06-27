import { describe, expect, it, beforeEach } from 'vitest'
import { getRecentFunds, pushRecentFund, removeRecentFund } from './fundHistory.js'

describe('fundHistory', () => {
  const store = {}

  beforeEach(() => {
    Object.keys(store).forEach((k) => delete store[k])
    global.localStorage = {
      getItem: (k) => (k in store ? store[k] : null),
      setItem: (k, v) => { store[k] = String(v) },
      removeItem: (k) => { delete store[k] },
      clear: () => Object.keys(store).forEach((k) => delete store[k]),
    }
  })

  it('stores and retrieves recent funds', () => {
    pushRecentFund('008282', 'Test Fund')
    pushRecentFund('014880', 'Robot ETF')
    const list = getRecentFunds()
    expect(list[0].code).toBe('014880')
    expect(list[1].code).toBe('008282')
  })

  it('deduplicates on push', () => {
    pushRecentFund('008282', 'A')
    pushRecentFund('014880', 'B')
    pushRecentFund('008282', 'A2')
    expect(getRecentFunds().map((f) => f.code)).toEqual(['008282', '014880'])
  })

  it('removes fund from history', () => {
    pushRecentFund('008282', 'A')
    removeRecentFund('008282')
    expect(getRecentFunds()).toEqual([])
  })
})
