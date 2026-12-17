import { apiClient } from './client'

export const authApi = {
  login: (email: string, password: string) => apiClient.post('/auth/login/', { email, password }),
  register: (payload: { email: string; full_name: string; password: string; phone?: string; role_slug?: string }) =>
    apiClient.post('/auth/register/', payload),
  logout: (refresh: string) => apiClient.post('/auth/logout/', { refresh }),
  me: () => apiClient.get('/accounts/users/me/'),
  updateProfile: (payload: Record<string, unknown>) => apiClient.patch('/accounts/users/me/profile/', payload),
  requestPasswordReset: (email: string) => apiClient.post('/auth/password-reset/request/', { email }),
  confirmPasswordReset: (code: string, new_password: string) =>
    apiClient.post('/auth/password-reset/confirm/', { code, new_password }),
  verifyCode: (code: string, purpose: 'EMAIL_VERIFY' | 'PHONE_VERIFY') =>
    apiClient.post('/auth/verify/confirm/', { code, purpose }),
  requestVerification: (purpose: 'EMAIL_VERIFY' | 'PHONE_VERIFY') =>
    apiClient.post('/auth/verify/request/', { purpose }),
}

export const customerApi = {
  getAddresses: () => apiClient.get('/customers/addresses/'),
  createAddress: (payload: Record<string, unknown>) => apiClient.post('/customers/addresses/', payload),
  deleteAddress: (id: string) => apiClient.delete(`/customers/addresses/${id}/`),
  setDefaultAddress: (id: string) => apiClient.post(`/customers/addresses/${id}/set-default/`),
  getFavoriteRestaurants: () => apiClient.get('/customers/favorites/restaurants/'),
  toggleFavoriteRestaurant: (restaurant_id: string) =>
    apiClient.post('/customers/favorites/restaurants/toggle/', { restaurant_id }),
  getFavoriteFoodItems: () => apiClient.get('/customers/favorites/food-items/'),
  toggleFavoriteFoodItem: (food_item_id: string) =>
    apiClient.post('/customers/favorites/food-items/toggle/', { food_item_id }),
}

export const restaurantApi = {
  list: (params?: Record<string, unknown>) => apiClient.get('/restaurants/', { params }),
  retrieve: (id: string) => apiClient.get(`/restaurants/${id}/`),
  create: (payload: Record<string, unknown>) => apiClient.post('/restaurants/', payload),
  update: (id: string, payload: Record<string, unknown>) => apiClient.patch(`/restaurants/${id}/`, payload),
  verify: (id: string, status: string, notes = '') => apiClient.post(`/restaurants/${id}/verify/`, { status, notes }),
  toggleOrders: (id: string) => apiClient.post(`/restaurants/${id}/toggle-orders/`),
  getEmployees: (id: string) => apiClient.get(`/restaurants/${id}/employees/`),
  addEmployee: (id: string, payload: Record<string, unknown>) => apiClient.post(`/restaurants/${id}/employees/add/`, payload),
  listBranches: (params?: Record<string, unknown>) => apiClient.get('/branches/', { params }),
  createBranch: (payload: Record<string, unknown>) => apiClient.post('/branches/', payload),
  toggleBranchClosure: (id: string, reason = '') => apiClient.post(`/branches/${id}/toggle-closure/`, { reason }),
}

export const menuApi = {
  listCategories: (params?: Record<string, unknown>) => apiClient.get('/food-categories/', { params }),
  createCategory: (payload: Record<string, unknown>) => apiClient.post('/food-categories/', payload),
  listItems: (params?: Record<string, unknown>) => apiClient.get('/food-items/', { params }),
  createItem: (payload: Record<string, unknown>) => apiClient.post('/food-items/', payload),
  updateItem: (id: string, payload: Record<string, unknown>) => apiClient.patch(`/food-items/${id}/`, payload),
  toggleItemAvailability: (id: string) => apiClient.post(`/food-items/${id}/toggle-availability/`),
}

export const cartApi = {
  get: () => apiClient.get('/cart/'),
  clear: () => apiClient.delete('/cart/'),
  addItem: (payload: Record<string, unknown>) => apiClient.post('/cart/items/', payload),
  updateItem: (itemId: string, quantity: number) => apiClient.patch(`/cart/items/${itemId}/`, { quantity }),
  removeItem: (itemId: string) => apiClient.delete(`/cart/items/${itemId}/`),
  applyCoupon: (code: string) => apiClient.post('/cart/coupon/', { code }),
  removeCoupon: () => apiClient.delete('/cart/coupon/'),
}

export const orderApi = {
  list: (params?: Record<string, unknown>) => apiClient.get('/orders/', { params }),
  retrieve: (id: string) => apiClient.get(`/orders/${id}/`),
  checkout: (payload: Record<string, unknown>) => apiClient.post('/orders/checkout/', payload),
  accept: (id: string) => apiClient.post(`/orders/${id}/accept/`),
  reject: (id: string, reason: string) => apiClient.post(`/orders/${id}/reject/`, { reason }),
  cancel: (id: string, reason: string) => apiClient.post(`/orders/${id}/cancel/`, { reason }),
  reorder: (id: string) => apiClient.post(`/orders/${id}/reorder/`),
  transition: (id: string, status: string, reason = '') => apiClient.post(`/orders/${id}/transition/`, { status, reason }),
}

export const paymentApi = {
  list: () => apiClient.get('/payments/'),
  initiate: (payload: Record<string, unknown>) => apiClient.post('/payments/initiate/', payload),
  verify: (id: string, simulate_failure = false) => apiClient.post(`/payments/${id}/verify/`, { simulate_failure }),
  listRefunds: () => apiClient.get('/refunds/'),
  requestRefund: (order_id: string, reason: string, amount?: string) =>
    apiClient.post('/refunds/request/', { order_id, reason, amount }),
  processRefund: (id: string, approve: boolean, notes = '') =>
    apiClient.post(`/refunds/${id}/process/`, { approve, notes }),
  listSettlements: () => apiClient.get('/settlements/'),
  generateSettlement: (restaurant_id: string) => apiClient.post('/settlements/generate/', { restaurant_id }),
  markSettlementPaid: (id: string) => apiClient.post(`/settlements/${id}/mark-paid/`),
  listCommissions: () => apiClient.get('/commissions/'),
  listInvoices: () => apiClient.get('/invoices/'),
}

export const kitchenApi = {
  listTickets: (params?: Record<string, unknown>) => apiClient.get('/kitchen/tickets/', { params }),
  startPrep: (id: string) => apiClient.post(`/kitchen/tickets/${id}/start/`),
  markReady: (id: string) => apiClient.post(`/kitchen/tickets/${id}/ready/`),
  completeTask: (taskId: string) => apiClient.post(`/kitchen/tickets/tasks/${taskId}/complete/`),
  updatePriority: (id: string, priority: string) => apiClient.post(`/kitchen/tickets/${id}/priority/`, { priority }),
}

export const deliveryApi = {
  myProfile: () => apiClient.get('/delivery-partners/me/'),
  updateMyProfile: (payload: Record<string, unknown>) => apiClient.patch('/delivery-partners/me/', payload),
  toggleOnline: () => apiClient.post('/delivery-partners/toggle-online/'),
  myEarnings: () => apiClient.get('/delivery-partners/earnings/'),
  listPartners: (params?: Record<string, unknown>) => apiClient.get('/delivery-partners/', { params }),
  verifyPartner: (id: string, status: string) => apiClient.post(`/delivery-partners/${id}/verify/`, { status }),
  listAssignments: (params?: Record<string, unknown>) => apiClient.get('/deliveries/assignments/', { params }),
  assignPartner: (order_id: string, partner_id: string) =>
    apiClient.post('/deliveries/assignments/assign/', { order_id, partner_id }),
  respondAssignment: (id: string, accept: boolean, reason = '') =>
    apiClient.post(`/deliveries/assignments/${id}/respond/`, { accept, reason }),
  confirmPickup: (id: string) => apiClient.post(`/deliveries/assignments/${id}/pickup/`),
  outForDelivery: (id: string) => apiClient.post(`/deliveries/assignments/${id}/out-for-delivery/`),
  completeDelivery: (id: string) => apiClient.post(`/deliveries/assignments/${id}/complete/`),
  updateLocation: (payload: Record<string, unknown>) => apiClient.post('/tracking/update-location/', payload),
  getOrderTracking: (orderId: string) => apiClient.get(`/tracking/order/${orderId}/`),
}

export const supportApi = {
  listTickets: (params?: Record<string, unknown>) => apiClient.get('/support/tickets/', { params }),
  createTicket: (payload: Record<string, unknown>) => apiClient.post('/support/tickets/', payload),
  assignTicket: (id: string, agent_id?: string) => apiClient.post(`/support/tickets/${id}/assign/`, { agent_id }),
  resolveTicket: (id: string, resolution_summary: string) =>
    apiClient.post(`/support/tickets/${id}/resolve/`, { resolution_summary }),
  escalateTicket: (id: string) => apiClient.post(`/support/tickets/${id}/escalate/`),
  addNote: (id: string, content: string, is_internal = false) =>
    apiClient.post(`/support/tickets/${id}/notes/`, { content, is_internal }),
  listComplaints: () => apiClient.get('/complaints/'),
  createComplaint: (payload: Record<string, unknown>) => apiClient.post('/complaints/', payload),
  updateComplaintStatus: (id: string, status: string, resolution_notes = '') =>
    apiClient.post(`/complaints/${id}/update-status/`, { status, resolution_notes }),
  listReviews: (params?: Record<string, unknown>) => apiClient.get('/reviews/', { params }),
  createReview: (payload: Record<string, unknown>) => apiClient.post('/reviews/', payload),
}

export const marketingApi = {
  listCoupons: () => apiClient.get('/coupons/'),
  createCoupon: (payload: Record<string, unknown>) => apiClient.post('/coupons/', payload),
  listPromotions: () => apiClient.get('/promotions/'),
  createPromotion: (payload: Record<string, unknown>) => apiClient.post('/promotions/', payload),
}

export const inventoryApi = {
  list: (params?: Record<string, unknown>) => apiClient.get('/inventory/items/', { params }),
  create: (payload: Record<string, unknown>) => apiClient.post('/inventory/items/', payload),
  adjust: (id: string, payload: Record<string, unknown>) => apiClient.post(`/inventory/items/${id}/adjust/`, payload),
}

export const adminApi = {
  listUsers: (params?: Record<string, unknown>) => apiClient.get('/accounts/users/', { params }),
  updateUserStatus: (id: string, status: string, reason = '') =>
    apiClient.post(`/accounts/users/${id}/status/`, { status, reason }),
  listRoles: () => apiClient.get('/rbac/roles/'),
  createRole: (payload: Record<string, unknown>) => apiClient.post('/rbac/roles/', payload),
  assignRolePermissions: (roleId: string, permissions: string[]) =>
    apiClient.post(`/rbac/roles/${roleId}/permissions/`, { permissions }),
  listPermissions: () => apiClient.get('/rbac/permissions/'),
  assignUserRole: (payload: Record<string, unknown>) => apiClient.post('/rbac/user-roles/assign/', payload),
  listAuditLogs: () => apiClient.get('/audit-logs/'),
  listSettings: () => apiClient.get('/settings/'),
  updateSetting: (key: string, value: string) => apiClient.patch(`/settings/${key}/`, { value }),
  platformAnalytics: () => apiClient.get('/analytics/platform/'),
  restaurantAnalytics: (restaurant_id?: string) =>
    apiClient.get('/analytics/restaurant/', { params: restaurant_id ? { restaurant_id } : {} }),
  deliveryAnalytics: () => apiClient.get('/analytics/delivery/'),
  financeAnalytics: () => apiClient.get('/analytics/finance/'),
}

export const notificationApi = {
  list: () => apiClient.get('/notifications/'),
  markRead: (id: string) => apiClient.post(`/notifications/${id}/read/`),
  markAllRead: () => apiClient.post('/notifications/read-all/'),
}
