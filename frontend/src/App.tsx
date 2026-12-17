import React, { useEffect } from 'react'
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { Provider } from 'react-redux'
import { store } from './store'
import { useAppDispatch, useAuth } from './hooks/useAuth'
import { fetchMe } from './store/authSlice'
import { ToastContainer } from './components/common/ToastContainer'
import { ProtectedRoute } from './components/common/ProtectedRoute'
import { CustomerLayout } from './components/layout/CustomerLayout'
import { DashboardLayout } from './components/layout/DashboardLayout'
import { LoginPage } from './pages/auth/LoginPage'
import { RegisterPage } from './pages/auth/RegisterPage'
import { PasswordResetPage } from './pages/auth/PasswordResetPage'
import { HomeDiscoveryPage } from './pages/customer/HomeDiscoveryPage'
import { RestaurantDetailPage } from './pages/customer/RestaurantDetailPage'
import { CartCheckoutPage } from './pages/customer/CartCheckoutPage'
import { OrderTrackingPage } from './pages/customer/OrderTrackingPage'
import { OrderHistoryPage } from './pages/customer/OrderHistoryPage'
import { ProfileAddressesPage } from './pages/customer/ProfileAddressesPage'
import { FavoritesPage } from './pages/customer/FavoritesPage'
import { SupportPage } from './pages/customer/SupportPage'
import { RestaurantDashboardPage } from './pages/restaurant/RestaurantDashboardPage'
import { MenuManagementPage } from './pages/restaurant/MenuManagementPage'
import { RestaurantOrdersPage } from './pages/restaurant/RestaurantOrdersPage'
import { InventoryManagementPage } from './pages/restaurant/InventoryManagementPage'
import { KitchenDashboardPage } from './pages/kitchen/KitchenDashboardPage'
import { DeliveryPartnerDashboardPage } from './pages/delivery/DeliveryPartnerDashboardPage'
import { FinanceDashboardPage } from './pages/finance/FinanceDashboardPage'
import { SupportDashboardPage } from './pages/support/SupportDashboardPage'
import { MarketingDashboardPage } from './pages/marketing/MarketingDashboardPage'
import { AdminDashboardPage } from './pages/admin/AdminDashboardPage'
import { RbacManagementPage } from './pages/admin/RbacManagementPage'
import { AuditLogsPage } from './pages/admin/AuditLogsPage'
import { PlatformSettingsPage } from './pages/admin/PlatformSettingsPage'

const AppRoutes: React.FC = () => {
  const dispatch = useAppDispatch()
  const { isAuthenticated, user } = useAuth()

  useEffect(() => {
    if (isAuthenticated && !user) {
      dispatch(fetchMe())
    }
  }, [isAuthenticated, user, dispatch])

  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
        <Route path="/reset-password" element={<PasswordResetPage />} />

        <Route element={<CustomerLayout />}>
          <Route path="/" element={<HomeDiscoveryPage />} />
          <Route path="/restaurants/:id" element={<RestaurantDetailPage />} />
          <Route path="/cart" element={<ProtectedRoute><CartCheckoutPage /></ProtectedRoute>} />
          <Route path="/orders" element={<ProtectedRoute><OrderHistoryPage /></ProtectedRoute>} />
          <Route path="/orders/:id/track" element={<ProtectedRoute><OrderTrackingPage /></ProtectedRoute>} />
          <Route path="/profile" element={<ProtectedRoute><ProfileAddressesPage /></ProtectedRoute>} />
          <Route path="/favorites" element={<ProtectedRoute><FavoritesPage /></ProtectedRoute>} />
          <Route path="/support" element={<ProtectedRoute><SupportPage /></ProtectedRoute>} />
        </Route>

        <Route
          path="/dashboard"
          element={
            <ProtectedRoute>
              <DashboardLayout />
            </ProtectedRoute>
          }
        >
          <Route index element={<AdminDashboardPage />} />
          <Route path="restaurant" element={<ProtectedRoute requiredPermission="restaurant.update"><RestaurantDashboardPage /></ProtectedRoute>} />
          <Route path="menus" element={<ProtectedRoute requiredPermission="menu.manage"><MenuManagementPage /></ProtectedRoute>} />
          <Route path="restaurant-orders" element={<ProtectedRoute requiredPermission="order.update"><RestaurantOrdersPage /></ProtectedRoute>} />
          <Route path="inventory" element={<ProtectedRoute requiredPermission="inventory.manage"><InventoryManagementPage /></ProtectedRoute>} />
          <Route path="kitchen" element={<ProtectedRoute requiredPermission="kitchen.view"><KitchenDashboardPage /></ProtectedRoute>} />
          <Route path="delivery" element={<DeliveryPartnerDashboardPage />} />
          <Route path="finance" element={<ProtectedRoute requiredPermission="finance.manage"><FinanceDashboardPage /></ProtectedRoute>} />
          <Route path="support" element={<ProtectedRoute requiredPermission="support.manage"><SupportDashboardPage /></ProtectedRoute>} />
          <Route path="marketing" element={<ProtectedRoute requiredPermission="coupon.manage"><MarketingDashboardPage /></ProtectedRoute>} />
          <Route path="rbac" element={<ProtectedRoute requiredPermission="rbac.manage"><RbacManagementPage /></ProtectedRoute>} />
          <Route path="audit" element={<ProtectedRoute requiredPermission="audit.read"><AuditLogsPage /></ProtectedRoute>} />
          <Route path="settings" element={<ProtectedRoute requiredPermission="settings.manage"><PlatformSettingsPage /></ProtectedRoute>} />
        </Route>

        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
      <ToastContainer />
    </BrowserRouter>
  )
}

export const App: React.FC = () => (
  <Provider store={store}>
    <AppRoutes />
  </Provider>
)

export default App
