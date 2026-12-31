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
- Keep precise browser coordinates out of application logs and the database.
- Do not treat browser geolocation as identity or proof of a user's physical presence.
- The Django development server is for development only; use a production WSGI/ASGI server behind a reverse proxy for deployment.


## Phase II — Workplace access control

Phase II adds personal staff access links and an office geofence.

1. Run migrations: `python manage.py migrate`.
2. Create an administrator: `python manage.py createsuperuser`.
3. Open `/admin/` and add an **Office** with its actual latitude and longitude, a geofence radius (default 150 metres), and maximum acceptable GPS accuracy (default 100 metres). Do not use example or guessed coordinates.
4. Create staff accounts in Django admin.
5. In the Users list, select staff accounts and choose **Generate/rotate unique workplace news links**. Each selected account receives a distinct random bearer link. Copy the links from the one-time admin success message and distribute them privately. The database stores only a SHA-256 token hash; raw links cannot be recovered.
6. Users open their personal link, read the location/device audit notice, and press the verification button. The browser then requests location permission. The service grants an eight-hour session only when the reported position is inside the configured office radius and meets the accuracy threshold.
7. Review **Access logs** in Django admin. Logs include user, event, office, reported coordinates and accuracy (when supplied), distance from the office, server-observed IP address, browser/device user-agent, timestamp, and a short link fingerprint. Invalid, expired, denied, inaccurate and out-of-office attempts are also recorded.
8. Revoke a link by setting its **Active** flag to off in the User access links admin.

**Deployment notes:** Browser geolocation requires HTTPS, except on localhost. Configure the exact public host in `DJANGO_ALLOWED_HOSTS` and use HTTPS for any tunnel or public deployment. The IP address is the address seen by Django; reverse-proxy deployments need a deliberately configured trusted-proxy policy before forwarded IP headers can be relied upon. Do not expose the Django admin publicly without strong passwords, HTTPS and appropriate access restrictions.

**Accuracy and privacy:** Browser GPS can be imprecise or spoofed and is not proof of physical presence. Consider an additional office Wi-Fi/VPN or managed-device check for higher assurance. Staff must be informed of the purpose, fields collected, retention period and who can access audit records. Set a documented retention period and restrict log access to authorised administrators. This feature does not run background tracking; the browser location request occurs after the user presses the verification button.

## Roadmap

1. Phase I: Django foundation, topic catalogue, responsive topic pages.
2. Phase II: Browser geolocation permission gate and accessible permission/error states.
3. Phase III: RSS ingestion, scheduled refresh, caching and article search.
4. Phase IV: Flaredantic tunnel launcher and public HTTPS URL workflow.
5. Phase V: Security review, deployment guide and operational tests.

## Licence

Copyright © 2026 BAGOVI TECHNOLOGIES. All rights reserved unless a separate licence is added to this repository.
