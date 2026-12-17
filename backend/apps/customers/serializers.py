"""Serializers for customer profile, addresses, and favorites."""

from rest_framework import serializers

from .models import (
    CustomerAddress,
    CustomerProfile,
    FavoriteFoodItem,
    FavoriteRestaurant,
)


class CustomerProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomerProfile
        fields = ["id", "dietary_preference", "loyalty_points", "total_orders", "updated_at"]
        read_only_fields = ["id", "loyalty_points", "total_orders", "updated_at"]


class CustomerAddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomerAddress
        fields = [
            "id",
            "label",
            "recipient_name",
            "recipient_phone",
            "street_address",
            "apartment",
            "city",
            "state",
            "postal_code",
            "country",
            "latitude",
            "longitude",
            "delivery_instructions",
            "is_default",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class FavoriteRestaurantSerializer(serializers.ModelSerializer):
    restaurant_name = serializers.CharField(source="restaurant.name", read_only=True)
    restaurant_cuisine = serializers.CharField(source="restaurant.cuisine_type", read_only=True)
    restaurant_rating = serializers.DecimalField(
        source="restaurant.average_rating", max_digits=3, decimal_places=2, read_only=True
    )

    class Meta:
        model = FavoriteRestaurant
        fields = ["id", "restaurant", "restaurant_name", "restaurant_cuisine", "restaurant_rating", "created_at"]


class FavoriteFoodItemSerializer(serializers.ModelSerializer):
    food_item_name = serializers.CharField(source="food_item.name", read_only=True)
    food_item_price = serializers.DecimalField(
        source="food_item.price", max_digits=10, decimal_places=2, read_only=True
    )

    class Meta:
        model = FavoriteFoodItem
        fields = ["id", "food_item", "food_item_name", "food_item_price", "created_at"]
