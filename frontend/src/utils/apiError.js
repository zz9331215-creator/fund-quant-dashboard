export function formatApiError(err, fallback = 'Request failed') {
  if (!err) return fallback
  if (err.code === 'ECONNABORTED' || err.message?.includes('timeout')) {
    return 'Request timed out - backend may still be loading macro data'
  }
  if (!err.response) {
    return 'Backend offline - start backend/run.py or start.bat'
  }
  const status = err.response.status
  const detail = err.response.data?.detail
  if (typeof detail === 'string') return detail
  if (status === 422) return 'Invalid request parameters'
  if (status >= 500) return detail || 'Server error - try again later'
  return fallback
}
