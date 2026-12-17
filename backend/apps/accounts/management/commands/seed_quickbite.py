"""Management command to seed realistic QuickBite development and demo data."""

from datetime import time, timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.accounts.models import User
from apps.accounts.services import AccountService
from apps.authorization.constants import ROLE_DEFINITIONS
from apps.authorization.services import RBACService
from apps.complaints.models import Complaint
from apps.coupons.models import Coupon
from apps.customer_support.models import SupportTicket
from apps.customers.models import CustomerAddress, CustomerProfile
from apps.delivery.models import DeliveryAssignment
from apps.delivery_partners.models import DeliveryEarning, DeliveryPartnerProfile
from apps.food_categories.models import FoodCategory
from apps.food_customization.models import CustomizationGroup, CustomizationOption
from apps.food_items.models import FoodItem
from apps.inventory.models import InventoryItem
from apps.invoices.services import InvoiceService
from apps.kitchen_management.services import KitchenService
from apps.menus.models import Menu
from apps.order_items.models import OrderItem
from apps.orders.models import Order, OrderStatusHistory
from apps.payments.models import Payment
from apps.platform_settings.models import PlatformSetting
from apps.promotions.models import Promotion
from apps.restaurant_branches.models import BranchBusinessHour, RestaurantBranch
from apps.restaurants.models import Restaurant, RestaurantEmployee
from apps.reviews.models import Review
from apps.subscriptions.models import SubscriptionPlan

DEMO_PASSWORD = "QuickBite@123"


class Command(BaseCommand):
    help = "Seed QuickBite database with all 17 roles, demo users, restaurants, menus, orders, and analytics data."

    @transaction.atomic
    def handle(self, *args, **options):
        self.stdout.write("Seeding RBAC roles and permissions...")
        RBACService.seed_defaults()

        users = {}
        for idx, r_def in enumerate(ROLE_DEFINITIONS):
            slug = r_def["slug"]
            email = f"{slug}@quickbite.local"
            user = User.objects.filter(email=email).first()
            if not user:
                user = AccountService.create_account(
                    email=email,
                    full_name=f"Demo {r_def['name']}",
                    password=DEMO_PASSWORD,
                    phone=f"+91980000{1000 + idx}",
                    is_email_verified=True,
                    is_staff=(slug in ("super_admin", "platform_admin")),
                )
                if slug == "super_admin":
                    user.is_superuser = True
                    user.save(update_fields=["is_superuser"])
            RBACService.assign_role_by_slug(None, user, slug, reason="Seed data")
            users[slug] = user

        # Extra customers & delivery partners
        customer2 = User.objects.filter(email="ananya.sharma@quickbite.local").first()
        if not customer2:
            customer2 = AccountService.create_account(
                email="ananya.sharma@quickbite.local",
                full_name="Ananya Sharma",
                password=DEMO_PASSWORD,
                phone="+919811112233",
                is_email_verified=True,
            )
            RBACService.assign_role_by_slug(None, customer2, "customer", reason="Seed data")

        CustomerProfile.objects.get_or_create(user=users["customer"])
        CustomerProfile.objects.get_or_create(user=customer2)

        addr1, _ = CustomerAddress.objects.get_or_create(
            user=users["customer"],
            label="HOME",
            defaults={
                "recipient_name": users["customer"].full_name,
                "recipient_phone": users["customer"].phone or "+919800001016",
                "street_address": "42 MG Road, Indiranagar",
                "city": "Bengaluru",
                "state": "Karnataka",
                "postal_code": "560038",
                "latitude": Decimal("12.971599"),
                "longitude": Decimal("77.594563"),
                "delivery_instructions": "Ring the doorbell twice.",
                "is_default": True,
            },
        )

        # Delivery partner profile
        dp_profile, _ = DeliveryPartnerProfile.objects.get_or_create(
            user=users["delivery_partner"],
            defaults={
                "vehicle_type": DeliveryPartnerProfile.VehicleType.SCOOTER,
                "vehicle_number": "KA-01-QB-4821",
                "license_number": "DL-KA01-2021004512",
                "verification_status": DeliveryPartnerProfile.VerificationStatus.VERIFIED,
                "is_online": True,
                "is_available": True,
                "current_latitude": Decimal("12.975000"),
                "current_longitude": Decimal("77.605000"),
            },
        )

        # Restaurants
        restaurants_spec = [
            {
                "name": "Spice Garden Bistro",
                "slug": "spice-garden-bistro",
                "cuisine_type": "North Indian",
                "price_tier": "$$",
                "is_veg_only": False,
                "description": "Slow-cooked curries, tandoor classics, and artisanal biryanis.",
                "delivery_fee": Decimal("29.00"),
                "min_order_amount": Decimal("149.00"),
                "image": "https://images.unsplash.com/photo-1585937421612-70a008356fbe?w=800&auto=format&fit=crop",
            },
            {
                "name": "Green Leaf Bowl",
                "slug": "green-leaf-bowl",
                "cuisine_type": "Healthy & Salads",
                "price_tier": "$$",
                "is_veg_only": True,
                "description": "Fresh farm-to-table grain bowls, cold-pressed juices, and wraps.",
                "delivery_fee": Decimal("20.00"),
                "min_order_amount": Decimal("99.00"),
                "image": "https://images.unsplash.com/photo-1512621776951-a57141f2eefd?w=800&auto=format&fit=crop",
            },
            {
                "name": "Napoli Woodfire Pizza",
                "slug": "napoli-woodfire-pizza",
                "cuisine_type": "Italian",
                "price_tier": "$$$",
                "is_veg_only": False,
                "description": "48-hour fermented sourdough Neapolitan pizzas and handmade pasta.",
                "delivery_fee": Decimal("35.00"),
                "min_order_amount": Decimal("199.00"),
                "image": "https://images.unsplash.com/photo-1513104890138-7c749659a591?w=800&auto=format&fit=crop",
            },
            {
                "name": "Wok & Bao House",
                "slug": "wok-and-bao-house",
                "cuisine_type": "Pan-Asian",
                "price_tier": "$$",
                "is_veg_only": False,
                "description": "Steamed baos, dim sum baskets, and wok-tossed noodles.",
                "delivery_fee": Decimal("25.00"),
                "min_order_amount": Decimal("149.00"),
                "image": "https://images.unsplash.com/photo-1563245372-f21724e3856d?w=800&auto=format&fit=crop",
            },
        ]

        created_restaurants = []
        for idx, spec in enumerate(restaurants_spec):
            rest, _ = Restaurant.objects.get_or_create(
                slug=spec["slug"],
                defaults={
                    "owner": users["restaurant_owner"],
                    "name": spec["name"],
                    "cuisine_type": spec["cuisine_type"],
                    "price_tier": spec["price_tier"],
                    "is_veg_only": spec["is_veg_only"],
                    "description": spec["description"],
                    "phone": f"+91804000{100 + idx}",
                    "email": f"contact@{spec['slug']}.local",
                    "cover_image_url": spec["image"],
                    "logo_url": spec["image"],
                    "verification_status": Restaurant.VerificationStatus.VERIFIED,
                    "is_active": True,
                    "is_accepting_orders": True,
                    "average_rating": Decimal("4.60"),
                    "total_reviews": 12,
                    "delivery_fee": spec["delivery_fee"],
                    "min_order_amount": spec["min_order_amount"],
                },
            )
            created_restaurants.append(rest)
            RBACService.assign_role_by_slug(None, users["restaurant_owner"], "restaurant_owner", restaurant_id=rest.id)
            branch, _ = RestaurantBranch.objects.get_or_create(
                restaurant=rest,
                code=f"{spec['slug'][:4].upper()}-BLR1",
                defaults={
                    "name": f"{rest.name} - Indiranagar",
                    "phone": rest.phone,
                    "email": rest.email,
                    "street_address": f"{100 + idx * 12} 100 Feet Road, Indiranagar",
                    "city": "Bengaluru",
                    "state": "Karnataka",
                    "postal_code": "560038",
                    "latitude": Decimal("12.978400"),
                    "longitude": Decimal("77.640800"),
                    "is_primary": True,
                    "is_open": True,
                },
            )
            for day in range(7):
                BranchBusinessHour.objects.get_or_create(
                    branch=branch,
                    day_of_week=day,
                    defaults={"open_time": time(9, 0), "close_time": time(23, 0), "is_closed": False},
                )

        primary_rest = created_restaurants[0]
        for staff_slug in (
            "restaurant_manager",
            "restaurant_staff",
            "kitchen_manager",
            "kitchen_staff",
            "inventory_manager",
        ):
            RBACService.assign_role_by_slug(None, users[staff_slug], staff_slug, restaurant_id=primary_rest.id)
            RestaurantEmployee.objects.get_or_create(
                restaurant=primary_rest,
                user=users[staff_slug],
                defaults={"role_slug": staff_slug, "title": staff_slug.replace("_", " ").title()},
            )

        # Menus, categories, and food items
        menu_items_map = {
            "spice-garden-bistro": [
                (
                    "Signatures",
                    "Butter Chicken Bowl",
                    "320.00",
                    "NON_VEG",
                    "Tender tandoori chicken in creamy tomato gravy with jeera rice.",
                ),
                (
                    "Signatures",
                    "Paneer Tikka Masala",
                    "280.00",
                    "VEG",
                    "Char-grilled cottage cheese cubes in spiced makhani sauce.",
                ),
                (
                    "Biryani",
                    "Hyderabadi Dum Biryani",
                    "340.00",
                    "NON_VEG",
                    "Fragrant basmati rice slow-cooked with saffron and spices.",
                ),
                (
                    "Breads",
                    "Garlic Butter Naan (2 pcs)",
                    "95.00",
                    "VEG",
                    "Crisp clay-oven flatbread brushed with roasted garlic butter.",
                ),
            ],
            "green-leaf-bowl": [
                (
                    "Grain Bowls",
                    "Mediterranean Quinoa Bowl",
                    "260.00",
                    "VEGAN",
                    "Tri-color quinoa, hummus, roasted chickpeas, olives, and tahini.",
                ),
                (
                    "Grain Bowls",
                    "Avocado & Edamame Salad",
                    "290.00",
                    "VEGAN",
                    "Baby spinach, avocado slices, edamame, sesame dressing.",
                ),
            ],
            "napoli-woodfire-pizza": [
                (
                    "Woodfire Pizzas",
                    "Margherita Classica",
                    "360.00",
                    "VEG",
                    "San Marzano tomatoes, fior di latte mozzarella, fresh basil.",
                ),
                (
                    "Woodfire Pizzas",
                    "Pepperoni Diavola",
                    "450.00",
                    "NON_VEG",
                    "Artisan pepperoni, chili honey drizzle, aged provolone.",
                ),
            ],
            "wok-and-bao-house": [
                (
                    "Baos & Dim Sum",
                    "Crispy Tofu Gua Bao",
                    "240.00",
                    "VEG",
                    "Fluffy steamed bao stuffed with glazed crispy tofu and pickled slaw.",
                ),
                (
                    "Noodles",
                    "Dan Dan Chili Noodles",
                    "290.00",
                    "NON_VEG",
                    "Hand-pulled noodles with savory minced chicken and chili oil.",
                ),
            ],
        }

        seeded_items = []
        for rest in created_restaurants:
            menu, _ = Menu.objects.get_or_create(restaurant=rest, name="All Day Menu")
            for cat_name, item_name, price, dietary, desc in menu_items_map.get(rest.slug, []):
                cat, _ = FoodCategory.objects.get_or_create(restaurant=rest, menu=menu, name=cat_name)
                item_slug = item_name.lower().replace(" ", "-").replace("(", "").replace(")", "")
                item, created = FoodItem.objects.get_or_create(
                    restaurant=rest,
                    slug=item_slug,
                    defaults={
                        "category": cat,
                        "name": item_name,
                        "description": desc,
                        "price": Decimal(price),
                        "dietary_type": dietary,
                        "is_available": True,
                        "is_featured": True,
                        "image_url": rest.cover_image_url,
                    },
                )
                seeded_items.append(item)
                if created:
                    grp = CustomizationGroup.objects.create(
                        food_item=item, name="Portion Size", selection_type="SINGLE", is_required=False
                    )
                    CustomizationOption.objects.create(group=grp, name="Regular", additional_price=Decimal("0.00"))
                    CustomizationOption.objects.create(group=grp, name="Large", additional_price=Decimal("70.00"))

        # Inventory
        InventoryItem.objects.get_or_create(
            restaurant=primary_rest,
            sku="ING-CHICK-01",
            defaults={
                "ingredient_name": "Boneless Chicken",
                "unit": "kg",
                "current_stock": Decimal("25.000"),
                "low_stock_threshold": Decimal("5.000"),
            },
        )
        InventoryItem.objects.get_or_create(
            restaurant=primary_rest,
            sku="ING-PAN-01",
            defaults={
                "ingredient_name": "Fresh Paneer",
                "unit": "kg",
                "current_stock": Decimal("4.000"),
                "low_stock_threshold": Decimal("5.000"),
            },
        )

        # Coupons, Promotions, Subscriptions, Platform Settings
        now = timezone.now()
        Coupon.objects.get_or_create(
            code="WELCOME50",
            defaults={
                "description": "50% off up to Rs.120 on your first QuickBite order",
                "discount_type": Coupon.DiscountType.PERCENTAGE,
                "discount_value": Decimal("50.00"),
                "min_order_value": Decimal("149.00"),
                "max_discount_amount": Decimal("120.00"),
                "valid_from": now - timedelta(days=1),
                "valid_until": now + timedelta(days=90),
                "is_first_order_only": False,
            },
        )
        Coupon.objects.get_or_create(
            code="FLAT100",
            defaults={
                "description": "Flat Rs.100 off on orders above Rs.499",
                "discount_type": Coupon.DiscountType.FIXED,
                "discount_value": Decimal("100.00"),
                "min_order_value": Decimal("499.00"),
                "valid_from": now - timedelta(days=1),
                "valid_until": now + timedelta(days=90),
            },
        )
        Promotion.objects.get_or_create(
            title="Weekend Feast Festival",
            defaults={
                "description": "Up to 30% off across verified neighborhood kitchens.",
                "discount_text": "UP TO 30% OFF",
                "start_date": now - timedelta(days=1),
                "end_date": now + timedelta(days=30),
            },
        )
        SubscriptionPlan.objects.get_or_create(
            slug="quickbite-plus",
            defaults={
                "name": "QuickBite Plus",
                "price_monthly": Decimal("149.00"),
                "free_delivery_min_order": Decimal("199.00"),
            },
        )
        PlatformSetting.objects.get_or_create(
            key="default_tax_rate_percent",
            defaults={"value": "5.0", "description": "Standard GST rate applied to food orders", "is_public": True},
        )

        # Sample Orders (Delivered + Preparing)
        if not Order.objects.exists() and seeded_items:
            first_item = seeded_items[0]
            order1 = Order.objects.create(
                order_number="QB-DEMO-1001",
                customer=users["customer"],
                restaurant=primary_rest,
                branch=primary_rest.branches.first(),
                delivery_address=addr1,
                delivery_address_snapshot={"street_address": addr1.street_address, "city": addr1.city},
                status=Order.Status.DELIVERED,
                payment_method="UPI",
                subtotal=Decimal("320.00"),
                discount_amount=Decimal("0.00"),
                delivery_fee=Decimal("29.00"),
                tax_amount=Decimal("16.00"),
                grand_total=Decimal("365.00"),
                placed_at=now - timedelta(hours=4),
                delivered_at=now - timedelta(hours=3),
            )
            OrderItem.objects.create(
                order=order1,
                food_item=first_item,
                food_item_name=first_item.name,
                quantity=1,
                unit_price=first_item.price,
                line_total=first_item.price,
            )
            OrderStatusHistory.objects.create(
                order=order1,
                previous_status="CART",
                new_status=Order.Status.DELIVERED,
                updated_by=users["customer"],
                reason="Seeded delivered order",
            )
            Payment.objects.create(
                order=order1,
                customer=users["customer"],
                amount=order1.grand_total,
                payment_method="UPI",
                status=Payment.Status.SUCCESS,
                idempotency_key="seed-pay-1001",
                gateway_transaction_id="SBX-SEED1001",
                verified_at=now - timedelta(hours=4),
            )
            InvoiceService.create_for_order(order1)
            DeliveryAssignment.objects.create(
                order=order1,
                partner=dp_profile,
                assigned_by=users["delivery_manager"],
                status=DeliveryAssignment.Status.DELIVERED,
                delivered_at=now - timedelta(hours=3),
            )
            DeliveryEarning.objects.create(
                partner=dp_profile,
                order=order1,
                base_fee=Decimal("35.00"),
                distance_bonus=Decimal("15.00"),
                total_earning=Decimal("50.00"),
            )
            Review.objects.create(
                customer=users["customer"],
                restaurant=primary_rest,
                order=order1,
                rating=5,
                title="Hot and flavorful!",
                comment="Arrived right on time and the butter chicken was super rich.",
            )

            # Active order in ACCEPTED -> Kitchen Ticket NEW
            order2 = Order.objects.create(
                order_number="QB-DEMO-1002",
                customer=customer2,
                restaurant=primary_rest,
                branch=primary_rest.branches.first(),
                delivery_address_snapshot={"street_address": "18 Church Street", "city": "Bengaluru"},
                status=Order.Status.ACCEPTED,
                payment_method="COD",
                subtotal=Decimal("280.00"),
                delivery_fee=Decimal("29.00"),
                tax_amount=Decimal("14.00"),
                grand_total=Decimal("323.00"),
                placed_at=now - timedelta(minutes=10),
            )
            OrderItem.objects.create(
                order=order2,
                food_item=seeded_items[1],
                food_item_name=seeded_items[1].name,
                quantity=1,
                unit_price=seeded_items[1].price,
                line_total=seeded_items[1].price,
            )
            KitchenService.create_ticket_for_order(order2)

            ticket = SupportTicket.objects.create(
                ticket_number="TKT-DEMO-001",
                customer=users["customer"],
                order=order1,
                subject="Need GST invoice copy",
                description="Could you please confirm my GST invoice number for order QB-DEMO-1001?",
                status=SupportTicket.Status.OPEN,
            )
            Complaint.objects.create(
                customer=users["customer"],
                order=order1,
                support_ticket=ticket,
                category=Complaint.Category.OTHER,
                description="Invoice clarification request.",
            )

        self.stdout.write(self.style.SUCCESS("QuickBite seed data created successfully!"))
