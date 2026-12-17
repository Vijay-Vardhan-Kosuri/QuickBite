"""Root URL configuration for QuickBite API v1."""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)


def health_check(request):
    """Lightweight health check endpoint for load balancers and Docker."""
    return JsonResponse({"status": "healthy", "service": "quickbite-backend", "version": "1.0.0"})


api_v1_patterns = [
    path("accounts/", include("apps.accounts.urls")),
    path("auth/", include("apps.authentication.urls")),
    path("rbac/", include("apps.authorization.urls")),
    path("customers/", include("apps.customers.urls")),
    path("restaurants/", include("apps.restaurants.urls")),
    path("branches/", include("apps.restaurant_branches.urls")),
    path("menus/", include("apps.menus.urls")),
    path("food-categories/", include("apps.food_categories.urls")),
    path("food-items/", include("apps.food_items.urls")),
    path("food-customizations/", include("apps.food_customization.urls")),
    path("cart/", include("apps.shopping_cart.urls")),
    path("orders/", include("apps.orders.urls")),
    path("order-items/", include("apps.order_items.urls")),
    path("payments/", include("apps.payments.urls")),
    path("refunds/", include("apps.refunds.urls")),
    path("deliveries/", include("apps.delivery.urls")),
    path("delivery-partners/", include("apps.delivery_partners.urls")),
    path("tracking/", include("apps.tracking.urls")),
    path("notifications/", include("apps.notifications.urls")),
    path("reviews/", include("apps.reviews.urls")),
    path("ratings/", include("apps.ratings.urls")),
    path("coupons/", include("apps.coupons.urls")),
    path("promotions/", include("apps.promotions.urls")),
    path("subscriptions/", include("apps.subscriptions.urls")),
    path("support/", include("apps.customer_support.urls")),
    path("complaints/", include("apps.complaints.urls")),
    path("settlements/", include("apps.settlements.urls")),
    path("commissions/", include("apps.commissions.urls")),
    path("invoices/", include("apps.invoices.urls")),
    path("analytics/", include("apps.analytics.urls")),
    path("audit-logs/", include("apps.audit_logs.urls")),
    path("inventory/", include("apps.inventory.urls")),
    path("kitchen/", include("apps.kitchen_management.urls")),
    path("scheduling/", include("apps.scheduling.urls")),
    path("reports/", include("apps.reports.urls")),
    path("settings/", include("apps.platform_settings.urls")),
]

urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/", health_check, name="health-check"),
    path("api/v1/", include(api_v1_patterns)),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
