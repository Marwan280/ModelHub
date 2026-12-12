import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError

ROOT = Path(__file__).resolve().parent.parent


class Config:
    MAX_CONTENT_LENGTH = 64 * 1024
    SESSION_COOKIE_SAMESITE = "Lax"
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
        "connect_args": {"connect_timeout": 5, "options": "-c timezone=UTC"},
        "hide_parameters": True,
    }


def load_config(app, overrides):
    load_dotenv(ROOT / ".env")
    app.config.from_object(Config)
    app.config.from_mapping(DATABASE_URL=os.getenv("DATABASE_URL"), SECRET_KEY=os.getenv("SECRET_KEY"))
    if overrides:
        app.config.update(overrides)

    database_url = app.config["DATABASE_URL"]
    if not database_url:
        raise RuntimeError("Set DATABASE_URL in .env or in your environment.")
    try:
        url = make_url(database_url)
    except ArgumentError:
        raise RuntimeError("DATABASE_URL must be a valid PostgreSQL URL.") from None
    if url.drivername in ("postgres", "postgresql"):
        url = url.set(drivername="postgresql+psycopg")
    if url.drivername != "postgresql+psycopg":
        raise RuntimeError("DATABASE_URL must use PostgreSQL with the Psycopg driver.")
    app.config["SQLALCHEMY_DATABASE_URI"] = url

    secret = app.config["SECRET_KEY"]
    if not secret or secret == "replace_with_a_random_secret":
        raise RuntimeError("Generate a random SECRET_KEY and set it in .env or your environment.")
