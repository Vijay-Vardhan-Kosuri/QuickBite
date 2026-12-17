from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import FoodCategoryViewSet

router = DefaultRouter()
router.register(r"", FoodCategoryViewSet, basename="food-category")

urlpatterns = [path("", include(router.urls))]
