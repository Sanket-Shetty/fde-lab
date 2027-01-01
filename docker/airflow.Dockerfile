# Airflow, plus our repo in its own folder with its own Python packages.
FROM apache/airflow:3.4.1-python3.12
ENV UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
WORKDIR /opt/fde-lab
USER root
RUN chown airflow:0 /opt/fde-lab
USER airflow

COPY --chown=airflow:0 pyproject.toml uv.lock README.md ./
RUN --mount=type=cache,target=/tmp/.cache/uv,uid=50000 \
    uv sync --locked --no-dev --no-install-package pyspark --no-install-project

COPY --chown=airflow:0 src ./src
COPY --chown=airflow:0 contracts ./contracts
COPY --chown=airflow:0 sql ./sql
COPY --chown=airflow:0 tools ./tools
COPY --chown=airflow:0 docker ./docker
COPY --chown=airflow:0 transform ./transform
COPY --chown=airflow:0 orchestrate ./orchestrate
RUN --mount=type=cache,target=/tmp/.cache/uv,uid=50000 \
    uv sync --locked --no-dev --no-install-package pyspark

# The DAG calls `uv run ...`: use the packages from above, don't install at run time.
ENV UV_NO_SYNC=1 VIRTUAL_ENV=/opt/fde-lab/.venv \
    AIRFLOW__CORE__LOAD_EXAMPLES=False \
    AIRFLOW__CORE__DAGS_FOLDER=/opt/fde-lab/orchestrate/dags \
    AIRFLOW__CORE__PLUGINS_FOLDER=/opt/fde-lab/orchestrate/plugins
CMD ["standalone"]
