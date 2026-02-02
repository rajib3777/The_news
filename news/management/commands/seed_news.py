from django.core.management.base import BaseCommand
from django.contrib.auth.models import User, Group
from django.utils import timezone
from faker import Faker
import random

from news.models import (
    Category,
    Tag,
    Article,
    Comment,
    Page,
    AdSlot,
    NewsletterSubscriber,
    CategoryTranslation,
    TagTranslation,
    ArticleTranslation,
    PageTranslation,
)

fake = Faker()


class Command(BaseCommand):
    help = "Seed demo data for Bangladesh Today"

    def add_arguments(self, parser):
        parser.add_argument("--articles", type=int, default=120)
        parser.add_argument("--comments", type=int, default=300)
        parser.add_argument("--users", type=int, default=12)

    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING("Seeding data..."))

        articles_count = options["articles"]
        comments_count = options["comments"]
        users_count = options["users"]

        # -------------------------------------------------
        # Groups
        # -------------------------------------------------
        for g in ["Reporter", "Editor", "Admin"]:
            Group.objects.get_or_create(name=g)

        # -------------------------------------------------
        # Users
        # -------------------------------------------------
        users = []
        for i in range(users_count):
            username = f"user{i+1}"
            u, _ = User.objects.get_or_create(
                username=username,
                defaults={
                    "email": f"{username}@example.com",
                    "first_name": fake.first_name(),
                    "last_name": fake.last_name(),
                },
            )
            if not u.password:
                u.set_password("password123")
                u.save()
            users.append(u)

        # -------------------------------------------------
        # Categories
        # -------------------------------------------------
        categories = []
        for name in ["Politics", "Business", "Sports", "World", "Technology", "Entertainment"]:
            c, _ = Category.objects.get_or_create(
                name=name,
                defaults={"description": fake.sentence()},
            )
            categories.append(c)

            # Translations
            for lang in ["bn", "hi", "ur", "zh", "ja"]:
                CategoryTranslation.objects.get_or_create(
                    category=c,
                    lang=lang,
                    defaults={
                        "name": f"{name} ({lang.upper()})",
                        "description": fake.sentence(),
                    },
                )

        # -------------------------------------------------
        # Tags
        # -------------------------------------------------
        tags = []
        for name in ["Breaking", "Exclusive", "Trending", "Opinion"]:
            t, _ = Tag.objects.get_or_create(name=name)
            tags.append(t)

            for lang in ["bn", "hi", "ur", "zh", "ja"]:
                TagTranslation.objects.get_or_create(
                    tag=t,
                    lang=lang,
                    defaults={"name": f"{name} ({lang.upper()})"},
                )

        # -------------------------------------------------
        # Pages
        # -------------------------------------------------
        Page.objects.get_or_create(
            slug="about",
            defaults={
                "title": "About Us",
                "content": "Bangladesh Today is an independent digital news platform.",
                "is_published": True,
            },
        )

        Page.objects.get_or_create(
            slug="contact",
            defaults={
                "title": "Contact",
                "content": "Email: contact@bangladeshtoday.example\nPhone: +880-0000-000000",
                "is_published": True,
            },
        )

        # -------------------------------------------------
        # Articles
        # -------------------------------------------------
        articles = []
        for i in range(articles_count):
            art = Article.objects.create(
                title=fake.sentence(nb_words=8),
                excerpt=fake.paragraph(nb_sentences=2),
                content="\n\n".join(fake.paragraphs(5)),
                category=random.choice(categories),
                author=random.choice(users),
                status="published",
                published_at=timezone.now(),
                views=random.randint(0, 5000),
                is_breaking=random.choice([True, False]),
                is_featured=random.choice([True, False]),
            )
            art.tags.set(random.sample(tags, k=random.randint(1, len(tags))))
            articles.append(art)

            for lang in ["bn", "hi", "ur", "zh", "ja"]:
                ArticleTranslation.objects.get_or_create(
                    article=art,
                    lang=lang,
                    defaults={
                        "title": f"{art.title} ({lang.upper()})",
                        "excerpt": fake.paragraph(nb_sentences=2),
                        "content": "\n\n".join(fake.paragraphs(4)),
                    },
                )

        # -------------------------------------------------
        # Comments
        # -------------------------------------------------
        for _ in range(comments_count):
            Comment.objects.create(
                article=random.choice(articles),
                name=fake.name(),
                email=fake.email(),
                body=fake.sentence(),
                is_approved=True,
            )

        # -------------------------------------------------
        # Ads
        # -------------------------------------------------
        for place in ["header", "sidebar", "in_article", "footer"]:
            AdSlot.objects.get_or_create(
                name=f"{place.title()} Ad",
                placement=place,
                defaults={
                    "target_url": "https://example.com",
                    "priority": random.randint(1, 10),
                },
            )

        self.stdout.write(self.style.SUCCESS("✅ Seeding completed successfully"))
