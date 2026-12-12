import os

import psycopg
from flask import Flask

app = Flask(__name__)


@app.get("/health")
def health():
    try:
        with psycopg.connect(
            host=os.environ["DB_HOST"],
            dbname=os.environ["POSTGRES_DB"],
            user=os.environ["POSTGRES_USER"],
            password=os.environ["POSTGRES_PASSWORD"],
            connect_timeout=3,
        ) as connection:
            connection.execute("SELECT 1").fetchone()
    except psycopg.OperationalError:
        app.logger.warning("Database connection failed during health check")
        return {"status": "unavailable", "database": "unreachable"}, 503

    return {"status": "ok", "database": "connected"}
