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
CONTACT_EMAIL = config("CONTACT_EMAIL", default="REPLACE_ME_CONTACT_EMAIL")
DEFAULT_FROM_EMAIL_DEFAULT = "REPLACE_ME_DEFAULT_FROM_EMAIL"
ORDER_FROM_EMAIL_DEFAULT = "REPLACE_ME_ORDER_FROM_EMAIL"
COURIER_NAME = config("COURIER_NAME", default="REPLACE_ME_COURIER_NAME")

INQUIRY_REFERENCE_PREFIX = "UE"
COOKIE_CONSENT_KEY = "urban-elite-tracking-consent"
COOKIE_WISHLIST_KEY = "urban-elite-wishlist"
COOKIE_CART_NAME = "estore_cart"

DEFAULT_CURRENCY = "KES"
DEFAULT_LOCALE = "en-KE"
