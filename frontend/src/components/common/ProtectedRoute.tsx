import React from 'react'
import { Navigate } from 'react-router-dom'
import { useAuth } from '../../hooks/useAuth'
import { LoadingSpinner } from './Card'

interface ProtectedRouteProps {
  children: React.ReactNode
  requiredPermission?: string
  allowedRoles?: string[]
}

export const ProtectedRoute: React.FC<ProtectedRouteProps> = ({
  children,
  requiredPermission,
  allowedRoles,
}) => {
  const { isAuthenticated, user, loading, hasPermission, hasRole } = useAuth()

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />
  }
  if (loading && !user) {
    return <LoadingSpinner label="Verifying session..." />
  }
  if (user) {
    if (requiredPermission && !hasPermission(requiredPermission)) {
      return <Navigate to="/" replace />
    }
    if (allowedRoles && allowedRoles.length > 0 && !user.is_superuser) {
      const ok = allowedRoles.some((r) => hasRole(r))
      if (!ok) return <Navigate to="/" replace />
    }
  }
  return <>{children}</>
}
