import os
import re
import secrets
from uuid import uuid4

import pytest
from dotenv import dotenv_values
from flask_migrate import upgrade
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.schema import CreateSchema, DropSchema

from app import create_app
from app.config import ROOT
from app.extensions import db


@pytest.fixture(scope="session")
def test_config():
    settings = dotenv_values(ROOT / ".env")
    configured = os.getenv("TEST_DATABASE_URL") or settings.get("TEST_DATABASE_URL")
    if not configured:
        pytest.skip("Start the dedicated PostgreSQL database and set TEST_DATABASE_URL.")
    url = make_url(configured)
    assert url.host in ("127.0.0.1", "localhost", "::1"), "Tests require a local PostgreSQL instance."
    assert url.drivername == "postgresql+psycopg" and url.database == url.username == "modelhub_test", (
        "Use the dedicated modelhub_test database and role."
    )
    development = os.getenv("DATABASE_URL") or settings.get("DATABASE_URL")
    if development:
        dev_url = make_url(development)
        assert dev_url.database != url.database, "The test database differs from the development database."

    schema = f"test_{uuid4().hex}"
    admin_engine = create_engine(url, hide_parameters=True, connect_args={"connect_timeout": 5})
    with admin_engine.begin() as connection:
        assert connection.scalar(text("SELECT current_database()")) == "modelhub_test"
        assert int(connection.scalar(text("SHOW server_version_num"))) // 10000 == 16
        connection.execute(CreateSchema(schema))

    config = {
        "TESTING": True, "DATABASE_URL": configured, "SECRET_KEY": secrets.token_hex(32),
        "SQLALCHEMY_ENGINE_OPTIONS": {
            "hide_parameters": True,
            "connect_args": {"connect_timeout": 5, "options": f"-c timezone=UTC -c search_path={schema}"},
        },
    }
    try:
        app = create_app(config)
        with app.app_context():
            try:
                upgrade()
            finally:
                db.session.remove()
                db.engine.dispose()
        yield config
    finally:
        with admin_engine.begin() as connection:
            connection.execute(DropSchema(schema, cascade=True))
        admin_engine.dispose()


@pytest.fixture
def app(test_config):
    app = create_app(test_config)
    with app.app_context():
        db.session.execute(text("TRUNCATE TABLE projects CASCADE"))
        db.session.commit()
    yield app
    with app.app_context():
        db.session.remove()
        db.engine.dispose()


@pytest.fixture
def seeded_app(app):
    result = app.test_cli_runner().invoke(args=["seed-demo"])
    assert result.exit_code == 0, result.exception
    return app


@pytest.fixture
def client(seeded_app):
    return seeded_app.test_client()


def submit(client, form_url, data=None):
    form = client.get(form_url)
    assert form.status_code == 200
    token = re.search(r'name="csrf_token" value="([^"]+)"', form.get_data(as_text=True))
    assert token, "Expected a CSRF-protected form."
    return client.post(form_url, data={**(data or {}), "csrf_token": token.group(1)})
