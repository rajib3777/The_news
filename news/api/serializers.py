from rest_framework import serializers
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


# ---------------------------
# Language helpers
# ---------------------------
SUPPORTED_LANGS = {"en", "bn", "hi", "ur", "zh", "ja"}


def _lang(request):
    if not request:
        return "en"
    v = (request.query_params.get("lang") or "en").lower().strip()
    return v if v in SUPPORTED_LANGS else "en"


def _pick_translation(related_manager, lang):
    """
    related_manager: obj.translations (RelatedManager)
    """
    try:
        return related_manager.filter(lang=lang).first()
    except Exception:
        return None


# ---------------------------
# Category / Tag
# ---------------------------
class CategorySerializer(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()
    description = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ("id", "name", "slug", "description")

    def get_name(self, obj):
        lang = _lang(self.context.get("request"))
        tr = _pick_translation(obj.translations, lang)
        return tr.name if tr else obj.name

    def get_description(self, obj):
        lang = _lang(self.context.get("request"))
        tr = _pick_translation(obj.translations, lang)
        return tr.description if tr else obj.description


class TagSerializer(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()

    class Meta:
        model = Tag
        fields = ("id", "name", "slug")

    def get_name(self, obj):
        lang = _lang(self.context.get("request"))
        tr = _pick_translation(obj.translations, lang)
        return tr.name if tr else obj.name


# ---------------------------
# Articles
# ---------------------------
class ArticleListSerializer(serializers.ModelSerializer):
    title = serializers.SerializerMethodField()
    excerpt = serializers.SerializerMethodField()
    category = CategorySerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    thumbnail_url = serializers.SerializerMethodField()

    class Meta:
        model = Article
        fields = (
            "id",
            "title",
            "slug",
            "excerpt",
            "thumbnail_url",
            "category",
            "tags",
            "published_at",
            "views",
            "is_breaking",
            "is_featured",
        )

    def _tr(self, obj):
        lang = _lang(self.context.get("request"))
        return _pick_translation(obj.translations, lang)

    def get_title(self, obj):
        tr = self._tr(obj)
        return tr.title if tr else obj.title

    def get_excerpt(self, obj):
        tr = self._tr(obj)
        return tr.excerpt if tr else obj.excerpt

    def get_thumbnail_url(self, obj):
        request = self.context.get("request")
        if obj.thumbnail and request:
            return request.build_absolute_uri(obj.thumbnail.url)
        return None


class ArticleDetailSerializer(serializers.ModelSerializer):
    title = serializers.SerializerMethodField()
    excerpt = serializers.SerializerMethodField()
    content = serializers.SerializerMethodField()
    category = CategorySerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    thumbnail_url = serializers.SerializerMethodField()

    class Meta:
        model = Article
        fields = (
            "id",
            "title",
            "slug",
            "excerpt",
            "content",
            "thumbnail_url",
            "category",
            "tags",
            "published_at",
            "views",
            "is_breaking",
            "is_featured",
        )

    def _tr(self, obj):
        lang = _lang(self.context.get("request"))
        return _pick_translation(obj.translations, lang)

    def get_title(self, obj):
        tr = self._tr(obj)
        return tr.title if tr else obj.title

    def get_excerpt(self, obj):
        tr = self._tr(obj)
        return tr.excerpt if tr else obj.excerpt

    def get_content(self, obj):
        tr = self._tr(obj)
        return tr.content if tr else obj.content

    def get_thumbnail_url(self, obj):
        request = self.context.get("request")
        if obj.thumbnail and request:
            return request.build_absolute_uri(obj.thumbnail.url)
        return None


# ---------------------------
# Comments
# ---------------------------
class CommentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = ("id", "article", "name", "email", "body", "created_at")
        read_only_fields = ("id", "created_at")


# ---------------------------
# Pages
# ---------------------------
class PageSerializer(serializers.ModelSerializer):
    title = serializers.SerializerMethodField()
    content = serializers.SerializerMethodField()

    class Meta:
        model = Page
        fields = ("id", "title", "slug", "content", "updated_at")

    def _tr(self, obj):
        lang = _lang(self.context.get("request"))
        return _pick_translation(obj.translations, lang)

    def get_title(self, obj):
        tr = self._tr(obj)
        return tr.title if tr else obj.title

    def get_content(self, obj):
        tr = self._tr(obj)
        return tr.content if tr else obj.content


# ---------------------------
# Ads
# ---------------------------
class AdSlotSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = AdSlot
        fields = ("id", "name", "placement", "target_url", "image_url", "priority")

    def get_image_url(self, obj):
        request = self.context.get("request")
        if obj.image and request:
            return request.build_absolute_uri(obj.image.url)
        return None


# ---------------------------
# Newsletter
# ---------------------------
class NewsletterSubscribeSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def create(self, validated_data):
        email = validated_data["email"].lower()
        obj, _ = NewsletterSubscriber.objects.get_or_create(
            email=email, defaults={"is_active": True}
        )
        if not obj.is_active:
            obj.is_active = True
            obj.save(update_fields=["is_active"])
        return obj
