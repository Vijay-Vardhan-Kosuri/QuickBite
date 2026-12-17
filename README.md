# QuickBite — Food Delivery Platform

QuickBite is a production-style, full-stack food delivery management platform connecting customers, restaurants, restaurant administrators, kitchen staff, delivery partners, customer support agents, finance personnel, marketing managers, inventory managers, auditors, and platform administrators.

---

## Key Features

- **Customer Experience:** Registration & verification, password reset, saved addresses with validation, restaurant discovery (search, cuisine, price tier, veg-only), dish customization, persistent cart, coupons, checkout, sandbox payment verification, live WebSocket order tracking, cancellation, refund requests, reorder, favorites, reviews, and support tickets.
- **Restaurant & Kitchen Management:** Onboarding & verification, multi-branch & temporary closure controls, menu/category/item/customization CRUD, inventory stock tracking & low-stock alerts, order acceptance/rejection, real-time Kitchen Order Tickets (KOT) & prep task tracking.
- **Delivery & Live Tracking:** Delivery partner onboarding & verification, online/offline toggle, assignment workflow (accept/reject, pickup, out-for-delivery, complete), earnings tracking, and Django Channels WebSocket live tracking (with explicit Development Location Mode).
- **Finance, Support & Marketing:** Sandbox payment gateway with HMAC-SHA256 webhook verification & idempotency keys, refund approval workflow, commission calculation, restaurant settlements, invoices, support tickets & complaints with internal notes, coupons & promotional campaigns.
- **Database-Driven RBAC:** 17 roles, 29+ granular permissions, restaurant/branch-level ownership isolation, privilege-escalation prevention, and immutable permission & platform audit logs.

---

## Technology Stack

- **Frontend:** React 18, TypeScript, Vite, Tailwind CSS, Redux Toolkit, React Router, Axios, React Hook Form, Zod, Recharts, Socket.IO Client
- **Backend:** Python, Django 5, Django REST Framework, Simple JWT, Django Channels, Daphne, Celery, Redis, drf-spectacular (OpenAPI/Swagger)
- **Database & Infra:** MySQL 8.4 (with SQLite option for zero-dependency local dev/test), Redis 7, Docker, Docker Compose, GitHub Actions
- **Testing:** Pytest, Pytest-Django, Factory Boy, Vitest, React Testing Library, Playwright

---

## Architecture & Directory Structure

```text
quickbite/
├── .github/workflows/       # CI, backend-tests, frontend-tests, code-quality, security-scan
├── backend/
│   ├── config/              # Django settings, ASGI/WSGI, Celery, root URLs
│   ├── common/              # Base models, pagination, exceptions, middleware, validators
│   ├── apps/                # 36 modular Django applications
│   │   ├── accounts/        authentication/   authorization/   customers/
│   │   ├── restaurants/     restaurant_branches/ menus/        food_categories/
│   │   ├── food_items/      food_customization/ shopping_cart/ orders/
│   │   ├── order_items/     payments/         refunds/         delivery/
│   │   ├── delivery_partners/ tracking/       notifications/   reviews/
│   │   ├── ratings/         coupons/          promotions/      subscriptions/
│   │   ├── customer_support/ complaints/      settlements/     commissions/
│   │   ├── invoices/        analytics/        audit_logs/      inventory/
│   │   ├── kitchen_management/ scheduling/    reports/         platform_settings/
│   ├── tests/               # 116+ distinct Pytest test files + factories
│   ├── Dockerfile
│   └── requirements-dev.txt
├── frontend/
│   ├── src/
│   │   ├── api/             # Axios client with JWT refresh & typed endpoints
│   │   ├── components/      # Common UI & role-based layouts
│   │   ├── hooks/           # useAuth, useWebSocket
│   │   ├── pages/           # Customer, Restaurant, Kitchen, Delivery, Finance, Support, Marketing, Admin
│   │   ├── store/           # Redux Toolkit slices
│   │   └── __tests__/       # Vitest + React Testing Library specs
│   ├── e2e/                 # Playwright end-to-end specs
│   ├── Dockerfile
│   └── package.json
├── docs/                    # API, RBAC, Database Design, and Deployment guides
├── docker-compose.yml
└── .env.example
```

---

## Local Host Execution (Non-Conflicting Ports)

QuickBite is configured to run on dedicated ports so it **does not disturb other services** running on standard ports (`3000`, `3306`, `5173`, `6379`, `8000`):

- **Backend API & WebSockets:** `http://localhost:8190`
- **Frontend Vite Dev Server:** `http://localhost:5190`
- **Docker MySQL:** `localhost:3316`
- **Docker Redis:** `localhost:6390`

### Option A: Run Directly on Localhost (Zero-Dependency Dev Mode)

1. **Configure Environment:**
   ```bash
   cp .env.example .env
   ```
2. **Backend Setup, Migrations & Seed Data:**
   ```powershell
   cd backend
   .\.venv\Scripts\activate
   pip install -r requirements-dev.txt
   python manage.py migrate
   python manage.py seed_quickbite
   ```
3. **Start Backend (Port 8190):**
   ```powershell
   cd backend
   .\.venv\Scripts\daphne.exe -b 127.0.0.1 -p 8190 config.asgi:application
   ```
   *(Or `.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8190`)*
4. **Start Frontend (Port 5190) in a new terminal:**
   ```powershell
   cd frontend
   npm install
   npm run dev -- --port 5190
   ```
5. **Optional Celery Worker (when Redis is running):**
   ```powershell
   cd backend
   .\.venv\Scripts\celery.exe -A config worker -l info
   ```

### Option B: Run Full Stack with Docker Compose

```bash
docker compose up --build
```

Services will be available at:
- Frontend: `http://localhost:5190`
- Backend API: `http://localhost:8190/api/v1/`
- Swagger UI: `http://localhost:8190/api/docs/`

---

## Testing Commands

### Backend (Pytest + Coverage)
```powershell
cd backend
.\.venv\Scripts\pytest.exe tests\ --cov=apps --cov-report=term-missing
```

### Frontend (Vitest + React Testing Library)
```powershell
cd frontend
npm run test
```

### End-to-End (Playwright)
```powershell
cd frontend
npm run test:e2e
```

---

## Development-Only Demonstration Accounts

> **WARNING:** These credentials are for local development and testing only. Never use them in production.

Password for all demo accounts: **`QuickBite@123`**

| Role | Email |
| :--- | :--- |
| Super Admin | `super_admin@quickbite.local` |
| Platform Admin | `platform_admin@quickbite.local` |
| Operations Manager | `operations_manager@quickbite.local` |
| Restaurant Owner | `restaurant_owner@quickbite.local` |
| Restaurant Manager | `restaurant_manager@quickbite.local` |
| Restaurant Staff | `restaurant_staff@quickbite.local` |
| Kitchen Manager | `kitchen_manager@quickbite.local` |
| Kitchen Staff | `kitchen_staff@quickbite.local` |
| Delivery Manager | `delivery_manager@quickbite.local` |
| Delivery Partner | `delivery_partner@quickbite.local` |
| Customer | `customer@quickbite.local` |
| Customer Support Agent | `customer_support_agent@quickbite.local` |
| Finance Manager | `finance_manager@quickbite.local` |
| Finance Executive | `finance_executive@quickbite.local` |
| Marketing Manager | `marketing_manager@quickbite.local` |
| Inventory Manager | `inventory_manager@quickbite.local` |
| Auditor | `auditor@quickbite.local` |

---

## Additional Documentation

- [API Documentation](docs/API_DOCUMENTATION.md)
- [RBAC Documentation](docs/RBAC_DOCUMENTATION.md)
- [Database Design](docs/DATABASE_DESIGN.md)
- [Deployment Guide](docs/DEPLOYMENT.md)
- [Security Policy](SECURITY.md)
- [Contributing Guide](CONTRIBUTING.md)
