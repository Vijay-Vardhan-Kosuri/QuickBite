import { useDispatch, useSelector } from 'react-redux'
import type { AppDispatch, RootState } from '../store'

export const useAppDispatch = () => useDispatch<AppDispatch>()
export const useAppSelector = <T>(selector: (state: RootState) => T) => useSelector(selector)

export function useAuth() {
  const { user, isAuthenticated, loading, error } = useAppSelector((s) => s.auth)
  const hasPermission = (perm: string): boolean => {
    if (!user) return false
    if (user.is_superuser) return true
    return user.permissions.includes(perm)
  }
  const hasRole = (slug: string): boolean => {
    if (!user) return false
    if (user.is_superuser && slug === 'super_admin') return true
    return user.roles.some((r) => r.slug === slug)
  }
  return { user, isAuthenticated, loading, error, hasPermission, hasRole }
}
