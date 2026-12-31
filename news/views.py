from datetime import datetime, timedelta

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from .access import distance_metres, hash_access_token, request_ip
from .models import AccessLog, NewsArticle, Office, Topic, UserAccessLink


def _audit(request, event, user=None, office=None, latitude=None, longitude=None,
           accuracy=None, distance=None, fingerprint=""):
    AccessLog.objects.create(
        user=user, office=office, event=event, latitude=latitude, longitude=longitude,
        accuracy_metres=accuracy, distance_metres=distance, ip_address=request_ip(request),
        user_agent=request.META.get("HTTP_USER_AGENT", "")[:2000],
        link_fingerprint=fingerprint[:16],
    )


def _has_workplace_access(request):
    user_id = request.session.get("news_access_user_id")
    link_id = request.session.get("news_access_link_id")
    token_hash = request.session.get("news_access_token_hash")
    verified_at = request.session.get("news_access_verified_at")
    if not user_id or not link_id or not token_hash or not verified_at:
        return False
    try:
        verified = datetime.fromisoformat(verified_at)
        if timezone.now() - verified > timedelta(hours=8):
            request.session.pop("news_access_user_id", None)
            request.session.pop("news_access_verified_at", None)
            return False
        link = UserAccessLink.objects.select_related("user").get(pk=link_id, user_id=user_id, token_hash=token_hash, is_active=True)
        return link.user.is_active and (not link.expires_at or link.expires_at > timezone.now())
    except (UserAccessLink.DoesNotExist, ValueError, TypeError):
        return False


def access_required(request):
    return render(request, "news/access_required.html", status=403)


@require_http_methods(["GET", "POST"])
def access_link(request, token):
    fingerprint = hash_access_token(token)[:16]
    link = UserAccessLink.objects.select_related("user").filter(
        token_hash=hash_access_token(token), is_active=True
    ).first()
    if not link:
        _audit(request, "invalid_link", fingerprint=fingerprint)
        return render(request, "news/access_result.html", {"message": "This access link is invalid or has been revoked."}, status=403)
    if not link.user.is_active:
        _audit(request, "invalid_link", user=link.user, fingerprint=fingerprint)
        return render(request, "news/access_result.html", {"message": "This user account is inactive."}, status=403)
    if link.expires_at and link.expires_at <= timezone.now():
        _audit(request, "expired", user=link.user, fingerprint=fingerprint)
        return render(request, "news/access_result.html", {"message": "This access link has expired."}, status=403)

    office = Office.objects.filter(is_active=True).first()
    if not office:
        return render(request, "news/access_result.html", {"message": "Workplace access is not configured. Contact the administrator."}, status=503)

    if request.method == "GET":
        return render(request, "news/access_gate.html", {"office_name": office.name})

    try:
        latitude = float(request.POST.get("latitude", ""))
        longitude = float(request.POST.get("longitude", ""))
        accuracy = float(request.POST.get("accuracy", ""))
        if not (-90 <= latitude <= 90 and -180 <= longitude <= 180 and 0 < accuracy <= 100000):
            raise ValueError
    except (TypeError, ValueError):
        event = "denied" if request.POST.get("location_error") == "permission_denied" else "missing_location"
        _audit(request, event, user=link.user, office=office, fingerprint=fingerprint)
        return render(request, "news/access_result.html", {"message": "A valid location could not be obtained. Enable location permission and try again while at the office."}, status=403)

    distance = distance_metres(float(office.latitude), float(office.longitude), latitude, longitude)
    if accuracy > office.max_accuracy_metres:
        _audit(request, "inaccurate", link.user, office, latitude, longitude, accuracy, distance, fingerprint)
        return render(request, "news/access_result.html", {"message": "Your device reported insufficient location accuracy. Try again outdoors or near a window."}, status=403)
    if distance > office.radius_metres:
        _audit(request, "outside", link.user, office, latitude, longitude, accuracy, distance, fingerprint)
        return render(request, "news/access_result.html", {"message": "Access is restricted to the approved workplace area."}, status=403)

    _audit(request, "granted", link.user, office, latitude, longitude, accuracy, distance, fingerprint)
    link.last_used_at = timezone.now()
    link.save(update_fields=["last_used_at"])
    request.session["news_access_user_id"] = link.user_id
    request.session["news_access_link_id"] = link.pk
    request.session["news_access_token_hash"] = link.token_hash
    request.session["news_access_verified_at"] = timezone.now().isoformat()
    request.session.set_expiry(8 * 60 * 60)
    messages.success(request, f"Workplace access verified. Welcome, {link.user.get_full_name() or link.user.get_username()}.")
    return redirect("news:home")


def home(request):
    if not _has_workplace_access(request):
        return redirect("news:access_required")
    topics = Topic.objects.filter(is_active=True)
    featured_articles = NewsArticle.objects.select_related("topic").filter(topic__is_active=True)[:8]
    return render(request, "news/home.html", {"topics": topics, "featured_articles": featured_articles})


def topic_detail(request, slug):
    if not _has_workplace_access(request):
        return redirect("news:access_required")
    topic = get_object_or_404(Topic, slug=slug, is_active=True)
    articles = NewsArticle.objects.filter(topic=topic)
    return render(request, "news/topic_detail.html", {"topic": topic, "articles": articles})
