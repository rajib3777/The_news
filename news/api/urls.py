from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from .views import (
    CategoryViewSet, TagViewSet, ArticleViewSet, CommentViewSet, PageViewSet, AdSlotViewSet,
    home, newsletter_subscribe
)

router = DefaultRouter()
router.register(r"categories", CategoryViewSet, basename="category")
router.register(r"tags", TagViewSet, basename="tag")
router.register(r"articles", ArticleViewSet, basename="article")
router.register(r"comments", CommentViewSet, basename="comment")
router.register(r"pages", PageViewSet, basename="page")
router.register(r"ads", AdSlotViewSet, basename="ad")

urlpatterns = [
    path("", include(router.urls)),
    path("home/", home, name="home"),
    path("newsletter/subscribe/", newsletter_subscribe, name="newsletter_subscribe"),

    path("auth/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),

    path("schema/", SpectacularAPIView.as_view(), name="schema"),
    path("docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
]
