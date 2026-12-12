from urllib.parse import urlsplit

import pytest
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from app import create_app
from app.extensions import db
from app.models import Experiment, Project
from conftest import submit


def make_project(client, name="Sentiment Analysis"):
    response = submit(client, "/projects/new", {"name": name, "description": "Local test project."})
    assert response.status_code == 303
    return response.location.rsplit("/", 1)[-1]


def make_run(client, project_id, name="Baseline", **values):
    response = submit(client, "/experiments/new", {
        "project_id": project_id, "name": name, "model": "Logistic Regression", **values,
    })
    assert response.status_code == 303
    return urlsplit(response.location).fragment


def test_records_survive_a_fresh_app(app, test_config):
    client = app.test_client()
    project_id = make_project(client)
    run_id = make_run(client, project_id, accuracy="0", loss="0", extra='{"optimizer": "Adam"}')
    restarted_app = create_app(test_config)
    restarted_client = restarted_app.test_client()
    assert b"Baseline" in restarted_client.get(f"/projects/{project_id}").data
    assert b"0.0%" in restarted_client.get(f"/experiments/{run_id}").data
    with restarted_app.app_context():
        record = db.session.get(Experiment, run_id)
        assert record.accuracy == 0 and record.loss == 0
        assert record.precision is None and record.f1_score is None
        assert record.project.name == "Sentiment Analysis"
        assert record.additional_hyperparameters == {"optimizer": "Adam"}
        assert record.created_at.utcoffset().total_seconds() == 0 and not record.is_sample
        db.session.remove()
        db.engine.dispose()


def test_update_project_and_run(app):
    client = app.test_client()
    project_id = make_project(client)
    run_id = make_run(client, project_id, f1="0.1", accuracy="0.9")
    assert submit(client, f"/projects/{project_id}/edit", {"name": "Renamed project"}).status_code == 303
    assert submit(client, f"/experiments/{run_id}/edit", {
        "project_id": project_id, "name": "Updated run", "model": "BERT", "f1": "0", "notes": "Test notes",
    }).status_code == 303
    assert b"Renamed project" in client.get(f"/experiments/{run_id}").data
    with app.app_context():
        run = db.session.get(Experiment, run_id)
        assert run.name == "Updated run" and run.model_name == "BERT" and run.notes == "Test notes"
        assert run.f1_score == 0 and run.accuracy is None
        assert run.updated_at >= run.created_at


def test_safe_deletes_and_cascade(app):
    client = app.test_client()
    project_id = make_project(client)
    other_id = make_project(client, "Keep me")
    first_run = make_run(client, project_id)
    second_run = make_run(client, project_id, "Other run")
    preserved_run = make_run(client, other_id)

    assert client.get(f"/experiments/{first_run}/delete").status_code == 200
    assert client.get(f"/experiments/{first_run}").status_code == 200
    assert client.post(f"/experiments/{first_run}/delete").status_code == 400
    assert submit(client, f"/experiments/{first_run}/delete").status_code == 303
    assert client.get(f"/experiments/{first_run}").status_code == 404

    confirm = client.get(f"/projects/{project_id}/delete")
    assert b"all of its experiment runs" in confirm.data
    assert client.get(f"/experiments/{second_run}").status_code == 200
    assert client.post(f"/projects/{project_id}/delete").status_code == 400
    assert submit(client, f"/projects/{project_id}/delete").status_code == 303
    assert client.get(f"/projects/{project_id}").status_code == 404
    assert client.get(f"/experiments/{second_run}").status_code == 404
    assert client.get(f"/experiments/{preserved_run}").status_code == 200


@pytest.mark.parametrize("bad_fields", [
    {"accuracy": "nan"}, {"loss": "Infinity"}, {"loss": "-0.5"},
    {"learning_rate": "0"}, {"batch_size": "1.5"}, {"extra": '{"bad": NaN}'},
    {"extra": '{"bad": 1e999}'}, {"extra": '{"bad": "\\u0000"}'},
])
def test_invalid_values_return_a_field_error(app, bad_fields):
    client = app.test_client()
    project_id = make_project(client)
    response = submit(client, "/experiments/new", {
        "project_id": project_id, "name": "Invalid run", "model": "BERT", **bad_fields,
    })
    assert response.status_code == 422
    assert b'aria-invalid="true"' in response.data
    assert b"Invalid run" not in client.get(f"/projects/{project_id}").data


def test_invalid_foreign_key_is_rejected_by_form_and_database(app):
    client = app.test_client()
    make_project(client)
    response = submit(client, "/experiments/new", {"name": "Orphan", "model": "BERT", "project_id": "missing"})
    assert response.status_code == 422
    assert b"Choose a project" in response.data
    with app.app_context():
        db.session.add(Experiment(name="Orphan", model_name="BERT", project_id="missing"))
        with pytest.raises(IntegrityError):
            db.session.commit()
        db.session.rollback()
        assert db.session.scalar(select(func.count()).select_from(Experiment)) == 0


def test_filtering_and_comparison_with_missing_and_zero(app):
    client = app.test_client()
    project_id = make_project(client)
    unrelated = make_project(client, "Unrelated")
    first = make_run(client, project_id, "Zero run", accuracy="0", loss="0")
    second = make_run(client, project_id, "Positive run", accuracy="0.7", loss="0.5")
    third = make_run(client, project_id, "Missing scores")
    foreign = make_run(client, unrelated, "Different project", accuracy="1")
    view = client.get(f"/experiments?project={project_id}")
    assert b"Positive run" in view.data and b"Different project" not in view.data

    choices = f"project={project_id}&selection={project_id}&run={first}&run={second}&run={third}&run={foreign}&run=missing"
    loss = client.get(f"/compare?{choices}&metric=loss").get_data(as_text=True)
    assert 'Zero run<small class="best-result">Best result' in loss
    assert 'Missing scores<small class="best-result">' not in loss
    assert "Some selections are unavailable" in loss and "Different project" not in loss
    accuracy = client.get(f"/compare?{choices}&metric=accuracy").get_data(as_text=True)
    assert 'Positive run<small class="best-result">Best result' in accuracy
    assert "0.0%" in accuracy and "70.0%" in accuracy


def test_seeding_is_explicit_repeatable_and_preserves_records(app):
    client = app.test_client()
    normal_id = make_project(client, "Keep my project")
    normal_run = make_run(client, normal_id)
    cli = app.test_cli_runner()
    assert "Added 3 sample projects and 6 sample runs" in cli.invoke(args=["seed-demo"]).output
    with app.app_context():
        db.session.get(Project, "plant-disease").name = "Updated sample title"
        db.session.commit()
    assert "Added 0 sample projects and 0 sample runs" in cli.invoke(args=["seed-demo"]).output
    with app.app_context():
        assert db.session.scalar(select(func.count()).select_from(Project)) == 4
        assert db.session.scalar(select(func.count()).select_from(Experiment)) == 7
        assert db.session.get(Project, "plant-disease").name == "Updated sample title"
        assert db.session.get(Experiment, "sample-1").is_sample
        assert not db.session.get(Experiment, normal_run).is_sample


def test_dashboard_f1_is_scoped_to_the_latest_runs_project(app):
    client = app.test_client()
    first_id = make_project(client, "First project")
    second_id = make_project(client, "Most recent project")
    make_run(client, first_id, "Unrelated highest score", f1="0.99")
    mid_run = make_run(client, second_id, "Best relevant score", f1="0.80")
    make_run(client, second_id, "Latest run", f1="0.60")
    home = client.get("/").get_data(as_text=True)
    assert "Within Most recent project" in home and "80.0%" in home
    assert f'/experiments/{mid_run}">Best relevant score' in home
    assert "Changes reset on restart" not in home
