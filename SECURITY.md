# Security Policy

## Authentication & Authorization
- All protected endpoints require a valid JWT Bearer token (`SimpleJWT`) with short-lived access tokens and rotated/blacklisted refresh tokens.
- Every protected API validates database-driven RBAC permissions via `HasRBACPermission` and enforces object-level ownership via `RestaurantService.assert_restaurant_access` and customer/partner ownership checks.
- Login endpoints enforce rate limiting (`10/minute`) and automatic account lockout after 5 consecutive failed attempts.

## Payment & Webhook Security
- QuickBite never stores raw card numbers, CVVs, or sensitive payment credentials.
- Payment initiation requires an `idempotency_key` to prevent duplicate charges.
- Gateway webhooks are verified using HMAC-SHA256 signatures (`X-QuickBite-Signature`) against `PAYMENT_WEBHOOK_SECRET`.

## Reporting Vulnerabilities
Please report security issues privately to `security@quickbite.local` rather than opening a public issue.
