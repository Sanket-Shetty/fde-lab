"""Settings, read from environment variables (and .env)."""

import os

from dotenv import load_dotenv

load_dotenv()  # copy KEY=value lines from .env into os.environ

DATA_DIR = os.getenv("FC_DATA_DIR", "data/freshcart_raw")
LOG_LEVEL = os.getenv("FC_LOG_LEVEL", "INFO")
API_KEY = os.getenv("FRESHCART_API_KEY")  # secret: never hard-code


# Where the app database lives. The real value (maybe with a password) goes in .env.
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://localhost/freshcart_dev")
# SQLAlchemy wants the driver in the URL: postgresql+psycopg://...
SQLALCHEMY_URL = DATABASE_URL.replace("postgresql://", "postgresql+psycopg://", 1)
