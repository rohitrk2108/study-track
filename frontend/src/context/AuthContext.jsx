import { createContext, useCallback, useContext, useEffect, useState } from 'react'
import api from '../api/client'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  const refreshUser = useCallback(async () => {
    const token = localStorage.getItem('studytrack_token')
    if (!token) {
      setUser(null)
      setLoading(false)
      return
    }
    try {
      const res = await api.get('/auth/me')
      setUser(res.data)
    } catch {
      localStorage.removeItem('studytrack_token')
      setUser(null)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    refreshUser()
  }, [refreshUser])

  const login = async (email, password) => {
    const res = await api.post('/auth/login', { email, password })
    localStorage.setItem('studytrack_token', res.data.access_token)
    setUser(res.data.user)
    return res.data.user
  }

  const register = async (payload) => {
    const res = await api.post('/auth/register', payload)
    localStorage.setItem('studytrack_token', res.data.access_token)
    setUser(res.data.user)
    return res.data.user
  }

  const loginDemo = async () => {
    const res = await api.post('/auth/demo')
    localStorage.setItem('studytrack_token', res.data.access_token)
    setUser(res.data.user)
    return res.data.user
  }

  const updateProfile = async (payload) => {
    const res = await api.put('/auth/profile', payload)
    setUser(res.data)
    return res.data
  }

  const logout = () => {
    localStorage.removeItem('studytrack_token')
    setUser(null)
  }

  return (
    <AuthContext.Provider
      value={{ user, loading, login, register, loginDemo, updateProfile, logout, refreshUser }}
    >
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  return useContext(AuthContext)
}
