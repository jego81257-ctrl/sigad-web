import { Navigate } from 'react-router-dom'
import { isAuthenticated } from '../services/api'
import { useAuth, canAccess } from '../context/AuthContext'

export default function ProtectedRoute({ children, roles }) {
  if (!isAuthenticated()) return <Navigate to="/login" replace />

  const { user, loading } = useAuth()
  if (loading) return null
  if (roles && !canAccess(user, roles)) return <Navigate to="/dashboard" replace />

  return children
}
