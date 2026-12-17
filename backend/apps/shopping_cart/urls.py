from django.urls import path

from .views import CartAddItemView, CartApplyCouponView, CartItemDetailView, CartView

urlpatterns = [
    path("", CartView.as_view(), name="cart-detail"),
    path("items/", CartAddItemView.as_view(), name="cart-add-item"),
    path("items/<uuid:item_id>/", CartItemDetailView.as_view(), name="cart-item-detail"),
    path("coupon/", CartApplyCouponView.as_view(), name="cart-coupon"),
]
