# Personal Manager

A personal finance manager: projects, categories and transactions in any
currency, with a dashboard that aggregates income and expenses and converts
them to a single currency through an external currency rates API.

Django 5.1 + Django REST Framework, PostgreSQL 17, gunicorn + whitenoise,
Docker Compose, GitHub Actions.

## Local run

```bash
cp .env_example .env          # then edit: SECRET_KEY, passwords, DEBUG=True,
                              # ALLOWED_HOSTS=localhost,127.0.0.1
```

**Everything in Docker** (same setup as production):

```bash
docker network create apps    # once; shared with the currency rates API
docker compose up -d --build
docker compose exec web python manage.py createsuperuser
# http://127.0.0.1:8001  (WEB_PORT)
```

**Django on the host, only Postgres in Docker:**

```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d db
poetry install
cd personal_manager
# .env: DB_HOST=localhost, DB_PORT=<published port>, DEBUG=True
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
python manage.py test
```

Users log in with their e-mail address. Templates load the `*.min.css` /
`*.min.js` files, so after editing static sources run
`python manage.py minify_static` and commit the result.

## Environment variables

All configuration comes from `.env` (see [.env_example](.env_example) for the
full annotated list).

| Variable | Purpose |
| --- | --- |
| `SECRET_KEY` | Django secret key (required) |
| `DEBUG` | `False` by default |
| `ALLOWED_HOSTS` | comma-separated host names |
| `CSRF_TRUSTED_ORIGINS` | comma-separated origins with scheme, e.g. `https://example.com` |
| `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE` | default `True` when `DEBUG` is off; **set both to `False` while serving plain HTTP**, otherwise login does not work |
| `SECURE_SSL_REDIRECT`, `SECURE_HSTS_SECONDS`, `SECURE_HSTS_INCLUDE_SUBDOMAINS`, `SECURE_HSTS_PRELOAD` | off by default; enable once HTTPS works |
| `USE_X_FORWARDED_PROTO` | trust `X-Forwarded-Proto` from nginx (default `True`) |
| `LOG_LEVEL` | default `INFO`; logs go to stdout |
| `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`, `POSTGRES_NAME` | database credentials (required); `POSTGRES_DB` and `POSTGRES_NAME` must be equal |
| `DB_HOST`, `DB_PORT` | `db` / `5432`; forced to these values for the `web` container |
| `WEB_PORT` | host port of the app, bound to `127.0.0.1` (default `8001`) |
| `GUNICORN_WORKERS`, `GUNICORN_TIMEOUT` | defaults `2` and `60` |
| `CURRENCIES_CONVERTER_BASE_API_URL`, `CURRENCIES_CONVERTER_GET_RATES_ENDPOINT`, `CURRENCIES_CONVERTER_API_KEY_HEADER`, `CURRENCIES_CONVERTER_API_KEY`, `CURRENCIES_CONVERTER_MAX_RATES_PER_REQUEST` | currency rates API (required) |
| `CURRENCIES_CONVERTER_TIMEOUT` | seconds, default `10` |

## Deploy

Push to `main` → **CI** (`.github/workflows/ci.yml`: system check, migrations
check, tests against Postgres) → on success **Deploy**
(`.github/workflows/deploy.yml`):

1. `rsync --delete` of the repository to `PROJECT_FOLDER` on the server
   (`.env` is neither copied nor deleted);
2. `docker compose up -d --build --remove-orphans`, `docker image prune -f`;
   the container waits for the database, runs `migrate` and `collectstatic`,
   then starts gunicorn;
3. health check: `curl http://127.0.0.1:$WEB_PORT/healthz/`.

Deploy can also be started manually (Actions → Deploy → Run workflow).

### GitHub secrets

| Secret | Value |
| --- | --- |
| `HOST` | server address |
| `USER` | SSH user (`root`) |
| `SSH_KEY` | private key without a passphrase; its public key is in `~/.ssh/authorized_keys` on the server |
| `PROJECT_FOLDER` | absolute path of the project on the server, e.g. `/root/personal_manager` |

### First-time server setup

Docker with the compose plugin, `rsync` and `curl` must be installed.

```bash
mkdir -p /root/personal_manager          # = PROJECT_FOLDER
nano /root/personal_manager/.env         # from .env_example, real values
chmod 600 /root/personal_manager/.env
docker network create apps               # if it does not exist yet
```

Keep nothing else in `PROJECT_FOLDER`: files that are not in the repository
are deleted on every deploy (except `.env`). Database data lives in the
`personal_manager_pg_data` docker volume.

Point nginx at the app and pass the original scheme and host:

```nginx
location / {
    proxy_pass http://127.0.0.1:8001;
    proxy_set_header Host $host;
    proxy_set_header X-Forwarded-Proto $scheme;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
}
```

After the first deploy create an administrator:

```bash
cd /root/personal_manager
docker compose exec web python manage.py createsuperuser
```

Useful commands: `docker compose ps`, `docker compose logs -f web`,
`docker compose exec web python manage.py check --deploy`.
