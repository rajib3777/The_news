from django.contrib import admin
from django.contrib.auth.models import User, Group
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from .models import (
    CategoryTranslation, TagTranslation, ArticleTranslation, PageTranslation,
    Category, Tag, AuthorProfile, AuditLog,
    Article, ArticleRevision, Comment, Page, AdSlot, NewsletterSubscriber
)

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "created_at")
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}

@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "created_at")
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(CategoryTranslation)
class CategoryTranslationAdmin(admin.ModelAdmin):
    list_display = ("category","lang","name")
    list_filter = ("lang",)
    search_fields = ("name","category__name","category__slug")

@admin.register(TagTranslation)
class TagTranslationAdmin(admin.ModelAdmin):
    list_display = ("tag","lang","name")
    list_filter = ("lang",)
    search_fields = ("name","tag__name","tag__slug")

@admin.register(ArticleTranslation)
class ArticleTranslationAdmin(admin.ModelAdmin):
    list_display = ("article","lang","title","created_at")
    list_filter = ("lang",)
    search_fields = ("title","article__title","article__slug")

@admin.register(PageTranslation)
class PageTranslationAdmin(admin.ModelAdmin):
    list_display = ("page","lang","title","updated_at")
    list_filter = ("lang",)
    search_fields = ("title","page__title","page__slug")

@admin.register(AuthorProfile)
class AuthorProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "display_name", "created_at")
    search_fields = ("display_name", "user__username", "user__email")

class ArticleRevisionInline(admin.TabularInline):
    model = ArticleRevision
    extra = 0
    fields = ("created_at", "editor", "note")
    readonly_fields = ("created_at",)

@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ("title","status","category","published_at","scheduled_for","views","is_breaking","is_featured")
    list_filter = ("status","category","tags","is_breaking","is_featured")
    search_fields = ("title","excerpt","content")
    autocomplete_fields = ("category","author","tags")
    prepopulated_fields = {"slug": ("title",)}
    date_hierarchy = "published_at"
    readonly_fields = ("views",)
    inlines = [ArticleRevisionInline]
    fieldsets = (
        (None, {"fields": ("title","slug","status")}),
        ("Publishing", {"fields": ("published_at","scheduled_for")}),
        ("Content", {"fields": ("excerpt","content","thumbnail")}),
        ("Classification", {"fields": ("category","tags","author")}),
        ("Homepage flags", {"fields": ("is_breaking","is_featured")}),
        ("Metrics", {"fields": ("views",)}),
    )

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("article","name","email","is_approved","created_at")
    list_filter = ("is_approved",)
    search_fields = ("name","email","body")
    autocomplete_fields = ("article",)

@admin.register(Page)
class PageAdmin(admin.ModelAdmin):
    list_display = ("title","slug","is_published","updated_at")
    list_filter = ("is_published",)
    search_fields = ("title","content")
    prepopulated_fields = {"slug": ("title",)}

@admin.register(AdSlot)
class AdSlotAdmin(admin.ModelAdmin):
    list_display = ("name","placement","is_active","priority")
    list_filter = ("placement","is_active")
    search_fields = ("name","target_url")

@admin.register(NewsletterSubscriber)
class NewsletterSubscriberAdmin(admin.ModelAdmin):
    list_display = ("email","is_active","created_at")
    list_filter = ("is_active",)
    search_fields = ("email",)

@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ("created_at","actor","action","entity","entity_id")
    list_filter = ("action","entity")
    search_fields = ("entity_id","actor__username","action","entity")

try:
    admin.site.unregister(User)
except admin.sites.NotRegistered:
    pass

try:
    admin.site.unregister(Group)
except admin.sites.NotRegistered:
    pass

@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    search_fields = ("username","email","first_name","last_name")

@admin.register(Group)
class GroupAdmin(admin.ModelAdmin):
    search_fields = ("name",)
