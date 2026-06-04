import { createContext, useContext, useState, useEffect } from 'react'
import { fetchMe, getUser, clearAuth, isAuthenticated } from '../services/api'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(getUser())
  const [loading, setLoading] = useState(isAuthenticated())

  useEffect(() => {
    if (isAuthenticated()) {
      fetchMe()
        .then(setUser)
        .catch(() => { clearAuth(); setUser(null) })
        .finally(() => setLoading(false))
    } else {
      setLoading(false)
    }
  }, [])

  const logout = () => {
    clearAuth()
    setUser(null)
    window.location.href = '/login'
  }

  return (
    <AuthContext.Provider value={{ user, setUser, loading, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  return useContext(AuthContext)
}

export function canAccess(user, roles) {
  if (!user) return false
  if (user.rol === 'admin') return true
  return roles.includes(user.rol)
}
