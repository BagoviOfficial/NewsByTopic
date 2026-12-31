import csv

from django.contrib import admin, messages
from django.http import HttpResponse
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html, format_html_join

from .access import generate_access_token, hash_access_token
from .models import AccessLog, NewsArticle, Office, Topic, UserAccessLink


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


@admin.register(Office)
class OfficeAdmin(admin.ModelAdmin):
    list_display = ("name", "radius_metres", "max_accuracy_metres", "is_active")
    list_filter = ("is_active",)


@admin.register(AccessLog)
class AccessLogAdmin(admin.ModelAdmin):
    list_display = ("created_at", "user", "event", "office", "ip_address", "distance_metres")
    list_filter = ("event", "office", "created_at")
    search_fields = ("user__username", "user__email", "ip_address", "user_agent")
    readonly_fields = [field.name for field in AccessLog._meta.fields]
    date_hierarchy = "created_at"

    actions = ("export_monthly_audit_csv",)

    @admin.action(description="Export selected attendance/access logs as CSV")
    def export_monthly_audit_csv(self, request, queryset):
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="newsbytopic-attendance-audit.csv"'
        writer = csv.writer(response)
        writer.writerow(["timestamp", "username", "event", "office", "latitude", "longitude", "accuracy_metres", "distance_metres", "ip_address", "user_agent", "link_fingerprint"])
        for row in queryset.select_related("user", "office").iterator():
            writer.writerow([row.created_at.isoformat(), row.user.get_username() if row.user else "", row.get_event_display(), row.office.name if row.office else "", row.latitude, row.longitude, row.accuracy_metres, row.distance_metres, row.ip_address, row.user_agent, row.link_fingerprint])
        return response

    def has_add_permission(self, request):
        return False

    def has_view_permission(self, request, obj=None):
        return request.user.is_active and request.user.is_staff

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(UserAccessLink)
class UserAccessLinkAdmin(admin.ModelAdmin):
    list_display = ("user", "is_active", "expires_at", "created_at", "last_used_at")
    list_filter = ("is_active",)
    search_fields = ("user__username", "user__email")


User = get_user_model()
admin.site.unregister(User)


@admin.register(User)
class StaffUserAdmin(BaseUserAdmin):
    actions = ("generate_personal_access_links",)

    @admin.action(description="Generate/rotate unique workplace news links for selected users")
    def generate_personal_access_links(self, request, queryset):
        base = request.build_absolute_uri("/").rstrip("/")
        links = []
        for user in queryset:
            token = generate_access_token()
            UserAccessLink.objects.update_or_create(
                user=user,
                defaults={"token_hash": hash_access_token(token), "is_active": True},
            )
            links.append(f"{user.get_username()}: {base}/access/{token}/")
        if links:
            lines = format_html_join("<br>", "{}", ((line,) for line in links))
            self.message_user(
                request,
                format_html("Generated personal links (copy and distribute securely; raw tokens cannot be recovered):<br>{}", lines),
                messages.SUCCESS,
            )
