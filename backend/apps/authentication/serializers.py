"""Serializers for authentication endpoints."""

from rest_framework import serializers


class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField()
    full_name = serializers.CharField(max_length=150)
    phone = serializers.CharField(max_length=20, required=False, allow_blank=True, allow_null=True)
    password = serializers.CharField(min_length=8, write_only=True)
    role_slug = serializers.ChoiceField(
        choices=["customer", "restaurant_owner", "delivery_partner"],
        default="customer",
    )


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)


class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField()


class VerifyCodeSerializer(serializers.Serializer):
    code = serializers.CharField()
    purpose = serializers.ChoiceField(choices=["EMAIL_VERIFY", "PHONE_VERIFY"])


class RequestVerificationSerializer(serializers.Serializer):
    purpose = serializers.ChoiceField(choices=["EMAIL_VERIFY", "PHONE_VERIFY"])


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    code = serializers.CharField()
    new_password = serializers.CharField(min_length=8, write_only=True)


class ChangePasswordSerializer(serializers.Serializer):
    current_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(min_length=8, write_only=True)
