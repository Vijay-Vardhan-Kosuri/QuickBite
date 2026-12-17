"""Factory Boy factories for QuickBite models."""

from decimal import Decimal

import factory

from apps.accounts.models import User
from apps.food_categories.models import FoodCategory
from apps.food_items.models import FoodItem
from apps.restaurants.models import Restaurant


class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = User

    email = factory.Sequence(lambda n: f"user{n}@quickbite.local")
    full_name = factory.Faker("name")
    is_active = True
    is_email_verified = True


class RestaurantFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Restaurant

    owner = factory.SubFactory(UserFactory)
    name = factory.Sequence(lambda n: f"Bistro {n}")
    slug = factory.Sequence(lambda n: f"bistro-{n}")
    cuisine_type = "North Indian"
    price_tier = "$$"
    phone = "+919800000001"
    email = factory.Sequence(lambda n: f"rest{n}@quickbite.local")
    verification_status = Restaurant.VerificationStatus.VERIFIED
    is_active = True
    is_accepting_orders = True
    delivery_fee = Decimal("30.00")


class FoodCategoryFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = FoodCategory

    restaurant = factory.SubFactory(RestaurantFactory)
    name = factory.Sequence(lambda n: f"Category {n}")


class FoodItemFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = FoodItem

    restaurant = factory.SubFactory(RestaurantFactory)
    category = factory.SubFactory(FoodCategoryFactory)
    name = factory.Sequence(lambda n: f"Dish {n}")
    slug = factory.Sequence(lambda n: f"dish-{n}")
    price = Decimal("250.00")
    dietary_type = FoodItem.DietaryType.VEG
    is_available = True
