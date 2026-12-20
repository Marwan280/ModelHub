"""Authorized operations on the core ModelHub models in the demo database."""
import os
from functools import lru_cache

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert

from app import create_app
from app.extensions import db
from app.models import Experiment, Project
from app.queries import list_runs

from access import Access


@lru_cache
def workspace():
    url = os.environ["MODELHUB_BONUS_DATABASE_URL"]
    return create_app({"DATABASE_URL": url, "SECRET_KEY": os.environ["MODELHUB_BONUS_SECRET_KEY"]})


def owned_project(access, project_id):
    if access.project != project_id:
        raise ValueError("Project is outside the caller's scope.")
    project = db.session.get(Project, project_id)
    if project is None:
        raise ValueError("Project is unavailable.")
    return project


def search(access, query):
    with workspace().app_context():
        rows = db.session.scalars(
            select(Project).where(
                Project.id == access.project,
                Project.name.icontains(query.strip(), autoescape=True),
            )
        ).all()
        return [{"id": row.id, "name": row.name} for row in rows]


def describe_run(run):
    return {"id": run.id, "name": run.name, "model": run.model_name, "metrics": run.metrics}


def list_experiments(access, project_id, limit):
    with workspace().app_context():
        owned_project(access, project_id)
        return [describe_run(run) for run in list_runs(project_id, limit)]


def create_experiment(access: Access, project_id, name, model, accuracy, f1_score):
    if not access.can_write:
        raise ValueError("This token is read-only.")
    name, model = name.strip(), model.strip()
    for value in (name, model):
        if not value or any(ord(char) < 32 for char in value):
            raise ValueError("Use a nonempty single-line name and model.")
    with workspace().app_context():
        owned_project(access, project_id)
        record = Experiment(project_id=project_id, name=name, model_name=model,
                            accuracy=accuracy, f1_score=f1_score)
        db.session.add(record)
        db.session.commit()
        return describe_run(record)


def seed_project(project_id, name):
    with workspace().app_context():
        db.session.execute(insert(Project).values(id=project_id, name=name, is_sample=True)
                           .on_conflict_do_nothing(index_elements=[Project.id]))
        db.session.commit()
