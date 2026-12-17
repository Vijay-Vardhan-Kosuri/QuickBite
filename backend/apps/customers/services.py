"""Service layer for customer address validation and favorites."""

from django.db import transaction

from common.exceptions import BusinessRuleViolation
from common.validators import validate_coordinates

from .models import (
    CustomerAddress,
    CustomerProfile,
    FavoriteFoodItem,
    FavoriteRestaurant,
)


class CustomerService:
    """Encapsulates customer profile, address, and favorite management."""

    @staticmethod
    def get_or_create_profile(user) -> CustomerProfile:
        profile, _ = CustomerProfile.objects.get_or_create(user=user)
        return profile

    @staticmethod
    @transaction.atomic
    def create_address(user, validated_data: dict) -> CustomerAddress:
        validate_coordinates(validated_data.get("latitude"), validated_data.get("longitude"))
        if not validated_data.get("postal_code") or len(validated_data["postal_code"].strip()) < 4:
            raise BusinessRuleViolation("A valid postal code is required.")

        is_default = validated_data.get("is_default", False)
        if not CustomerAddress.objects.filter(user=user).exists():
            is_default = True
        if is_default:
            CustomerAddress.objects.filter(user=user, is_default=True).update(is_default=False)

        validated_data["is_default"] = is_default
        return CustomerAddress.objects.create(user=user, **validated_data)

    @staticmethod
    @transaction.atomic
    def set_default_address(user, address_id) -> CustomerAddress:
        address = CustomerAddress.objects.filter(id=address_id, user=user).first()
        if not address:
            raise BusinessRuleViolation("Delivery address not found.")
        CustomerAddress.objects.filter(user=user, is_default=True).update(is_default=False)
        address.is_default = True
        address.save(update_fields=["is_default", "updated_at"])
        return address

    @staticmethod
    def toggle_favorite_restaurant(user, restaurant_id) -> tuple[bool, FavoriteRestaurant | None]:
        existing = FavoriteRestaurant.objects.filter(user=user, restaurant_id=restaurant_id).first()
        if existing:
            existing.delete()
            return False, None
        fav = FavoriteRestaurant.objects.create(user=user, restaurant_id=restaurant_id)
        return True, fav

    @staticmethod
    def toggle_favorite_food_item(user, food_item_id) -> tuple[bool, FavoriteFoodItem | None]:
        existing = FavoriteFoodItem.objects.filter(user=user, food_item_id=food_item_id).first()
        if existing:
            existing.delete()
            return False, None
        fav = FavoriteFoodItem.objects.create(user=user, food_item_id=food_item_id)
        return True, fav
