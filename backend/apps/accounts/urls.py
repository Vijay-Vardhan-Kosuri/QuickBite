"""URL routing for accounts module."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import UserAccountViewSet

router = DefaultRouter()
router.register(r"users", UserAccountViewSet, basename="user-account")

urlpatterns = [
    path("", include(router.urls)),
]
