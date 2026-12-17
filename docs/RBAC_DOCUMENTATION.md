# QuickBite RBAC Documentation

QuickBite implements a centralized, database-driven RBAC model with 17 canonical roles, 29 granular permissions, resource-level restaurant/branch scoping, and privilege-escalation prevention.

## Role Hierarchy
0. `super_admin` — Full platform control
10. `platform_admin` — Onboarding, verification, platform operations
20. `operations_manager` — Active orders, delivery escalations
25. `finance_manager` — Refunds, settlements, commissions
30. `finance_executive`, `marketing_manager`, `delivery_manager`, `customer_support_agent`
35. `auditor` — Strictly read-only access
40. `restaurant_owner` — Full ownership of own restaurant(s) & branches
50. `restaurant_manager` — Assigned restaurant operations
55. `kitchen_manager`, `inventory_manager`
60. `restaurant_staff`
65. `kitchen_staff`
70. `delivery_partner`
80. `customer`

## Security Guarantees
- Non-Super Admins cannot assign `super_admin` or any role with `hierarchy_level <= actor_level`.
- `RestaurantService.assert_restaurant_access()` prevents cross-restaurant IDOR attacks.
- All RBAC mutations are recorded in `qb_permission_audit_logs`.
