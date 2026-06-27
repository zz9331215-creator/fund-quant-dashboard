/** Download helpers for portfolio and analysis exports. */

function downloadBlob(filename, content, mime) {
  const blob = new Blob([content], { type: mime })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  a.click()
  URL.revokeObjectURL(url)
}

export function exportHoldingsCsv(funds, filename = 'holdings.csv') {
  const headers = ['code', 'name', 'category', 'market_value', 'daily_pnl', 'holding_pnl', 'holding_pnl_pct']
  const lines = [headers.join(',')]
  for (const f of funds || []) {
    lines.push(headers.map((h) => {
      const v = f[h]
      if (v == null) return ''
      const s = String(v)
      return s.includes(',') ? `"${s.replace(/"/g, '""')}"` : s
    }).join(','))
  }
  downloadBlob(filename, '\ufeff' + lines.join('\n'), 'text/csv;charset=utf-8')
}

export function exportAnalysisJson(result, filename = 'analysis.json') {
  downloadBlob(filename, JSON.stringify(result, null, 2), 'application/json')
}

export function exportOverlapCsv(overlap, filename = 'overlap.csv') {
  const headers = ['fund_a', 'fund_b', 'similarity_pct', 'stock_code', 'stock_name', 'weight_a', 'weight_b']
  const lines = [headers.join(',')]
  for (const pair of overlap?.overlap_pairs || []) {
    const stocks = pair.shared_stocks?.length ? pair.shared_stocks : [null]
    for (const s of stocks) {
      lines.push([
        pair.fund_a_code,
        pair.fund_b_code,
        pair.similarity_pct,
        s?.stock_code || '',
        s?.stock_name ? `"${String(s.stock_name).replace(/"/g, '""')}"` : '',
        s?.weight_a ?? '',
        s?.weight_b ?? '',
      ].join(','))
    }
  }
  downloadBlob(filename, '\ufeff' + lines.join('\n'), 'text/csv;charset=utf-8')
}
