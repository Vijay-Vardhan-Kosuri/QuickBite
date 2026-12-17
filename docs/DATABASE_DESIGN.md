# QuickBite Database Design

QuickBite uses a normalized relational schema designed for MySQL 8.4 (`utf8mb4`, `STRICT_TRANS_TABLES`) with UUID primary keys, foreign keys, composite indexes, unique constraints, and `DecimalField` for all monetary values.

## Core Table Groups
- **Identity & RBAC:** `qb_users`, `qb_user_profiles`, `qb_account_status_history`, `qb_roles`, `qb_permissions`, `qb_role_permissions`, `qb_user_roles`, `qb_permission_audit_logs`
- **Customers & Restaurants:** `qb_customer_profiles`, `qb_customer_addresses`, `qb_favorite_restaurants`, `qb_favorite_food_items`, `qb_restaurants`, `qb_restaurant_branches`, `qb_branch_business_hours`, `qb_restaurant_employees`, `qb_restaurant_documents`
- **Catalog & Inventory:** `qb_menus`, `qb_food_categories`, `qb_food_items`, `qb_food_images`, `qb_customization_groups`, `qb_customization_options`, `qb_inventory_items`, `qb_inventory_transactions`
- **Ordering & Kitchen:** `qb_shopping_carts`, `qb_cart_items`, `qb_orders`, `qb_order_items`, `qb_order_status_history`, `qb_kitchen_tickets`, `qb_kitchen_prep_tasks`
- **Finance & Delivery:** `qb_payments`, `qb_refunds`, `qb_commissions`, `qb_restaurant_settlements`, `qb_invoices`, `qb_delivery_partner_profiles`, `qb_delivery_assignments`, `qb_delivery_earnings`, `qb_delivery_tracking_records`
- **Engagement & Ops:** `qb_coupons`, `qb_coupon_usages`, `qb_promotions`, `qb_subscription_plans`, `qb_customer_subscriptions`, `qb_reviews`, `qb_delivery_partner_ratings`, `qb_notifications`, `qb_support_tickets`, `qb_support_ticket_notes`, `qb_complaints`, `qb_audit_logs`, `qb_platform_settings`
