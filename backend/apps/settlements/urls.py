from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import SettlementViewSet

router = DefaultRouter()
router.register(r"", SettlementViewSet, basename="settlement")

urlpatterns = [path("", include(router.urls))]
