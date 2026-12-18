async function fetchJson(path) {
  const response = await fetch(path, { headers: { Accept: 'application/json' } })
  if (!response.ok) {
    let message = `HTTP ${response.status}`
    try {
      const body = await response.json()
      if (body && body.error) message = body.error
    } catch (ignored) {
      // 后端未返回 JSON 时保留状态码
    }
    throw new Error(message)
  }
  return response.json()
}

export const getMeta = () => fetchJson('/api/dashboard/meta')
export const getSnapshot = () => fetchJson('/api/dashboard/snapshot')
export const getHealth = () => fetchJson('/api/health')
