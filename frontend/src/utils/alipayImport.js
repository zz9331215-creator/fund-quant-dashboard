/** Parse pasted Alipay / spreadsheet text into fund rows. */

function parseNumber(raw) {
  if (raw == null || raw === '') return null
  const s = String(raw).replace(/[,£¬%£¥]/g, '').replace(/\+/g, '').trim()
  const n = Number(s)
  return Number.isFinite(n) ? Math.round(n * 100) / 100 : null
}

function extractCode(line) {
  const m = line.match(/\b(\d{6})\b/)
  return m ? m[1] : null
}

function extractNumbers(line) {
  const matches = line.match(/[-+]?\d+(?:\.\d+)?/g) || []
  return matches.map(parseNumber).filter((n) => n != null)
}

/**
 * Supported paste formats (one fund per line):
 * - 008282,736.96,32.47,256.96,55.86
 * - 008282 736.96 32.47 256.96 55.86
 * - tab-separated with optional name column
 */
export function parseAlipayPaste(text, existingFunds = []) {
  const byCode = Object.fromEntries((existingFunds || []).map((f) => [f.code, f]))
  const rows = []
  const lines = String(text || '').split(/\r?\n/).map((l) => l.trim()).filter(Boolean)

  for (const line of lines) {
    const code = extractCode(line)
    if (!code) continue

    const parts = line.includes('\t') ? line.split('\t') : line.split(/[,£¬\s]+/)
    const nums = extractNumbers(line).filter((n) => Math.abs(n) >= 0.0001 || n === 0)

    let market_value = null
    let daily_pnl = null
    let holding_pnl = null
    let holding_pnl_pct = null

    if (parts.length >= 5) {
      const tail = parts.slice(-4).map(parseNumber)
      ;[market_value, daily_pnl, holding_pnl, holding_pnl_pct] = tail
    } else if (nums.length >= 4) {
      const codeNum = Number(code)
      const filtered = nums.filter((n) => n !== codeNum)
      if (filtered.length >= 4) {
        ;[market_value, daily_pnl, holding_pnl, holding_pnl_pct] = filtered.slice(-4)
      } else if (filtered.length === 3) {
        ;[market_value, daily_pnl, holding_pnl] = filtered
      }
    } else if (nums.length === 2) {
      ;[market_value, daily_pnl] = nums
    }

    const prev = byCode[code] || {}
    let name = prev.name || ''
    if (parts.length > 1 && !/^\d/.test(parts[1])) {
      name = parts[1]
    }

    rows.push({
      code,
      name: name || code,
      category: prev.category || 'qdii',
      market_value,
      daily_pnl,
      holding_pnl,
      holding_pnl_pct,
      cumulative_pnl: prev.cumulative_pnl ?? null,
    })
  }
  return rows
}

export function formatSyncTime(iso, locale = 'zh') {
  if (!iso) return ''
  try {
    const d = new Date(iso)
    if (Number.isNaN(d.getTime())) return iso.slice(0, 16).replace('T', ' ')
    return d.toLocaleString(locale === 'zh' ? 'zh-CN' : 'en-US', {
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit',
    })
  } catch {
    return iso
  }
}
