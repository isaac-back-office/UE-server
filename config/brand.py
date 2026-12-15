"""Centralized Urban Elite brand and placeholder configuration.

Single source of truth for brand identity, order reference prefix, cookie
names, and unprovided contact/legal placeholders read from environment
variables. Every ``REPLACE_ME_*`` default must be supplied before going live.
"""

from decouple import config

STORE_NAME = "Urban Elite Appliances"
STORE_SHORT_NAME = "Urban Elite"
STORE_TAGLINE = "Quality appliances for modern living."
STORE_LEGAL_NAME = config("STORE_LEGAL_NAME", default="REPLACE_ME_LEGAL_ENTITY")
STORE_DOMAIN = config("STORE_DOMAIN", default="REPLACE_ME_DOMAIN")
STAFF_DOMAIN = config("STAFF_DOMAIN", default="REPLACE_ME_STAFF_DOMAIN")

API_TITLE = f"{STORE_NAME} Store API"
API_DESCRIPTION = f"{STORE_NAME} backend: Kenyan home-appliance e-commerce platform"

SHOP_ADDRESS = config("SHOP_ADDRESS", default="REPLACE_ME_SHOP_ADDRESS")
GOOGLE_MAPS_URL = config("GOOGLE_MAPS_URL", default="REPLACE_ME_GOOGLE_MAPS_URL")
GOOGLE_MAPS_EMBED_URL = config(
    "GOOGLE_MAPS_EMBED_URL", default="REPLACE_ME_GOOGLE_MAPS_EMBED_URL"
)
CONTACT_EMAIL = config("CONTACT_EMAIL", default="REPLACE_ME_CONTACT_EMAIL")
PRIVACY_EMAIL = config("PRIVACY_EMAIL", default="REPLACE_ME_PRIVACY_EMAIL")
ORDER_INTAKE_EMAIL = config(
    "ORDER_INTAKE_EMAIL", default="REPLACE_ME_ORDER_INTAKE_EMAIL"
)
SUPPORT_PHONE = config("SUPPORT_PHONE", default="REPLACE_ME_SUPPORT_PHONE")
WHATSAPP_BUSINESS_NUMBER = config(
    "WHATSAPP_BUSINESS_NUMBER", default="REPLACE_ME_WHATSAPP_NUMBER"
)
DEFAULT_FROM_EMAIL_DEFAULT = "REPLACE_ME_DEFAULT_FROM_EMAIL"
ORDER_FROM_EMAIL_DEFAULT = "REPLACE_ME_ORDER_FROM_EMAIL"
COURIER_NAME = config("COURIER_NAME", default="REPLACE_ME_COURIER_NAME")
FACEBOOK_URL = config("FACEBOOK_URL", default="REPLACE_ME_FACEBOOK_URL")
INSTAGRAM_URL = config("INSTAGRAM_URL", default="REPLACE_ME_INSTAGRAM_URL")
TIKTOK_URL = config("TIKTOK_URL", default="REPLACE_ME_TIKTOK_URL")
KRA_PIN = config("KRA_PIN", default="REPLACE_ME_KRA_PIN")
BUSINESS_REGISTRATION_NUMBER = config(
    "BUSINESS_REGISTRATION_NUMBER", default="REPLACE_ME_BUSINESS_REG_NUMBER"
)

# Delivery-fee settings seeded into SiteConfig. Leave the mode blank to omit
# delivery pricing markup until the business publishes its fee structure.
SHIPPING_NAIROBI_MODE = config("SHIPPING_NAIROBI_MODE", default="").strip().lower()
SHIPPING_NAIROBI_RATE = config("SHIPPING_NAIROBI_RATE", default="").strip()
SHIPPING_REST_OF_KENYA_MODE = (
    config("SHIPPING_REST_OF_KENYA_MODE", default="").strip().lower()
)
SHIPPING_REST_OF_KENYA_RATE = config("SHIPPING_REST_OF_KENYA_RATE", default="").strip()
SHIPPING_HANDLING_DAYS_MIN = config("SHIPPING_HANDLING_DAYS_MIN", default="").strip()
SHIPPING_HANDLING_DAYS_MAX = config("SHIPPING_HANDLING_DAYS_MAX", default="").strip()
SHIPPING_TRANSIT_DAYS_MIN = config("SHIPPING_TRANSIT_DAYS_MIN", default="").strip()
SHIPPING_TRANSIT_DAYS_MAX = config("SHIPPING_TRANSIT_DAYS_MAX", default="").strip()

INQUIRY_REFERENCE_PREFIX = "UE"
COOKIE_CONSENT_KEY = "urban-elite-tracking-consent"
COOKIE_WISHLIST_KEY = "urban-elite-wishlist"
COOKIE_CART_NAME = "urban_elite_cart"
COOKIE_VISITOR_NAME = "urban_elite_visitor"

DEFAULT_CURRENCY = "KES"
DEFAULT_LOCALE = "en-KE"
