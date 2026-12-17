from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import FoodItemViewSet

router = DefaultRouter()
router.register(r"", FoodItemViewSet, basename="food-item")

urlpatterns = [path("", include(router.urls))]
