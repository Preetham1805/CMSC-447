const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000/api'

export function getToken() {
  return localStorage.getItem('retriever_token')
}

export function setToken(token) {
  if (token) localStorage.setItem('retriever_token', token)
  else localStorage.removeItem('retriever_token')
}

export async function api(path, options = {}) {
  const headers = new Headers(options.headers || {})
  const token = getToken()
  if (token) headers.set('Authorization', `Bearer ${token}`)
  if (options.body && !(options.body instanceof FormData)) {
    headers.set('Content-Type', 'application/json')
  }

  const response = await fetch(`${API_BASE}${path}`, { ...options, headers })
  if (!response.ok) {
    let detail = `Request failed (${response.status})`
    try {
      const data = await response.json()
      if (typeof data.detail === 'string') detail = data.detail
      else if (Array.isArray(data.detail)) {
        detail = data.detail.map(item => item.msg || 'Invalid field').join('; ')
      }
    } catch {
      // Keep fallback message.
    }
    throw new Error(detail)
  }
  return response.status === 204 ? null : response.json()
}

export async function login(email, password) {
  const form = new URLSearchParams()
  form.set('username', email)
  form.set('password', password)

  const response = await fetch(`${API_BASE}/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: form
  })

  if (!response.ok) throw new Error('Incorrect email or password')
  const data = await response.json()
  setToken(data.access_token)
  return data.user
}
