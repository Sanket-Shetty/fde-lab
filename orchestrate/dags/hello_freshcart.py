"""A first DAG: three small tasks, no schedule."""

from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import dag, task


@dag(schedule=None, tags=["demo"])
def hello_freshcart():
    @task
    def count_stores() -> int:
        return 5  # the return value is saved as an XCom

    @task
    def report(n: int) -> None:
        print(f"FreshCart has {n} stores")

    open_shop = BashOperator(task_id="open_shop", bash_command="echo Good morning")

    n = count_stores()
    open_shop >> n
    report(n)


hello_freshcart()
