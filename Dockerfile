# The metrics API and the dashboard: one image, two commands.
FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:0.11.2 /uv /bin/
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
RUN useradd --create-home app
WORKDIR /app

# 1. Libraries: slow, but they rarely change. No Spark: only the lab needs it.
COPY pyproject.toml uv.lock ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-dev --no-install-package pyspark --no-install-project

# 2. Our code: changes every day, and takes a second.
COPY README.md ./
COPY .streamlit ./.streamlit
COPY ui/app.py ./ui/
COPY src ./src
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-dev --no-install-package pyspark

# 3. Run as a normal user, not as root.
USER app
ENV PATH="/app/.venv/bin:$PATH"
CMD ["uvicorn", "fde_lab.metrics_api.main:app", "--host", "0.0.0.0"]
