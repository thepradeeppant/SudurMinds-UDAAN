import { Navigate, Outlet, useLocation } from 'react-router'
import { useAccount } from '../services/auth'

export default function ProtectedRoute({role}) {
  const { user } = useAccount()
  const location = useLocation()
  if (user === undefined) return null
  if (!user) return <Navigate to="/login" replace state={{from:location.pathname+location.search}} />
  const allowed = !role || (role === 'admin' ? user.is_admin :
      user.memberships.some(m => m.role === role && m.status === 'active'))
  return allowed ? <Outlet /> : <Navigate to="/account" replace />
}
