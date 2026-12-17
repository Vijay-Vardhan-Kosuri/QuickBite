from django.urls import path

from .views import (
    DeliveryAnalyticsView,
    FinanceAnalyticsView,
    PlatformAnalyticsView,
    RestaurantAnalyticsView,
)

urlpatterns = [
    path("platform/", PlatformAnalyticsView.as_view(), name="analytics-platform"),
    path("restaurant/", RestaurantAnalyticsView.as_view(), name="analytics-restaurant"),
    path("delivery/", DeliveryAnalyticsView.as_view(), name="analytics-delivery"),
    path("finance/", FinanceAnalyticsView.as_view(), name="analytics-finance"),
]
