const DEFAULT_BASE_URL = ''

export function getApiBaseUrl() {
  return import.meta.env.VITE_API_URL || DEFAULT_BASE_URL
}

export async function apiRequest(path, options = {}) {
  const baseUrl = getApiBaseUrl()
  const response = await fetch(`${baseUrl}${path}`, options)
  if (!response.ok) {
    const message = await response.text()
    throw new Error(message || 'Request failed')
  }
  if (response.status === 204) {
    return null
  }
  return response.json()
}
