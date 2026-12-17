import React, { useEffect, useState } from 'react'
import { Link, Outlet, useNavigate } from 'react-router-dom'
import { ShoppingBag, Bell, User as UserIcon, Heart, ClipboardList, HelpCircle, LogOut, LayoutDashboard, Utensils } from 'lucide-react'
import { useAppDispatch, useAppSelector, useAuth } from '../../hooks/useAuth'
import { fetchCart } from '../../store/cartSlice'
import { logoutUser } from '../../store/authSlice'
import { notificationApi } from '../../api/endpoints'
import type { NotificationItem } from '../../types'

export const CustomerLayout: React.FC = () => {
  const { user, isAuthenticated } = useAuth()
  const cartSummary = useAppSelector((s) => s.cart.summary)
  const dispatch = useAppDispatch()
  const navigate = useNavigate()
  const [notifs, setNotifs] = useState<NotificationItem[]>([])
  const [showNotifs, setShowNotifs] = useState(false)

  useEffect(() => {
    if (isAuthenticated) {
      dispatch(fetchCart())
      notificationApi.list().then((res) => setNotifs(res.data.results || [])).catch(() => {})
    }
  }, [isAuthenticated, dispatch])

  const unreadCount = notifs.filter((n) => !n.is_read).length

  const handleLogout = async () => {
    await dispatch(logoutUser())
    navigate('/login')
  }

  const isStaffOrPartner = user?.roles?.some((r) => r.slug !== 'customer') || user?.is_superuser

  return (
    <div className="min-h-screen flex flex-col bg-[#FAF8F5]">
      <header className="sticky top-0 z-30 bg-white border-b border-[#E8E1D9]">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-4">
          <Link to="/" className="flex items-center gap-2.5">
            <span className="w-9 h-9 rounded-lg bg-[#C84B31] text-white flex items-center justify-center">
              <Utensils className="w-5 h-5" />
            </span>
            <span className="text-lg font-bold tracking-tight text-[#1E1B18]">QuickBite</span>
          </Link>

          <nav className="flex items-center gap-2 sm:gap-4">
            {isAuthenticated ? (
              <>
                {isStaffOrPartner && (
                  <Link
                    to="/dashboard"
                    className="hidden sm:inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm font-medium bg-[#F3EFEA] text-[#1E1B18] hover:bg-[#E8E1D9]"
                  >
                    <LayoutDashboard className="w-4 h-4" />
                    Workspace
                  </Link>
                )}
                <Link to="/orders" className="p-2 rounded-lg text-[#4A433D] hover:bg-[#F3EFEA]" title="My Orders">
                  <ClipboardList className="w-5 h-5" />
                </Link>
                <Link to="/favorites" className="p-2 rounded-lg text-[#4A433D] hover:bg-[#F3EFEA]" title="Favorites">
                  <Heart className="w-5 h-5" />
                </Link>
                <Link to="/support" className="p-2 rounded-lg text-[#4A433D] hover:bg-[#F3EFEA]" title="Support">
                  <HelpCircle className="w-5 h-5" />
                </Link>

                <div className="relative">
                  <button
                    type="button"
                    onClick={() => setShowNotifs((v) => !v)}
                    className="p-2 rounded-lg text-[#4A433D] hover:bg-[#F3EFEA] relative"
                    aria-label="Notifications"
                  >
                    <Bell className="w-5 h-5" />
                    {unreadCount > 0 && (
                      <span className="absolute top-1 right-1 w-4 h-4 text-[10px] font-bold bg-[#C84B31] text-white rounded-full flex items-center justify-center">
                        {unreadCount}
                      </span>
                    )}
                  </button>
                  {showNotifs && (
                    <div className="absolute right-0 mt-2 w-80 bg-white border border-[#E8E1D9] rounded-xl shadow-lg p-3 z-40">
                      <div className="flex items-center justify-between pb-2 border-b border-[#E8E1D9]">
                        <span className="text-sm font-semibold">Notifications</span>
                        <button
                          type="button"
                          onClick={async () => {
                            await notificationApi.markAllRead()
                            setNotifs((prev) => prev.map((n) => ({ ...n, is_read: true })))
                          }}
                          className="text-xs text-[#C84B31] hover:underline"
                        >
                          Mark all read
                        </button>
                      </div>
                      <div className="max-h-64 overflow-y-auto divide-y divide-[#F3EFEA]">
                        {notifs.length === 0 ? (
                          <p className="text-xs text-[#6B625B] py-4 text-center">No notifications yet.</p>
                        ) : (
                          notifs.slice(0, 8).map((n) => (
                            <div key={n.id} className={`py-2.5 ${n.is_read ? 'opacity-65' : ''}`}>
                              <p className="text-xs font-semibold text-[#1E1B18]">{n.title}</p>
                              <p className="text-xs text-[#6B625B] mt-0.5">{n.message}</p>
                            </div>
                          ))
                        )}
                      </div>
                    </div>
                  )}
                </div>

                <Link
                  to="/cart"
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-[#C84B31] text-white text-sm font-medium hover:bg-[#B03D25]"
                >
                  <ShoppingBag className="w-4 h-4" />
                  <span>{cartSummary?.item_count || 0}</span>
                </Link>

                <Link to="/profile" className="p-2 rounded-lg text-[#4A433D] hover:bg-[#F3EFEA]" title="Profile & Addresses">
                  <UserIcon className="w-5 h-5" />
                </Link>

                <button
                  type="button"
                  onClick={handleLogout}
                  className="p-2 rounded-lg text-[#4A433D] hover:bg-[#F3EFEA]"
                  title="Logout"
                  aria-label="Logout"
                >
                  <LogOut className="w-5 h-5" />
                </button>
              </>
            ) : (
              <div className="flex items-center gap-2">
                <Link to="/login" className="px-3.5 py-1.5 text-sm font-medium text-[#1E1B18] hover:bg-[#F3EFEA] rounded-lg">
                  Sign in
                </Link>
                <Link to="/register" className="px-3.5 py-1.5 text-sm font-medium bg-[#C84B31] text-white rounded-lg hover:bg-[#B03D25]">
                  Sign up
                </Link>
              </div>
            )}
          </nav>
        </div>
      </header>

      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 py-6">
        <Outlet />
      </main>
    </div>
  )
}
