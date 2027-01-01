"""FreshCart's daily pipeline: contract -> ingest -> quality gate -> dbt build -> notify."""

import json
import os
import subprocess
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import CronDataIntervalTimetable, dag, task

REPO = Path(__file__).resolve().parents[2]  # orchestrate/dags/ -> the repo root
API = os.getenv("SUPPLIER_API_URL", "http://localhost:8765")
IST = "in_timezone('Asia/Kolkata').to_datetime_string()"
SINCE = "{{ data_interval_start." + IST + " }}"  # filled in per run
UNTIL = "{{ data_interval_end." + IST + " }}"
DAY = "{{ data_interval_start.in_timezone('Asia/Kolkata').to_date_string() }}"


def send(text: str) -> None:
    """Post to Slack if SLACK_WEBHOOK_URL is set; always append to a local file."""
    with (REPO / "data" / "alerts.log").open("a") as f:
        f.write(text + "\n")
    if url := os.getenv("SLACK_WEBHOOK_URL"):
        body = json.dumps({"text": text}).encode()
        req = urllib.request.Request(url, body, {"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=10)


FAILED_CHECKS = """
SELECT check_name || ': ' || detail FROM etl.quality_results
WHERE status = 'FAIL'
  AND checked_at = (SELECT max(checked_at) FROM etl.quality_results WHERE day = '{day}')
"""


def alert_failure(context) -> None:
    ti = context["ti"]
    text = f"FAILED {ti.dag_id}.{ti.task_id} run={ti.run_id} try={ti.try_number}"
    if ti.task_id == "quality_gate":  # say what is wrong with the data, not just "failed"
        day = context["data_interval_start"].in_timezone("Asia/Kolkata").to_date_string()
        cmd = ["psql", "-d", "freshcart_wh", "-At", "-c", FAILED_CHECKS.format(day=day)]
        found = subprocess.run(cmd, capture_output=True, text=True, check=False).stdout
        text += "".join(f"\n  - {line}" for line in found.splitlines())
    send(text)


def shell(task_id: str, command: str, folder: str = ".", **options) -> BashOperator:
    """A task that runs one of our own commands in the repo, with uv."""
    return BashOperator(task_id=task_id, bash_command=command, cwd=str(REPO / folder), **options)


@dag(
    schedule=CronDataIntervalTimetable("0 6 * * *", timezone="Asia/Kolkata"),
    start_date=datetime(2026, 11, 1),
    catchup=False,
    max_active_runs=1,  # scheduled runs: one at a time (backfills have their own limit)
    default_args={
        "retries": 2,
        "retry_delay": timedelta(seconds=30),
        "execution_timeout": timedelta(minutes=15),
        "on_failure_callback": alert_failure,
    },
    tags=["freshcart"],
)
def freshcart_daily():
    @task.sensor(poke_interval=15, timeout=300, mode="reschedule")
    def supplier_api_up() -> bool:
        try:
            with urllib.request.urlopen(f"{API}/health", timeout=5) as resp:
                return resp.status == 200
        except OSError:
            return False

    fetch = shell("fetch_deliveries", f"uv run fde-fetch --since {DAY}")
    sync = shell("sync_orders", f"uv run fde-sync --since '{SINCE}' --until '{UNTIL}'")
    dims = shell("copy_dims", "uv run fde-copy-dims")

    # Checks don't get better by trying again: retries=0.
    contract = shell("check_contract", "uv run fde-quality contract", retries=0)
    gate = shell("quality_gate", f"uv run fde-quality day {DAY}", retries=0)
    daily = "uv run dbt build --exclude-resource-type unit_test --exclude tag:monthly"
    build = shell("dbt_build", daily, "transform")  # finance's file comes once a month

    summary = shell(
        "summary",
        "psql -d freshcart_wh -At -c \"SELECT json_build_object('orders', count(*),"
        " 'revenue', sum(amount_inr) FILTER (WHERE order_status = 'delivered'))"
        f" FROM analytics.fct_orders WHERE order_date = '{DAY}'\"",
    )  # the last line printed becomes the XCom

    @task
    def notify(result: str, data_interval_start=None) -> None:
        r = json.loads(result)
        day = data_interval_start.in_timezone("Asia/Kolkata").to_date_string()
        send(f"OK {day}: {r['orders']} orders, delivered revenue {r['revenue']}")

    supplier_api_up() >> fetch
    contract >> sync >> dims  # stores after orders: every order's store is there
    [fetch, dims] >> gate >> build >> summary
    notify(summary.output)


freshcart_daily()
