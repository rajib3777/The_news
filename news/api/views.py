from rest_framework import viewsets, mixins, status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.db.models import F
from django_filters.rest_framework import FilterSet, filters

from news.models import Category, Tag, Article, Comment, Page, AdSlot
from .serializers import (
    CategorySerializer, TagSerializer,
    ArticleListSerializer, ArticleDetailSerializer,
    CommentSerializer, PageSerializer, AdSlotSerializer,
    NewsletterSubscribeSerializer
)

class ArticleFilter(FilterSet):
    category = filters.CharFilter(field_name="category__slug", lookup_expr="iexact")
    tag = filters.CharFilter(field_name="tags__slug", lookup_expr="iexact")
    status = filters.CharFilter(field_name="status", lookup_expr="iexact")

    class Meta:
        model = Article
        fields = ["category","tag","status","is_breaking","is_featured"]

class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    lookup_field = "slug"

class TagViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Tag.objects.all()
    serializer_class = TagSerializer
    lookup_field = "slug"

class ArticleViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Article.objects.select_related("category").prefetch_related("tags").all()
    filterset_class = ArticleFilter
    search_fields = ["title","excerpt","content"]
    ordering_fields = ["published_at","views","created_at"]
    ordering = ["-published_at"]
    lookup_field = "slug"

    def get_queryset(self):
        qs = super().get_queryset()
        if not self.request.query_params.get("status"):
            qs = qs.filter(status=Article.Status.PUBLISHED)
        return qs

    def get_serializer_class(self):
        return ArticleDetailSerializer if self.action == "retrieve" else ArticleListSerializer

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        Article.objects.filter(pk=instance.pk).update(views=F("views")+1)
        instance.refresh_from_db(fields=["views"])
        serializer = self.get_serializer(instance, context={"request": request})
        return Response(serializer.data)

class CommentViewSet(mixins.CreateModelMixin, mixins.ListModelMixin, viewsets.GenericViewSet):
    serializer_class = CommentSerializer
    def get_queryset(self):
        qs = Comment.objects.filter(is_approved=True).select_related("article")
        article_slug = self.request.query_params.get("article")
        if article_slug:
            qs = qs.filter(article__slug=article_slug)
        return qs.order_by("-created_at")

class PageViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Page.objects.filter(is_published=True)
    serializer_class = PageSerializer
    lookup_field = "slug"

class AdSlotViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AdSlot.objects.filter(is_active=True)
    serializer_class = AdSlotSerializer
    def get_queryset(self):
        qs = super().get_queryset()
        placement = self.request.query_params.get("placement")
        if placement:
            qs = qs.filter(placement=placement)
        return qs.order_by("priority")

@api_view(["GET"])
def home(request):
    breaking = Article.objects.published().filter(is_breaking=True).select_related("category").prefetch_related("tags").order_by("-published_at")[:12]
    featured = Article.objects.published().filter(is_featured=True).select_related("category").prefetch_related("tags").order_by("-published_at")[:12]
    trending = Article.objects.published().select_related("category").prefetch_related("tags").order_by("-views","-published_at")[:14]
    latest = Article.objects.published().select_related("category").prefetch_related("tags").order_by("-published_at")[:20]
    ads = AdSlot.objects.filter(is_active=True).order_by("priority")
    payload = {
        "breaking": ArticleListSerializer(breaking, many=True, context={"request": request}).data,
        "featured": ArticleListSerializer(featured, many=True, context={"request": request}).data,
        "trending": ArticleListSerializer(trending, many=True, context={"request": request}).data,
        "latest": ArticleListSerializer(latest, many=True, context={"request": request}).data,
        "categories": CategorySerializer(Category.objects.all(), many=True).data,
        "ads": AdSlotSerializer(ads, many=True, context={"request": request}).data,
    }
    return Response(payload)

@api_view(["POST"])
def newsletter_subscribe(request):
    ser = NewsletterSubscribeSerializer(data=request.data)
    ser.is_valid(raise_exception=True)
    obj = ser.save()
    return Response({"email": obj.email, "status": "subscribed"}, status=status.HTTP_201_CREATED)
