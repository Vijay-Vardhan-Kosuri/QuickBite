import React from 'react'
import { Link, NavLink, Outlet, useNavigate } from 'react-router-dom'
import {
  LayoutDashboard,
  Store,
  UtensilsCrossed,
  ChefHat,
  Truck,
  ShieldCheck,
  DollarSign,
  Headphones,
  Tag,
  Package,
  FileText,
  Settings,
  LogOut,
  ArrowLeft,
} from 'lucide-react'
import { useAppDispatch, useAuth } from '../../hooks/useAuth'
import { logoutUser } from '../../store/authSlice'

interface NavItem {
  to: string
  label: string
  icon: React.ReactNode
  permission?: string
  roles?: string[]
}

export const DashboardLayout: React.FC = () => {
  const { user, hasPermission, hasRole } = useAuth()
  const dispatch = useAppDispatch()
  const navigate = useNavigate()

  const navItems: NavItem[] = [
    { to: '/dashboard', label: 'Overview', icon: <LayoutDashboard className="w-4 h-4" /> },
    { to: '/dashboard/restaurant', label: 'Restaurant & Branches', icon: <Store className="w-4 h-4" />, permission: 'restaurant.update' },
    { to: '/dashboard/menus', label: 'Menus & Items', icon: <UtensilsCrossed className="w-4 h-4" />, permission: 'menu.manage' },
    { to: '/dashboard/restaurant-orders', label: 'Restaurant Orders', icon: <FileText className="w-4 h-4" />, permission: 'order.update' },
    { to: '/dashboard/inventory', label: 'Inventory', icon: <Package className="w-4 h-4" />, permission: 'inventory.manage' },
    { to: '/dashboard/kitchen', label: 'Kitchen Queue', icon: <ChefHat className="w-4 h-4" />, permission: 'kitchen.view' },
    { to: '/dashboard/delivery', label: 'Delivery Hub', icon: <Truck className="w-4 h-4" />, roles: ['delivery_partner', 'delivery_manager', 'operations_manager', 'super_admin', 'platform_admin'] },
    { to: '/dashboard/finance', label: 'Finance & Refunds', icon: <DollarSign className="w-4 h-4" />, permission: 'finance.manage' },
    { to: '/dashboard/support', label: 'Support & Complaints', icon: <Headphones className="w-4 h-4" />, permission: 'support.manage' },
    { to: '/dashboard/marketing', label: 'Coupons & Promos', icon: <Tag className="w-4 h-4" />, permission: 'coupon.manage' },
    { to: '/dashboard/rbac', label: 'RBAC & Users', icon: <ShieldCheck className="w-4 h-4" />, permission: 'rbac.manage' },
    { to: '/dashboard/audit', label: 'Audit Logs', icon: <FileText className="w-4 h-4" />, permission: 'audit.read' },
    { to: '/dashboard/settings', label: 'Platform Settings', icon: <Settings className="w-4 h-4" />, permission: 'settings.manage' },
  ]

  const visibleNav = navItems.filter((item) => {
    if (user?.is_superuser) return true
    if (item.permission) return hasPermission(item.permission)
    if (item.roles) return item.roles.some((r) => hasRole(r))
    return true
  })

  const handleLogout = async () => {
    await dispatch(logoutUser())
    navigate('/login')
  }

  return (
    <div className="min-h-screen flex bg-[#FAF8F5]">
      <aside className="w-64 shrink-0 bg-[#1E1B18] text-white flex flex-col fixed inset-y-0 left-0 z-30">
        <div className="h-16 px-5 flex items-center justify-between border-b border-white/10">
          <span className="font-bold text-lg tracking-tight">QuickBite Ops</span>
          <Link to="/" className="text-xs text-white/70 hover:text-white flex items-center gap-1">
            <ArrowLeft className="w-3.5 h-3.5" /> Store
          </Link>
        </div>

        <nav className="flex-1 overflow-y-auto p-3 space-y-1">
          {visibleNav.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.to === '/dashboard'}
              className={({ isActive }) =>
                `flex items-center gap-2.5 px-3 py-2 rounded-lg text-sm transition-colors ${
                  isActive ? 'bg-[#C84B31] text-white font-medium' : 'text-white/75 hover:bg-white/10 hover:text-white'
                }`
              }
            >
              {item.icon}
              <span>{item.label}</span>
            </NavLink>
          ))}
        </nav>

        <div className="p-4 border-t border-white/10">
          <p className="text-xs font-medium truncate">{user?.full_name}</p>
          <p className="text-[11px] text-white/60 truncate">{user?.roles?.[0]?.name || 'User'}</p>
          <button
            type="button"
            onClick={handleLogout}
            className="mt-3 w-full flex items-center justify-center gap-2 px-3 py-1.5 rounded-lg bg-white/10 hover:bg-white/20 text-xs"
          >
            <LogOut className="w-3.5 h-3.5" /> Sign out
          </button>
        </div>
      </aside>

      <div className="flex-1 ml-64 min-h-screen overflow-y-auto p-6">
        <Outlet />
      </div>
    </div>
  )
}
