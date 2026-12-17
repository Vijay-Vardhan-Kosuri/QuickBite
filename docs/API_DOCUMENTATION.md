# QuickBite API Documentation

Base URL: `http://localhost:8190/api/v1/`
Interactive OpenAPI Docs: `http://localhost:8190/api/docs/` (Swagger) | `http://localhost:8190/api/redoc/` (ReDoc)

## Authentication
- `POST /auth/register/` — Self-register customer, restaurant_owner, or delivery_partner
- `POST /auth/login/` — Obtain JWT access & refresh tokens (rate-limited)
- `POST /auth/logout/` — Blacklist refresh token
- `POST /auth/token/refresh/` — Rotate access token
- `POST /auth/verify/request/` & `POST /auth/verify/confirm/` — Email/phone verification
- `POST /auth/password-reset/request/` & `POST /auth/password-reset/confirm/` — Password reset

## Core Resource Endpoints
- `/accounts/users/` — Account management, `/accounts/users/me/`, `/accounts/users/{id}/status/`
- `/rbac/roles/`, `/rbac/permissions/`, `/rbac/user-roles/assign/`, `/rbac/audit/`
- `/customers/addresses/`, `/customers/profile/`, `/customers/favorites/`
- `/restaurants/`, `/branches/`, `/menus/`, `/food-categories/`, `/food-items/`, `/food-customizations/`
- `/cart/`, `/cart/items/`, `/cart/coupon/`
- `/orders/`, `/orders/checkout/`, `/orders/{id}/accept/`, `/orders/{id}/reject/`, `/orders/{id}/cancel/`, `/orders/{id}/reorder/`
- `/payments/initiate/`, `/payments/{id}/verify/`, `/payments/webhook/`
- `/refunds/request/`, `/refunds/{id}/process/`
- `/deliveries/assignments/`, `/delivery-partners/`, `/tracking/update-location/`, `/tracking/order/{order_id}/`
- `/kitchen/tickets/`, `/inventory/items/`, `/support/tickets/`, `/complaints/`, `/reviews/`, `/ratings/`
- `/coupons/`, `/promotions/`, `/subscriptions/`, `/settlements/`, `/commissions/`, `/invoices/`
- `/analytics/platform/`, `/analytics/restaurant/`, `/analytics/delivery/`, `/analytics/finance/`
- `/reports/orders/export/`, `/audit-logs/`, `/settings/`
