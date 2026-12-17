from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import InventoryViewSet

router = DefaultRouter()
router.register(r"items", InventoryViewSet, basename="inventory-item")

urlpatterns = [path("", include(router.urls))]
