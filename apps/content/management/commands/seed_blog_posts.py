"""Publish a small set of demo blog categories and posts.

Creates the demo categories and posts when their slugs are missing, leaving
existing rows untouched so staff edits are never silently overwritten. Safe
to run repeatedly; publishes nothing when everything already exists.

The copy is Urban Elite's own sample editorial content, adapted from the
retired Urban Elite store, so it contains no legacy Vifaar wording.
"""

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.content.models import BlogCategory, BlogPost
from apps.content.services import create_blog_category, create_blog_post

_CATEGORIES = [
    {
        "name": "Buying Guides",
        "slug": "buying-guides",
        "description": "Practical advice for choosing the right appliance.",
    },
    {
        "name": "Company News",
        "slug": "company-news",
        "description": "Announcements and updates from Urban Elite Appliances.",
    },
]

_POSTS = [
    {
        "title": "How to Choose the Right Refrigerator for Your Home",
        "slug": "choosing-the-right-refrigerator",
        "category_slug": "buying-guides",
        "excerpt": (
            "Capacity, energy rating, and layout are the three decisions that "
            "matter most when buying a fridge."
        ),
        "body": (
            "<h2>Start with capacity</h2>"
            "<p>Measure the space you have and match it to the litres you "
            "need: roughly 100 litres per person plus extra for bulk "
            "shopping.</p>"
            "<h2>Check the energy rating</h2>"
            "<p>A more efficient fridge costs less to run over its lifetime. "
            "Look for inverter compressors, which are quieter and cheaper to "
            "operate.</p>"
            "<h2>Pick a layout</h2>"
            "<p>Top-freezer models are affordable; side-by-side and French-door "
            "layouts offer easier access and more premium features.</p>"
        ),
        "meta_title": "How to Choose the Right Refrigerator",
        "meta_description": (
            "A short guide to picking a refrigerator by capacity, energy "
            "rating, and layout."
        ),
    },
    {
        "title": "Five Ways to Get More from Your Washing Machine",
        "slug": "five-ways-to-get-more-from-your-washing-machine",
        "category_slug": "buying-guides",
        "excerpt": (
            "Simple habits that keep your laundry clean and extend the life "
            "of your machine."
        ),
        "body": (
            "<h2>Load it right</h2>"
            "<p>Fill the drum but leave room for clothes to tumble. "
            "Overloading wears the bearings and leaves detergent behind.</p>"
            "<h2>Use the correct dose</h2>"
            "<p>More detergent is not cleaner laundry. Measure for your load "
            "size and water hardness.</p>"
            "<h2>Mind the temperature</h2>"
            "<p>Modern detergents work well at low temperatures, saving "
            "energy on every wash.</p>"
            "<h2>Clean the filter</h2>"
            "<p>Check lint filters and door seals monthly to prevent odours "
            "and drainage faults.</p>"
            "<h2>Level the machine</h2>"
            "<p>A level machine spins more quietly and puts less stress on "
            "the drum.</p>"
        ),
        "meta_title": "Five Ways to Get More from Your Washing Machine",
        "meta_description": (
            "Everyday tips to keep laundry clean and extend the life of your "
            "washing machine."
        ),
    },
    {
        "title": "Urban Elite Appliances Opens a New Showroom",
        "slug": "new-showroom-opening",
        "category_slug": "company-news",
        "excerpt": (
            "We have opened a dedicated appliance showroom so customers can "
            "see products in person before ordering."
        ),
        "body": (
            "<p>We are delighted to announce the opening of our new showroom, "
            "where customers can explore our full range of kitchen and home "
            "appliances with expert advice on hand.</p>"
            "<p>Visit us to compare models side by side and take advantage of "
            "launch-week offers.</p>"
        ),
        "meta_title": "Urban Elite Appliances Opens a New Showroom",
        "meta_description": (
            "Our new appliance showroom is open, with expert advice and "
            "launch-week offers."
        ),
    },
]


class Command(BaseCommand):
    """Seed the demo blog categories and posts."""

    help = "Create missing demo blog categories and posts."

    def handle(self, *args, **options):
        """Create missing categories and posts.

        Args:
            *args: unused positional arguments.
            **options: unused command options.
        """
        created_categories = 0
        created_posts = 0
        with transaction.atomic():
            for entry in _CATEGORIES:
                if not BlogCategory.objects.filter(slug=entry["slug"]).exists():
                    create_blog_category(
                        name=entry["name"],
                        slug=entry["slug"],
                        description=entry["description"],
                        is_active=True,
                    )
                    created_categories += 1
            for entry in _POSTS:
                if BlogPost.objects.filter(slug=entry["slug"]).exists():
                    continue
                category = BlogCategory.objects.filter(
                    slug=entry["category_slug"]
                ).first()
                create_blog_post(
                    title=entry["title"],
                    slug=entry["slug"],
                    body=entry["body"],
                    excerpt=entry["excerpt"],
                    category=category,
                    status="published",
                    published_at=timezone.now(),
                    meta_title=entry["meta_title"],
                    meta_description=entry["meta_description"],
                )
                created_posts += 1
        self.stdout.write(
            self.style.SUCCESS(
                f"Blog seed: {created_categories} categories, "
                f"{created_posts} posts created."
            )
        )
