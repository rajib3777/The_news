from django.db import models
from django.contrib.auth import get_user_model
from django.utils.text import slugify
from django.utils import timezone

User = get_user_model()

class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        abstract = True

class Category(TimeStampedModel):
    name = models.CharField(max_length=120, unique=True)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    description = models.TextField(blank=True)
    class Meta:
        ordering = ("name",)
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)
    def __str__(self): return self.name

class Tag(TimeStampedModel):
    name = models.CharField(max_length=60, unique=True)
    slug = models.SlugField(max_length=80, unique=True, blank=True)
    class Meta:
        ordering = ("name",)
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)
    def __str__(self): return self.name

class AuthorProfile(TimeStampedModel):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="author_profile")
    display_name = models.CharField(max_length=120, blank=True)
    bio = models.TextField(blank=True)
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)

class AuditLog(TimeStampedModel):
    actor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="audit_actions")
    action = models.CharField(max_length=120)
    entity = models.CharField(max_length=120)
    entity_id = models.CharField(max_length=64, blank=True)
    meta = models.JSONField(default=dict, blank=True)
    class Meta:
        ordering = ("-created_at",)

class ArticleQuerySet(models.QuerySet):
    def published(self):
        return self.filter(status=Article.Status.PUBLISHED)

class Article(TimeStampedModel):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        IN_REVIEW = "in_review", "In Review"
        SCHEDULED = "scheduled", "Scheduled"
        PUBLISHED = "published", "Published"
        ARCHIVED = "archived", "Archived"

    title = models.CharField(max_length=240)
    slug = models.SlugField(max_length=260, unique=True, blank=True)
    excerpt = models.TextField(blank=True)
    content = models.TextField()
    thumbnail = models.ImageField(upload_to="thumbnails/", blank=True, null=True)

    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="articles")
    tags = models.ManyToManyField(Tag, blank=True, related_name="articles")
    author = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="articles")

    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    published_at = models.DateTimeField(blank=True, null=True)
    scheduled_for = models.DateTimeField(blank=True, null=True)

    views = models.PositiveIntegerField(default=0)
    is_breaking = models.BooleanField(default=False)
    is_featured = models.BooleanField(default=False)

    objects = ArticleQuerySet.as_manager()

    class Meta:
        ordering = ("-published_at", "-created_at")
        indexes = [
            models.Index(fields=["status", "-published_at"]),
            models.Index(fields=["slug"]),
            models.Index(fields=["-views"]),
            models.Index(fields=["is_breaking", "status"]),
            models.Index(fields=["is_featured", "status"]),
        ]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)[:250]
        if self.status == self.Status.PUBLISHED and not self.published_at:
            self.published_at = timezone.now()
        super().save(*args, **kwargs)

class ArticleRevision(TimeStampedModel):
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name="revisions")
    editor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    title = models.CharField(max_length=240)
    excerpt = models.TextField(blank=True)
    content = models.TextField()
    note = models.CharField(max_length=240, blank=True)
    class Meta:
        ordering = ("-created_at",)

class Comment(TimeStampedModel):
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name="comments")
    name = models.CharField(max_length=120)
    email = models.EmailField()
    body = models.TextField()
    is_approved = models.BooleanField(default=True)
    class Meta:
        ordering = ("-created_at",)

class Page(TimeStampedModel):
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    content = models.TextField()
    is_published = models.BooleanField(default=True)
    class Meta:
        ordering = ("title",)
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)[:210]
        super().save(*args, **kwargs)

class AdSlot(TimeStampedModel):
    class Placement(models.TextChoices):
        HEADER = "header", "Header"
        SIDEBAR = "sidebar", "Sidebar"
        IN_ARTICLE = "in_article", "In-Article"
        FOOTER = "footer", "Footer"

    name = models.CharField(max_length=120)
    placement = models.CharField(max_length=20, choices=Placement.choices)
    image = models.ImageField(upload_to="ads/", blank=True, null=True)
    target_url = models.URLField(blank=True)
    is_active = models.BooleanField(default=True)
    priority = models.PositiveIntegerField(default=10)
    class Meta:
        ordering = ("placement", "priority", "name")

class NewsletterSubscriber(TimeStampedModel):
    email = models.EmailField(unique=True)
    is_active = models.BooleanField(default=True)
    class Meta:
        ordering = ("-created_at",)

LANG_CHOICES = [
    ("en", "English"),
    ("bn", "Bangla"),
    ("hi", "Hindi"),
    ("ur", "Urdu"),
    ("zh", "Chinese"),
    ("ja", "Japanese"),
]

class CategoryTranslation(TimeStampedModel):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="translations")
    lang = models.CharField(max_length=5, choices=LANG_CHOICES, db_index=True)
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    class Meta:
        unique_together = ("category", "lang")
        ordering = ("lang",)

class TagTranslation(TimeStampedModel):
    tag = models.ForeignKey(Tag, on_delete=models.CASCADE, related_name="translations")
    lang = models.CharField(max_length=5, choices=LANG_CHOICES, db_index=True)
    name = models.CharField(max_length=60)
    class Meta:
        unique_together = ("tag", "lang")
        ordering = ("lang",)

class ArticleTranslation(TimeStampedModel):
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name="translations")
    lang = models.CharField(max_length=5, choices=LANG_CHOICES, db_index=True)
    title = models.CharField(max_length=240)
    excerpt = models.TextField(blank=True)
    content = models.TextField()
    class Meta:
        unique_together = ("article", "lang")
        ordering = ("lang",)

class PageTranslation(TimeStampedModel):
    page = models.ForeignKey(Page, on_delete=models.CASCADE, related_name="translations")
    lang = models.CharField(max_length=5, choices=LANG_CHOICES, db_index=True)
    title = models.CharField(max_length=200)
    content = models.TextField()
    class Meta:
        unique_together = ("page", "lang")
        ordering = ("lang",)
