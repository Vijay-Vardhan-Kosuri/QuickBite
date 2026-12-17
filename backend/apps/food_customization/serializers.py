from rest_framework import serializers

from .models import CustomizationGroup, CustomizationOption


class CustomizationOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomizationOption
        fields = ["id", "group", "name", "additional_price", "is_veg", "is_available", "display_order"]


class CustomizationGroupSerializer(serializers.ModelSerializer):
    options = CustomizationOptionSerializer(many=True, read_only=True)

    class Meta:
        model = CustomizationGroup
        fields = [
            "id",
            "food_item",
            "name",
            "selection_type",
            "is_required",
            "min_selections",
            "max_selections",
            "options",
        ]
