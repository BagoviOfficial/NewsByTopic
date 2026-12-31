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
    if request.method == "GET":
        return render(request, "news/access_gate.html", {
            "office_name": office.name if office else "Not yet configured"
        })

    latitude = longitude = accuracy = distance = None
    event = "missing_location"
    try:
        latitude = float(request.POST.get("latitude", ""))
        longitude = float(request.POST.get("longitude", ""))
        accuracy = float(request.POST.get("accuracy", ""))
        if not (-90 <= latitude <= 90 and -180 <= longitude <= 180 and 0 < accuracy <= 100000):
            raise ValueError
        if not office:
            event = "missing_location"
        else:
            distance = distance_metres(float(office.latitude), float(office.longitude), latitude, longitude)
            if accuracy > office.max_accuracy_metres:
                event = "inaccurate"
            elif distance <= office.radius_metres:
                event = "present"
            else:
                event = "outside"
    except (TypeError, ValueError):
        if request.POST.get("location_error") == "permission_denied":
            event = "denied"

    # Attendance classification is audit-only. It never blocks news access.
    _audit(request, event, link.user, office, latitude, longitude, accuracy, distance, fingerprint)
    link.last_used_at = timezone.now()
    link.save(update_fields=["last_used_at"])
    request.session["news_access_user_id"] = link.user_id
    request.session["news_access_link_id"] = link.pk
    request.session["news_access_token_hash"] = link.token_hash
    request.session["news_access_verified_at"] = timezone.now().isoformat()
    request.session.set_expiry(8 * 60 * 60)

    labels = {
        "present": "Your location was recorded as at the workplace.",
        "outside": "Your location was recorded as outside the workplace (absent). News access remains available.",
        "inaccurate": "Your location was recorded, but GPS accuracy was insufficient to classify workplace attendance. News access remains available.",
        "denied": "Location permission was denied. This attempt was logged as location unavailable; news access remains available.",
        "missing_location": "Location was unavailable or the office reference is not configured. The attempt was logged; news access remains available.",
    }
    messages.info(request, labels[event])
    return redirect("news:home")


def home(request):
    topics = Topic.objects.filter(is_active=True)
    featured_articles = NewsArticle.objects.select_related("topic").filter(topic__is_active=True)[:8]
    return render(request, "news/home.html", {"topics": topics, "featured_articles": featured_articles})


def topic_detail(request, slug):
    topic = get_object_or_404(Topic, slug=slug, is_active=True)
    articles = NewsArticle.objects.filter(topic=topic)
    return render(request, "news/topic_detail.html", {"topic": topic, "articles": articles})
