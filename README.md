# NewsByTopic

A lightweight, topic-led news reader built with Django. NewsByTopic is designed to aggregate RSS feeds and organise the latest reporting into permanent, shareable topic pages, with regional coverage across global, African and East African news.

## Phase I — Foundation

- Django project and news application.
- Editable topics in Django Admin.
- Stable topic URLs at /topic/<slug>/.
- Responsive Bootstrap 5 interface using CDN assets.
- Initial topic catalogue: Kenya, Somalia, Ethiopia, East Africa, Africa, World, Geopolitics, Technology, Cybersecurity and Business.
- SQLite for local development; optional PostgreSQL support.
- Basic automated model and view tests, plus GitHub Actions checks.

Location permission enforcement, RSS ingestion, caching and Flaredantic public tunnelling are planned for subsequent phases. The location gate will use the browser Geolocation API and will require a secure context (HTTPS, or localhost). Coordinates should be used only for the access check and must not be stored.

## Requirements

- Python 3.12+
- pip
- Git

Django 6.1.4 is pinned as the current stable release at project initialisation. See https://www.djangoproject.com/download/.

## Quick start

    git clone https://github.com/BagoviOfficial/NewsByTopic.git
    cd NewsByTopic
    python -m venv .venv
    source .venv/bin/activate
    python -m pip install --upgrade pip
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py createsuperuser
    python manage.py seed_topics
    python manage.py runserver

Open http://127.0.0.1:8000/ and administer topics at http://127.0.0.1:8000/admin/.

For PostgreSQL, install the optional driver with pip install -r requirements-postgres.txt and set DATABASE_URL in .env.

## Configuration

Copy .env.example to .env and adjust values as needed. The application loads this file automatically. Never commit secrets.

| Variable | Default | Purpose |
|---|---|---|
| DJANGO_SECRET_KEY | insecure development key | Replace before deployment |
| DJANGO_DEBUG | True | Disable in production |
| DJANGO_ALLOWED_HOSTS | localhost, 127.0.0.1 | Comma-separated hostnames |
| DJANGO_TIME_ZONE | Africa/Nairobi | Application timezone |
| DATABASE_URL | unset | Optional PostgreSQL URL (install requirements-postgres.txt) |

## Project layout

    config/                 Django project configuration
    news/                   Topics, articles and public views
    news/management/        Topic catalogue command
    news/migrations/        Database schema migrations
    templates/              Shared page templates
    static/                 Project-owned static assets

## News sources and editorial handling

RSS is the selected aggregation method. Phase III will add feed registration, scheduled ingestion, deduplication, source attribution, publication timestamps and safe outbound links. Articles will link to their publishers; NewsByTopic is not intended to republish full copyrighted articles.

Default coverage is Global + Africa + East Africa. Topic availability and feed mappings will be editable rather than hard-coded into the ingestion service.

## Security notes

- Use HTTPS for public deployments.
- Set a strong secret key, disable debug mode and configure allowed hosts.
- Protect precise attendance coordinates and device/IP audit data; restrict access and apply a documented retention period.
- Do not treat browser geolocation as identity or proof of a user's physical presence.
- The Django development server is for development only; use a production WSGI/ASGI server behind a reverse proxy for deployment.

## Phase II — Workplace attendance and access links

Phase II uses geolocation for attendance auditing only. It does **not** restrict news access by location.

1. Before issuing a personal link, have the staff member sign the organisation's workplace attendance and data-use agreement at the office. The agreement should state the data collected (location and accuracy, timestamp, IP address and browser/device user-agent), the attendance-audit purpose, authorised reviewers, retention period, and how staff can raise questions or exercise applicable data-protection rights. Keep the signed agreement securely in the organisation's records.
2. Run `python manage.py migrate`.
3. Create an administrator with `python manage.py createsuperuser`.
4. In Django Admin, add the office's actual latitude and longitude, an attendance radius (default 150 metres), and the maximum acceptable GPS accuracy (default 100 metres). The radius is used only to classify attendance, never to block news.
5. Create staff accounts. From the Users list, select staff and choose **Generate/rotate unique workplace news links**. Each account receives an individual random link. Copy and distribute the one-time links privately; only token hashes are stored.
6. On opening a valid link, the page performs one foreground browser geolocation request and submits the result automatically. No additional in-page location notice or confirmation step is displayed because the data-use terms are provided in the signed office agreement. The browser or operating system may still display its own location permission prompt; the website cannot suppress or bypass that browser-controlled prompt. No background or continuous tracking occurs.
7. The event is classified as **At workplace — present**, **Outside workplace — absent**, **Location accuracy insufficient**, or **Location unavailable/permission denied**. News remains accessible in every location category.
8. In **Access logs**, filter by date using the date hierarchy and select the relevant month/records. Use **Export selected attendance/access logs as CSV** for monthly performance auditing.
9. Revoke a personal link by disabling it in **User access links**. A revoked, invalid or expired link cannot be used.

**Important:** A workplace reference location and radius are required to determine whether a user is inside or outside the office, but this is a soft attendance boundary, not an access-control geofence. Browser GPS can be inaccurate or spoofed; an outside result should be treated as an attendance signal for review, not conclusive proof of absence. Browser permission denial or unavailable GPS is recorded separately and does not block news access. Public deployments require HTTPS.

## Roadmap

1. Phase I: Django foundation, topic catalogue, responsive topic pages.
2. Phase II: Personal staff links, transparent location attendance logs and monthly CSV audits.
3. Phase III: RSS ingestion, scheduled refresh, caching and article search.
4. Phase IV: Flaredantic tunnel launcher and public HTTPS URL workflow.
5. Phase V: Security review, deployment guide and operational tests.

## Licence

Copyright © 2026 BAGOVI TECHNOLOGIES. All rights reserved unless a separate licence is added to this repository.
