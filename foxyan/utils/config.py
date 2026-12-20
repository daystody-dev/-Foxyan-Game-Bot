"""Runtime configuration. Set secrets in the environment; never commit them."""
import os


def required(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Required environment variable {name} is not set")
    return value


# TOKEN is retained as the conventional variable expected by main.py.
token = required("FOXYAN_BOT_TOKEN")
token2 = os.getenv("FOXYAN_TEST_BOT_TOKEN", "")
password = required("FOXYAN_DB_PASSWORD")
db_host = os.getenv("FOXYAN_DB_HOST", "localhost")
db_port = int(os.getenv("FOXYAN_DB_PORT", "5432"))
db_name = os.getenv("FOXYAN_DB_NAME", "postgres")
db_user = os.getenv("FOXYAN_DB_USER", "postgres")
