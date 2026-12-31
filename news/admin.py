from django.contrib import admin
from .models import NewsArticle, Topic

@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "is_active", "is_featured", "display_order")
    list_editable = ("is_active", "is_featured", "display_order")
    list_filter = ("is_active", "is_featured")
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}
    ordering = ("display_order", "name")


@admin.register(NewsArticle)
class NewsArticleAdmin(admin.ModelAdmin):
    list_display = ("title", "topic", "source_name", "published_at")
    list_filter = ("topic", "source_name")
    search_fields = ("title", "summary", "source_name")
    readonly_fields = ("created_at",)
