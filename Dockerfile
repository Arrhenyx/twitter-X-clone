FROM ghcr.io/astral-sh/uv:0.13.13 AS uvbin
FROM python:3.12-slim
COPY --from=uvbin /uv /uvx /bin/
WORKDIR /app
COPY pyproject.toml uv.lock ./
COPY backend ./backend
RUN uv sync --locked --no-dev --no-install-project
ENV PATH="/app/.venv/bin:$PATH"
ENV PORT=3000
EXPOSE 3000
CMD ["sh", "-c", "uv run --no-sync python -m uvicorn backend.app.main:app --host 0.0.0.0 --port ${PORT:-3000}"]
