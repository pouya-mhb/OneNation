FROM ghcr.io/astral-sh/uv:0.13.16 AS uv
FROM python:3.13-slim
COPY --from=uv /uv /usr/local/bin/uv
ENV UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 \
    PATH="/app/.venv/bin:$PATH"
RUN useradd --create-home --uid 10001 app && mkdir -p /app /state && chown app:app /app /state
WORKDIR /app
USER app
COPY --chown=app:app pyproject.toml uv.lock .python-version ./
COPY --chown=app:app backend/pyproject.toml backend/
COPY --chown=app:app research/pyproject.toml research/
COPY --chown=app:app simulation/pyproject.toml simulation/
RUN uv sync --frozen --package onenation-backend --no-dev --no-install-workspace
COPY --chown=app:app simulation/src simulation/src
COPY --chown=app:app research/src research/src
COPY --chown=app:app backend backend
COPY --chown=app:app infrastructure/docker/start.py /app/start.py
RUN uv sync --frozen --package onenation-backend --no-dev
WORKDIR /app/backend
EXPOSE 8000
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
