FROM python:3.12-slim AS builder

ENV PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    POETRY_NO_INTERACTION=1 \
    POETRY_VIRTUALENVS_IN_PROJECT=1 \
    POETRY_CACHE_DIR=/tmp/poetry-cache

RUN pip install "poetry==1.8.3"

WORKDIR /app
COPY pyproject.toml poetry.lock ./
RUN poetry install --only main --no-root --no-ansi \
    && rm -rf "$POETRY_CACHE_DIR"


FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/app/.venv/bin:$PATH"

RUN groupadd --system --gid 1000 app \
    && useradd --system --uid 1000 --gid app --home-dir /app --no-create-home app

COPY --from=builder /app/.venv /app/.venv
COPY docker-entrypoint.sh /app/docker-entrypoint.sh
COPY personal_manager/ /app/personal_manager/

# collectstatic runs at container start as the unprivileged user
RUN chmod 755 /app/docker-entrypoint.sh \
    && mkdir -p /app/personal_manager/staticfiles \
    && chown app:app /app/personal_manager/staticfiles

WORKDIR /app/personal_manager
USER app
EXPOSE 8000

ENTRYPOINT ["/app/docker-entrypoint.sh"]
