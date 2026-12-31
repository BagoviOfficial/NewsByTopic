import hashlib
import math
import secrets

from django.conf import settings


def generate_access_token():
    return secrets.token_urlsafe(32)


def hash_access_token(token):
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def distance_metres(lat1, lon1, lat2, lon2):
    """Haversine distance between two WGS84 coordinates."""
    radius = 6_371_000
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    value = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlambda / 2) ** 2
    return 2 * radius * math.atan2(math.sqrt(value), math.sqrt(1 - value))


def request_ip(request):
    # Do not trust X-Forwarded-For unless the deployment proxy is explicitly configured.
    return request.META.get("REMOTE_ADDR", "") or None
