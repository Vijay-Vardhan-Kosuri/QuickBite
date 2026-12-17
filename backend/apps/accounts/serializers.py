"""Serializers for accounts and user profiles."""

from rest_framework import serializers

from .models import AccountStatusHistory, User, UserProfile


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = [
            "id",
            "avatar_url",
            "date_of_birth",
            "bio",
            "preferred_language",
            "timezone",
            "marketing_opt_in",
            "updated_at",
        ]


class UserSerializer(serializers.ModelSerializer):
    profile = UserProfileSerializer(read_only=True)
    roles = serializers.SerializerMethodField()
    permissions = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "phone",
            "full_name",
            "status",
            "is_active",
            "is_email_verified",
            "is_phone_verified",
            "is_superuser",
            "last_login",
            "created_at",
            "profile",
            "roles",
            "permissions",
        ]
        read_only_fields = [
            "id",
            "status",
            "is_active",
            "is_email_verified",
            "is_phone_verified",
            "is_superuser",
            "last_login",
            "created_at",
        ]

    def get_roles(self, obj):
        from apps.authorization.services import RBACService

        return [
            {
                "id": str(ur.role.id),
                "name": ur.role.name,
                "slug": ur.role.slug,
                "hierarchy_level": ur.role.hierarchy_level,
                "restaurant_id": str(ur.restaurant_id) if ur.restaurant_id else None,
                "branch_id": str(ur.branch_id) if ur.branch_id else None,
            }
            for ur in RBACService.get_active_user_roles(obj)
        ]

    def get_permissions(self, obj):
        from apps.authorization.services import RBACService

        return sorted(RBACService.get_user_permissions(obj))


class UserCreateSerializer(serializers.Serializer):
    email = serializers.EmailField()
    full_name = serializers.CharField(max_length=150)
    phone = serializers.CharField(max_length=20, required=False, allow_blank=True, allow_null=True)
    password = serializers.CharField(min_length=8, write_only=True)
    role_slug = serializers.CharField(required=False, allow_blank=True)


class ProfileUpdateSerializer(serializers.Serializer):
    full_name = serializers.CharField(max_length=150, required=False)
    phone = serializers.CharField(max_length=20, required=False, allow_blank=True, allow_null=True)
    profile = UserProfileSerializer(required=False)


class AccountStatusUpdateSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=User.Status.choices)
    reason = serializers.CharField(required=False, allow_blank=True, default="")


class AccountStatusHistorySerializer(serializers.ModelSerializer):
    changed_by_email = serializers.EmailField(source="changed_by.email", read_only=True, default=None)

    class Meta:
        model = AccountStatusHistory
        fields = ["id", "previous_status", "new_status", "changed_by_email", "reason", "created_at"]
