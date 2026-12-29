"""Deadline alert demo: the run takes 60 s, but we expect it within 10 s."""

from datetime import timedelta

from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import AsyncCallback, DeadlineAlert, DeadlineReference, dag
from fc_alerts import late  # orchestrate/plugins/fc_alerts.py


@dag(
    schedule=None,
    deadline=DeadlineAlert(
        reference=DeadlineReference.DAGRUN_QUEUED_AT,
        interval=timedelta(seconds=10),
        callback=AsyncCallback(late, kwargs={"dag_name": "late_demo"}),
    ),
    tags=["demo"],
)
def late_demo():
    BashOperator(task_id="slow_task", bash_command="sleep 60")


late_demo()
