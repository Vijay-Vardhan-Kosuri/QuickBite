"""Serializers for restaurants, employees, and documents."""

from rest_framework import serializers

from .models import Restaurant, RestaurantDocument, RestaurantEmployee


class RestaurantSerializer(serializers.ModelSerializer):
    owner_email = serializers.EmailField(source="owner.email", read_only=True)
    owner_name = serializers.CharField(source="owner.full_name", read_only=True)

    class Meta:
        model = Restaurant
        fields = [
            "id",
            "owner",
            "owner_email",
            "owner_name",
            "name",
            "slug",
            "description",
            "cuisine_type",
            "price_tier",
            "phone",
            "email",
            "logo_url",
            "cover_image_url",
            "verification_status",
            "is_active",
            "is_accepting_orders",
            "is_veg_only",
            "average_rating",
            "total_reviews",
            "commission_rate",
            "min_order_amount",
            "avg_prep_time_minutes",
            "delivery_fee",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "owner",
            "slug",
            "verification_status",
            "average_rating",
            "total_reviews",
            "commission_rate",
            "created_at",
        ]


class RestaurantEmployeeSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source="user.email", read_only=True)
    user_name = serializers.CharField(source="user.full_name", read_only=True)

    class Meta:
        model = RestaurantEmployee
        fields = [
            "id",
            "restaurant",
            "branch",
            "user",
            "user_email",
            "user_name",
            "role_slug",
            "title",
            "is_active",
            "created_at",
        ]


class AddRestaurantEmployeeSerializer(serializers.Serializer):
    email = serializers.EmailField()
    full_name = serializers.CharField(max_length=150)
    role_slug = serializers.ChoiceField(
        choices=[
            "restaurant_manager",
            "restaurant_staff",
            "kitchen_manager",
            "kitchen_staff",
            "inventory_manager",
        ]
    )
    branch_id = serializers.UUIDField(required=False, allow_null=True)
    title = serializers.CharField(max_length=100, required=False, allow_blank=True, default="")
    password = serializers.CharField(min_length=8, required=False, default="QuickBite@123", write_only=True)


class RestaurantDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = RestaurantDocument
        fields = ["id", "restaurant", "doc_type", "document_number", "file_url", "status", "review_notes", "created_at"]
        read_only_fields = ["id", "restaurant", "status", "review_notes", "created_at"]
