"""Alert functions Airflow must be able to import, so not inside a DAG file."""

from pathlib import Path

LOG = Path(__file__).resolve().parents[2] / "data" / "alerts.log"


async def late(dag_name: str, **kwargs) -> None:
    with LOG.open("a") as f:
        f.write(f"LATE {dag_name} missed its deadline\n")
