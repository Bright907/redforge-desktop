import React, { useState } from 'react'
import Chat from './Chat'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export default function App() {
  const [token, setToken] = useState(localStorage.getItem('adaptiva_token') || '')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [mode, setMode] = useState('login')
  const [error, setError] = useState('')

  async function authSubmit(e) {
    e.preventDefault()
    setError('')
    const endpoint = mode === 'login' ? '/auth/login' : '/auth/register'
    const headers = {}
    let body

    if (mode === 'login') {
      headers['Content-Type'] = 'application/x-www-form-urlencoded'
      body = new URLSearchParams({ username: email, password })
    } else {
      headers['Content-Type'] = 'application/json'
      body = JSON.stringify({ email, password })
    }

    const res = await fetch(`${API_URL}${endpoint}`, {
      method: 'POST',
      headers,
      body,
    })

    if (!res.ok) {
      setError('Authentication failed. Check credentials and try again.')
      return
    }

    const data = await res.json()
    localStorage.setItem('adaptiva_token', data.access_token)
    setToken(data.access_token)
  }

  if (!token) {
    return (
      <div className="auth-shell">
        <div className="auth-card">
          <h1>ADAPTIVA</h1>
          <p>Adaptive intelligence platform</p>
          <form onSubmit={authSubmit}>
            <input type="email" placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} required />
            <input type="password" placeholder="Password" value={password} onChange={(e) => setPassword(e.target.value)} required />
            {error && <div className="error">{error}</div>}
            <button type="submit">{mode === 'login' ? 'Sign in' : 'Create account'}</button>
          </form>
          <button className="link" onClick={() => setMode(mode === 'login' ? 'register' : 'login')}>
            {mode === 'login' ? 'Need an account? Register' : 'Already have an account? Login'}
          </button>
        </div>
      </div>
    )
  }

  return <Chat apiUrl={API_URL} token={token} onLogout={() => { localStorage.removeItem('adaptiva_token'); setToken('') }} />
}
