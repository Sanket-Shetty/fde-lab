# Airflow settings. Run from the repo root, in every new terminal tab:
#   source orchestrate/env.sh
export AIRFLOW_HOME="$PWD/orchestrate"           # config, database and logs live here
export AIRFLOW__CORE__LOAD_EXAMPLES=False        # hide Airflow's own example DAGs
export AIRFLOW__API__HOST=127.0.0.1              # UI for this Mac only, not the whole network
export PATH="$AIRFLOW_HOME/.venv/bin:$PATH"      # so plain `airflow` works
export OBJC_DISABLE_INITIALIZE_FORK_SAFETY=YES   # macOS: stops tasks crashing when they start
export NO_PROXY="*"                              # macOS: same reason
