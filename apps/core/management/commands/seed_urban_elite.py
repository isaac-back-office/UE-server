"""Seed Urban Elite business settings, catalogue, and editorial content.

This is the one-command bootstrap for a fresh Urban Elite database. It:

* fills the ``SiteConfig`` singleton with Urban Elite branding, Kenyan
  business facts (where configured), VAT/return/shipping defaults;
* publishes the canonical policy pages (``seed_policy_pages``);
* syncs the courier delivery areas (``sync_delivery_areas``);
* creates a small, clearly fake sample catalogue (categories, brands,
  manual/smart collections, products, and product FAQs);
* publishes the demo blog posts and a storefront FAQ page.

Every write is idempotent: rows are matched by slug/SKU and existing staff
edits are left untouched. Pass ``--no-sample-catalogue`` on production so
real staff-entered products are the only catalogue rows, and
``--no-demo-content`` to skip the sample blog posts/FAQ page.
"""

from datetime import timedelta
from decimal import Decimal, InvalidOperation

from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.catalog.models import Brand, Category, Product, ProductFAQ
from apps.collections.models import Collection, CollectionMembership
from apps.content.models import ContentPage
from apps.content.services import create_page
from apps.core.models import SiteConfig
from apps.promotions.models import Discount
from config import brand

_SAMPLE_CATEGORIES = [
    (
        "refrigeration",
        "Refrigeration",
        None,
        "Fridges, freezers, and cold storage for the modern kitchen.",
        0,
    ),
    (
        "fridges-freezers",
        "Fridges & Freezers",
        "refrigeration",
        "Double-door, single-door, side-by-side, and chest freezers.",
        1,
    ),
    (
        "laundry",
        "Laundry",
        None,
        "Washing machines, dryers, and laundry care.",
        10,
    ),
    (
        "washing-machines",
        "Washing Machines",
        "laundry",
        "Front-load and top-load washing machines.",
        11,
    ),
    (
        "dryers",
        "Dryers",
        "laundry",
        "Vented and condenser tumble dryers.",
        12,
    ),
    (
        "cooking",
        "Cooking",
        None,
        "Cookers, ovens, hobs, and microwaves.",
        20,
    ),
    (
        "cookers-ovens",
        "Cookers & Ovens",
        "cooking",
        "Gas and electric cookers, built-in ovens.",
        21,
    ),
    (
        "microwaves",
        "Microwaves",
        "cooking",
        "Solo, grill, and convection microwaves.",
        22,
    ),
    (
        "tv-audio",
        "TVs & Audio",
        None,
        "Televisions, soundbars, and home entertainment.",
        30,
    ),
    (
        "televisions",
        "Televisions",
        "tv-audio",
        "Smart TVs and LED televisions.",
        31,
    ),
    (
        "soundbars",
        "Soundbars & Speakers",
        "tv-audio",
        "Soundbars and compact home speakers.",
        32,
    ),
    (
        "small-appliances",
        "Small Kitchen Appliances",
        None,
        "Everyday countertop appliances that make cooking easier.",
        40,
    ),
    (
        "blenders",
        "Blenders",
        "small-appliances",
        "Blenders for smoothies, soups, and sauces.",
        41,
    ),
    (
        "kettles",
        "Kettles",
        "small-appliances",
        "Electric kettles and hot-water dispensers.",
        42,
    ),
]

_SAMPLE_BRANDS = [
    ("northline", "Northline", "Sample brand used for demo catalogue rows."),
    ("hearth-co", "Hearth & Co", "Sample brand used for demo catalogue rows."),
    ("lumen", "Lumen", "Sample brand used for demo catalogue rows."),
    ("verdant", "Verdant", "Sample brand used for demo catalogue rows."),
]

_SAMPLE_PRODUCTS = [
    {
        "name": "Northline 260L Double-Door Fridge (Sample)",
        "slug": "sample-northline-260l-fridge",
        "sku": "UE-SAMPLE-FR-260",
        "category": "fridges-freezers",
        "brand": "northline",
        "price": "54990.00",
        "compare_at_price": "62990.00",
        "short_description": "Frost-free double-door fridge with an inverter compressor.",
        "description": (
            "<p>A sample 260-litre frost-free refrigerator used to demonstrate "
            "the Urban Elite catalogue. It is not a real product.</p>"
        ),
        "specs": {
            "capacity": "260 L",
            "energy_rating": "A+",
            "defrost": "Frost free",
            "finish": "Brushed steel",
        },
        "features": [
            "Inverter compressor",
            "Adjustable glass shelves",
            "Crisper drawer",
            "Reversible doors",
        ],
        "warranty_duration_months": 24,
        "is_featured": True,
        "requires_two_person_delivery": True,
    },
    {
        "name": "Northline 200L Chest Freezer (Sample)",
        "slug": "sample-northline-200l-chest-freezer",
        "sku": "UE-SAMPLE-FZ-200",
        "category": "fridges-freezers",
        "brand": "northline",
        "price": "36990.00",
        "short_description": "Fast-freezing chest freezer with a lockable lid.",
        "description": (
            "<p>A sample 200-litre chest freezer for bulk storage. Demo data "
            "only, not a live product.</p>"
        ),
        "specs": {"capacity": "200 L", "defrost": "Manual", "colour": "White"},
        "features": ["Fast freeze", "Removable basket", "Lockable lid"],
        "warranty_duration_months": 24,
    },
    {
        "name": "Verdant 8kg Front-Load Washer (Sample)",
        "slug": "sample-verdant-8kg-washer",
        "sku": "UE-SAMPLE-WM-800",
        "category": "washing-machines",
        "brand": "verdant",
        "price": "47990.00",
        "compare_at_price": "52990.00",
        "short_description": "8kg front-load washing machine with 15 programmes.",
        "description": (
            "<p>A sample 8kg front-load washing machine with a quiet inverter "
            "motor. Demo data only.</p>"
        ),
        "specs": {
            "capacity": "8 kg",
            "spin_speed": "1400 rpm",
            "load_type": "Front load",
        },
        "features": ["15 wash programmes", "Delay start", "Child lock"],
        "warranty_duration_months": 24,
        "is_featured": True,
        "requires_two_person_delivery": True,
    },
    {
        "name": "Verdant 7kg Vented Dryer (Sample)",
        "slug": "sample-verdant-7kg-dryer",
        "sku": "UE-SAMPLE-DR-700",
        "category": "dryers",
        "brand": "verdant",
        "price": "39990.00",
        "short_description": "7kg vented tumble dryer with sensor drying.",
        "description": (
            "<p>A sample 7kg vented tumble dryer for the demo catalogue.</p>"
        ),
        "specs": {"capacity": "7 kg", "type": "Vented"},
        "features": ["Sensor drying", "Anti-crease", "Reverse tumble"],
        "warranty_duration_months": 24,
    },
    {
        "name": "Hearth & Co 4-Burner Gas Cooker (Sample)",
        "slug": "sample-hearth-4-burner-cooker",
        "sku": "UE-SAMPLE-CK-400",
        "category": "cookers-ovens",
        "brand": "hearth-co",
        "price": "32990.00",
        "short_description": "Freestanding 4-burner gas cooker with a 60L oven.",
        "description": (
            "<p>A sample freestanding gas cooker with four burners and an "
            "oven. Demo data only.</p>"
        ),
        "specs": {"burners": "4", "oven_capacity": "60 L", "fuel": "Gas"},
        "features": ["Auto-ignition", "Grill function", "Oven light"],
        "warranty_duration_months": 24,
        "is_featured": True,
        "requires_professional_installation": True,
    },
    {
        "name": "Hearth & Co 25L Microwave (Sample)",
        "slug": "sample-hearth-25l-microwave",
        "sku": "UE-SAMPLE-MW-250",
        "category": "microwaves",
        "brand": "hearth-co",
        "price": "12990.00",
        "short_description": "25L countertop microwave with grill and 10 power levels.",
        "description": (
            "<p>A sample 25-litre microwave with grill for the Urban Elite "
            "demo catalogue.</p>"
        ),
        "specs": {"capacity": "25 L", "power": "900 W", "type": "Grill"},
        "features": ["10 power levels", "Timer", "Easy-clean interior"],
        "warranty_duration_months": 12,
    },
    {
        "name": "Lumen 43-inch Smart TV (Sample)",
        "slug": "sample-lumen-43-smart-tv",
        "sku": "UE-SAMPLE-TV-430",
        "category": "televisions",
        "brand": "lumen",
        "price": "28990.00",
        "compare_at_price": "32990.00",
        "short_description": "43-inch Full HD smart television with streaming apps.",
        "description": (
            "<p>A sample 43-inch smart TV with built-in streaming apps. Demo "
            "data only.</p>"
        ),
        "specs": {"screen_size": "43 in", "resolution": "Full HD", "smart": "Yes"},
        "features": ["Built-in Wi-Fi", "Two HDMI ports", "Voice remote"],
        "warranty_duration_months": 12,
        "is_featured": True,
    },
    {
        "name": "Lumen 2.1 Channel Soundbar (Sample)",
        "slug": "sample-lumen-2-1-soundbar",
        "sku": "UE-SAMPLE-SB-210",
        "category": "soundbars",
        "brand": "lumen",
        "price": "9990.00",
        "short_description": "2.1 channel soundbar with wireless subwoofer.",
        "description": ("<p>A sample 2.1 channel soundbar for the demo catalogue.</p>"),
        "specs": {
            "channels": "2.1",
            "subwoofer": "Wireless",
            "connectivity": "Bluetooth / HDMI",
        },
        "features": ["Wireless subwoofer", "Bluetooth", "Wall-mount kit"],
        "warranty_duration_months": 12,
    },
    {
        "name": "Northline 1.5L Blender (Sample)",
        "slug": "sample-northline-1-5l-blender",
        "sku": "UE-SAMPLE-BL-150",
        "category": "blenders",
        "brand": "northline",
        "price": "6490.00",
        "short_description": "1.5L jug blender with two speeds and pulse.",
        "description": (
            "<p>A sample 1.5-litre jug blender for smoothies and soups.</p>"
        ),
        "specs": {"capacity": "1.5 L", "power": "500 W", "speeds": "2 + pulse"},
        "features": ["Stainless steel blades", "Non-slip base", "Dishwasher-safe jug"],
        "warranty_duration_months": 12,
    },
    {
        "name": "Hearth & Co 1.7L Electric Kettle (Sample)",
        "slug": "sample-hearth-1-7l-kettle",
        "sku": "UE-SAMPLE-KT-170",
        "category": "kettles",
        "brand": "hearth-co",
        "price": "3490.00",
        "short_description": "1.7L cordless electric kettle with auto shut-off.",
        "description": (
            "<p>A sample 1.7-litre cordless electric kettle for the demo "
            "catalogue.</p>"
        ),
        "specs": {"capacity": "1.7 L", "power": "2200 W", "body": "Stainless steel"},
        "features": ["Auto shut-off", "Boil-dry protection", "Cordless serving"],
        "warranty_duration_months": 12,
    },
]

_SAMPLE_COLLECTIONS = [
    {
        "slug": "featured-picks",
        "name": "Featured Picks",
        "description": "A hand-picked sample selection for the homepage.",
        "display_location": "homepage",
        "sort_order": 0,
        "collection_type": "manual",
        "products": [
            "sample-northline-260l-fridge",
            "sample-verdant-8kg-washer",
            "sample-hearth-4-burner-cooker",
            "sample-lumen-43-smart-tv",
        ],
    },
    {
        "slug": "kitchen-essentials",
        "name": "Kitchen Essentials",
        "description": "Sample cookers, microwaves, and countertop helpers.",
        "display_location": "homepage",
        "sort_order": 1,
        "collection_type": "manual",
        "products": [
            "sample-hearth-4-burner-cooker",
            "sample-hearth-25l-microwave",
            "sample-northline-1-5l-blender",
            "sample-hearth-1-7l-kettle",
        ],
    },
    {
        "slug": "new-arrivals",
        "name": "New Arrivals",
        "description": "Products recently added to the catalogue.",
        "display_location": "homepage",
        "sort_order": 2,
        "collection_type": "smart",
        "smart_rule": "new_arrivals",
        "rule_window_days": 30,
    },
    {
        "slug": "on-sale",
        "name": "On Sale",
        "description": "Products currently carrying a compare-at price.",
        "display_location": "homepage",
        "sort_order": 3,
        "collection_type": "smart",
        "smart_rule": "on_sale",
        "rule_window_days": 30,
    },
]

_FAQ_PAGE = {
    "title": "Frequently Asked Questions",
    "slug": "faq",
    "meta_title": "Frequently Asked Questions | Urban Elite Appliances",
    "meta_description": (
        "Answers to common questions about ordering, delivery, payment, "
        "warranty, and returns at Urban Elite Appliances."
    ),
    "body": (
        "<h2>How do I place an order?</h2>"
        "<p>Add items to your cart, then send the order through WhatsApp or "
        "email. Our team confirms availability, price, payment, and delivery "
        "with you directly.</p>"
        "<h2>How much is delivery?</h2>"
        "<p>Delivery cost depends on your order and location. We confirm it "
        "with you before anything is dispatched.</p>"
        "<h2>Which payment methods do you accept?</h2>"
        "<p>M-Pesa, bank transfer, and cash on delivery on qualifying orders.</p>"
        "<h2>Do appliances come with a warranty?</h2>"
        "<p>Yes. Every appliance carries warranty cover, and the terms for "
        "your model are stated on its product page.</p>"
        "<h2>What if I change my mind after ordering?</h2>"
        "<p>Unshipped orders can be cancelled free of charge. Delivered items "
        "can be returned within the cooling-off period when unused and in "
        "their original packaging.</p>"
        "<h2>Do you install large appliances?</h2>"
        "<p>Yes. Products that need professional installation or two-person "
        "delivery are marked on the product page, and our team arranges setup "
        "with you.</p>"
    ),
}


def _configured(value):
    """Return a deployment value only when it is not a REPLACE_ME placeholder."""
    value = (value or "").strip()
    return "" if not value or value.startswith("REPLACE_ME_") else value


def _decimal(value):
    """Parse an optional decimal string, returning None when unset/invalid."""
    value = (value or "").strip()
    if not value:
        return None
    try:
        return Decimal(value)
    except InvalidOperation:
        return None


def _count(value):
    """Parse an optional whole-number string, returning None when unset/invalid."""
    value = (value or "").strip()
    if not value:
        return None
    try:
        number = int(value)
    except ValueError:
        return None
    return number if number >= 0 else None


class Command(BaseCommand):
    """Seed a fresh Urban Elite database with settings and demo content."""

    help = (
        "Seed Urban Elite settings, policy pages, delivery areas, and demo catalogue."
    )

    def add_arguments(self, parser):
        """Register the production-safe skip flags."""
        parser.add_argument(
            "--no-sample-catalogue",
            action="store_true",
            help="Skip categories, brands, collections, sample products, and FAQs.",
        )
        parser.add_argument(
            "--no-demo-content",
            action="store_true",
            help="Skip sample blog posts and the FAQ content page.",
        )

    def handle(self, *args, **options):
        """Run the seed pipeline in dependency order."""
        self._seed_settings()
        self.stdout.write(self.style.SUCCESS("Site settings seeded."))

        if not options["no_sample_catalogue"]:
            with transaction.atomic():
                self._seed_catalogue()
            self.stdout.write(self.style.SUCCESS("Sample catalogue seeded."))
        if not options["no_demo_content"]:
            call_command("seed_blog_posts")
            self._seed_faq_page()
            self.stdout.write(self.style.SUCCESS("Demo editorial content seeded."))

        call_command("seed_policy_pages")
        call_command("sync_delivery_areas")
        self.stdout.write(self.style.SUCCESS("Urban Elite seed complete."))

    def _seed_settings(self):
        """Fill SiteConfig with Urban Elite defaults without clobbering edits."""
        config = SiteConfig.load()
        settings = dict(config.settings or {})
        changed = []

        def fill(field, value):
            """Assign a model field when it is blank and value is usable."""
            if value in (None, "", []):
                return
            if getattr(config, field) in (None, ""):
                setattr(config, field, value)
                changed.append(field)

        if config.site_name.strip() in ("", "My Store"):
            config.site_name = brand.STORE_NAME
            changed.append("site_name")
        fill("tagline", brand.STORE_TAGLINE)
        fill("domain", _configured(brand.STORE_DOMAIN))
        fill("contact_email", _configured(brand.CONTACT_EMAIL))
        fill("support_phone", _configured(brand.SUPPORT_PHONE))
        fill("whatsapp_number", _configured(brand.WHATSAPP_BUSINESS_NUMBER))
        fill("order_intake_email", _configured(brand.ORDER_INTAKE_EMAIL))
        fill("physical_address", _configured(brand.SHOP_ADDRESS))
        fill("kra_pin", _configured(brand.KRA_PIN))
        fill(
            "business_registration_number",
            _configured(brand.BUSINESS_REGISTRATION_NUMBER),
        )
        fill("facebook_url", _configured(brand.FACEBOOK_URL))
        fill("instagram_url", _configured(brand.INSTAGRAM_URL))
        fill("tiktok_url", _configured(brand.TIKTOK_URL))

        settings.setdefault("currency", brand.DEFAULT_CURRENCY)
        settings.setdefault("locale", brand.DEFAULT_LOCALE)
        settings.setdefault("product_type", "appliance")
        settings.setdefault("payment_methods", ["mpesa", "cod", "bank_transfer"])
        settings.setdefault("default_payment_method", "mpesa")
        settings.setdefault("shipping_is_vatable", True)
        settings.setdefault("show_energy_efficiency_trust", False)
        if _configured(brand.WHATSAPP_BUSINESS_NUMBER):
            settings.setdefault(
                "whatsapp_number", _configured(brand.WHATSAPP_BUSINESS_NUMBER)
            )
        if _configured(brand.ORDER_INTAKE_EMAIL):
            settings.setdefault(
                "order_intake_email", _configured(brand.ORDER_INTAKE_EMAIL)
            )
        if settings != (config.settings or {}):
            config.settings = settings
            changed.append("settings")

        fill("return_policy_category", "finite_window")
        fill("return_policy_days", 7)
        fill("return_policy_method", "return_in_store")
        fill("return_policy_fees", "free_return")
        fill("return_policy_country", "KE")
        fill(
            "return_policy_summary",
            "Unused items in their original packaging can be returned within "
            "7 days of delivery. Unshipped orders can be cancelled free of "
            "charge.",
        )
        fill("shipping_nairobi_mode", brand.SHIPPING_NAIROBI_MODE)
        fill("shipping_nairobi_rate", _decimal(brand.SHIPPING_NAIROBI_RATE))
        fill("shipping_rest_of_kenya_mode", brand.SHIPPING_REST_OF_KENYA_MODE)
        fill(
            "shipping_rest_of_kenya_rate",
            _decimal(brand.SHIPPING_REST_OF_KENYA_RATE),
        )
        fill("shipping_handling_days_min", _count(brand.SHIPPING_HANDLING_DAYS_MIN))
        fill("shipping_handling_days_max", _count(brand.SHIPPING_HANDLING_DAYS_MAX))
        fill("shipping_transit_days_min", _count(brand.SHIPPING_TRANSIT_DAYS_MIN))
        fill("shipping_transit_days_max", _count(brand.SHIPPING_TRANSIT_DAYS_MAX))
        fill("shipping_destination_country", "KE")
        fill(
            "shipping_policy_summary",
            "We deliver across Kenya. Delivery cost depends on your order and "
            "location and is confirmed with you before dispatch.",
        )

        if changed:
            config.save()

    def _seed_catalogue(self):
        """Create the sample category tree, brands, products, and collections."""
        categories = {}
        for slug, name, parent_slug, description, sort_order in _SAMPLE_CATEGORIES:
            category, _created = Category.objects.get_or_create(
                slug=slug,
                defaults={
                    "name": name,
                    "parent": categories.get(parent_slug),
                    "description": description,
                    "sort_order": sort_order,
                    "is_active": True,
                },
            )
            categories[slug] = category

        brands = {}
        for slug, name, description in _SAMPLE_BRANDS:
            brand_obj, _created = Brand.objects.get_or_create(
                slug=slug,
                defaults={
                    "name": name,
                    "description": description,
                    "is_authorized_dealer": True,
                },
            )
            brands[slug] = brand_obj

        products = {}
        for entry in _SAMPLE_PRODUCTS:
            product, _created = Product.objects.get_or_create(
                sku=entry["sku"],
                defaults={
                    "name": entry["name"],
                    "slug": entry["slug"],
                    "category": categories.get(entry["category"]),
                    "brand": brands.get(entry["brand"]),
                    "price": Decimal(entry["price"]),
                    "compare_at_price": _decimal(entry.get("compare_at_price")),
                    "short_description": entry.get("short_description", ""),
                    "description": entry["description"],
                    "specs": entry.get("specs", {}),
                    "features": entry.get("features", []),
                    "warranty_duration_months": entry.get("warranty_duration_months"),
                    "is_featured": entry.get("is_featured", False),
                    "requires_professional_installation": entry.get(
                        "requires_professional_installation", False
                    ),
                    "requires_two_person_delivery": entry.get(
                        "requires_two_person_delivery", False
                    ),
                    "stock_status": "in_stock",
                    "condition": "new",
                    "tax_class": "standard",
                },
            )
            products[entry["slug"]] = product
            self._seed_product_faqs(product)

        for entry in _SAMPLE_COLLECTIONS:
            collection, _created = Collection.objects.get_or_create(
                slug=entry["slug"],
                defaults={
                    "name": entry["name"],
                    "description": entry["description"],
                    "display_location": entry.get("display_location", ""),
                    "sort_order": entry.get("sort_order", 0),
                    "collection_type": entry["collection_type"],
                    "smart_rule": entry.get("smart_rule", ""),
                    "rule_window_days": entry.get("rule_window_days", 14),
                    "is_active": True,
                },
            )
            for index, product_slug in enumerate(entry.get("products", [])):
                product = products.get(product_slug)
                if product is None:
                    continue
                CollectionMembership.objects.get_or_create(
                    collection=collection,
                    product=product,
                    defaults={"sort_order": index},
                )

        self._seed_sample_discounts(products)

    def _seed_sample_discounts(self, products):
        """Seed demo promotions covering promotion-only and stacked cases."""
        now = timezone.now()
        sample_discounts = [
            {
                "name": "Sample Kitchen Promo (15% off)",
                "badge_text": "15% OFF",
                "discount_type": "percent",
                "value": Decimal("15.00"),
                "product_slug": "sample-hearth-4-burner-cooker",
            },
            {
                "name": "Sample Fridge Offer (10% off)",
                "badge_text": "10% OFF",
                "discount_type": "percent",
                "value": Decimal("10.00"),
                "product_slug": "sample-northline-260l-fridge",
            },
        ]
        for entry in sample_discounts:
            product = products.get(entry["product_slug"])
            if product is None:
                continue
            discount, created = Discount.objects.get_or_create(
                name=entry["name"],
                defaults={
                    "badge_text": entry["badge_text"],
                    "scope": "product",
                    "discount_type": entry["discount_type"],
                    "value": entry["value"],
                    "starts_at": now - timedelta(days=1),
                    "is_active": True,
                },
            )
            if created:
                discount.products.add(product)

    def _seed_product_faqs(self, product):
        """Attach a couple of sample FAQs to a product when it has none."""
        if product.faqs.exists():
            return
        ProductFAQ.objects.create(
            product=product,
            question="Does this product come with a warranty?",
            answer=(
                "Yes. Warranty cover is included and the exact terms are "
                "confirmed with your order."
            ),
            position=0,
        )
        ProductFAQ.objects.create(
            product=product,
            question="Is delivery and installation available?",
            answer=(
                "We deliver across Kenya and arrange professional installation "
                "where the product requires it. Delivery cost is confirmed "
                "before dispatch."
            ),
            position=1,
        )

    def _seed_faq_page(self):
        """Publish the storefront FAQ content page when it is missing."""
        if ContentPage.objects.filter(slug=_FAQ_PAGE["slug"]).exists():
            return
        create_page(
            title=_FAQ_PAGE["title"],
            slug=_FAQ_PAGE["slug"],
            body=_FAQ_PAGE["body"],
            is_published=True,
            meta_title=_FAQ_PAGE["meta_title"],
            meta_description=_FAQ_PAGE["meta_description"],
        )
