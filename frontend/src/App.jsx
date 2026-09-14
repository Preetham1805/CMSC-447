import { useEffect, useState } from 'react'
import { api, getToken, setToken } from './api.js'
import Login from './components/Login.jsx'
import Dashboard from './components/Dashboard.jsx'

export default function App() {
  const [user, setUser] = useState(null)
  const [checking, setChecking] = useState(Boolean(getToken()))

  useEffect(() => {
    if (!getToken()) return
    api('/auth/me')
      .then(setUser)
      .catch(() => setToken(null))
      .finally(() => setChecking(false))
  }, [])

  if (checking) return <div className="center-screen">Checking session…</div>
  if (!user) return <Login onLogin={setUser} />

  return <Dashboard user={user} onLogout={() => { setToken(null); setUser(null) }} />
}
