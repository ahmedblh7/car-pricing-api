FROM python:3.13-slim

COPY --from=ghcr.io/astral-sh/uv:0.13 /uv /usr/local/bin/uv

WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 UV_PYTHON_DOWNLOADS=never

# Dependencies first: this layer is reused while only the code changes.
COPY pyproject.toml uv.lock README.md ./
RUN uv sync --frozen --no-dev --no-install-project

COPY src ./src
COPY models ./models
RUN uv sync --frozen --no-dev

RUN useradd --create-home appuser
USER appuser

ENV PATH="/app/.venv/bin:$PATH" MODELS_DIR=/app/models
EXPOSE 8000
# Render provides the port in the PORT variable.
CMD ["sh", "-c", "exec uvicorn pricing.api.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
