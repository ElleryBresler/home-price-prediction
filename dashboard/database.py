
import os
from pathlib import Path

import psycopg2
from dotenv import load_dotenv


# Find the project root directory.
PROJECT_DIR = Path(__file__).resolve().parent.parent

# Load database credentials from the project .env file.
load_dotenv(PROJECT_DIR / ".env")


def get_connection():
    """Create and return a PostgreSQL database connection."""

    connection = psycopg2.connect(
        host=os.getenv("DB_HOST") or os.getenv("PGHOST", "localhost"),
        port=os.getenv("DB_PORT") or os.getenv("PGPORT", "5432"),
        dbname=os.getenv("DB_NAME") or os.getenv(
            "PGDATABASE", "home_price_prediction"
        ),
        user=os.getenv("DB_USER") or os.getenv("PGUSER", "postgres"),
        password=os.getenv("DB_PASSWORD") or os.getenv("PGPASSWORD"),
    )

    return connection
