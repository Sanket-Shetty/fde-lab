"""Settings, read from environment variables (and .env)."""

import os

from dotenv import load_dotenv

load_dotenv()  # copy KEY=value lines from .env into os.environ

DATA_DIR = os.getenv("FC_DATA_DIR", "data/freshcart_raw")
LOG_LEVEL = os.getenv("FC_LOG_LEVEL", "INFO")
API_KEY = os.getenv("FRESHCART_API_KEY")  # secret: never hard-code

# Where the app database lives. The real value (maybe with a password) goes in .env.
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://localhost/freshcart_dev")
# The warehouse we sync into (chapter 13). The app DB above is the source.
WAREHOUSE_URL = os.getenv("WAREHOUSE_URL", "postgresql://localhost/freshcart_wh")
# SQLAlchemy wants the driver in the URL: postgresql+psycopg://...
SQLALCHEMY_URL = DATABASE_URL.replace("postgresql://", "postgresql+psycopg://", 1)

# Supplier API (chapter 12). Secrets come from .env, never from code.
SUPPLIER_API_URL = os.getenv("SUPPLIER_API_URL", "http://localhost:8765")
SUPPLIER_API_KEY = os.getenv("SUPPLIER_API_KEY")
SUPPLIER_CLIENT_ID = os.getenv("SUPPLIER_CLIENT_ID")
SUPPLIER_CLIENT_SECRET = os.getenv("SUPPLIER_CLIENT_SECRET")
SUPPLIER_WEBHOOK_SECRET = os.getenv("SUPPLIER_WEBHOOK_SECRET")
LANDING_DIR = os.getenv("FC_LANDING_DIR", "data/landing")  # raw API data, unchanged

# Our own metrics API (chapter 19). It connects as fc_api, a user with few rights.
METRICS_DATABASE_URL = os.getenv(
    "METRICS_DATABASE_URL", "postgresql://fc_api@localhost/freshcart_wh"
)
METRICS_API_KEY = os.getenv("METRICS_API_KEY", "")
APP_VERSION = os.getenv("APP_VERSION", "dev")  # which commit is running? (chapter 22)
METRICS_CLIENT_ID = os.getenv("METRICS_CLIENT_ID", "freshcart-ops")
METRICS_CLIENT_SECRET = os.getenv("METRICS_CLIENT_SECRET", "")
METRICS_JWT_SECRET = os.getenv("METRICS_JWT_SECRET", "")

# Where the front ends find that API (chapter 20).
METRICS_API_URL = os.getenv("METRICS_API_URL", "http://localhost:8000")
