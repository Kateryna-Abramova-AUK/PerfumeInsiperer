// The shortlist response issues the visitor cookie when the browser has none. Tabs that load at the
// same time would otherwise each receive a different visitor and a save could land on the one that
// is later overwritten. A same-origin Web Lock lets one tab establish the cookie before the next asks.
export function withVisitorLock(signal, task) {
  const locks = globalThis.navigator?.locks
  return locks ? locks.request('scent-mood-visitor', { signal }, task) : task()
}

export async function api(path, { method = 'GET', query, body, signal } = {}) {
  const params = new URLSearchParams()
  for (const [key, value] of Object.entries(query ?? {})) {
    if (value?.length) params.set(key, Array.isArray(value) ? value.join(',') : value)
  }
  const response = await fetch('/api/' + path + (params.size ? '?' + params : ''), {
    method,
    signal,
    ...(body !== undefined && {
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    }),
  })
  if (!response.ok) {
    const detail = await response.json().catch(() => ({}))
    throw new Error(detail.detail || 'The fragrance service is unavailable. Please try again.')
  }
  return response.status === 204 ? undefined : response.json()
}
