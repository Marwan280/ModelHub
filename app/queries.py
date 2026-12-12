from sqlalchemy import func, or_, select
from sqlalchemy.orm import joinedload

from .extensions import db
from .models import Experiment, Project


def list_projects():
    return db.session.scalars(select(Project).order_by(Project.created_at.desc(), Project.id)).all()


def projects_with_counts(query="", activity="all"):
    count = func.count(Experiment.id)
    statement = (
        select(Project, count).outerjoin(Experiment).group_by(Project.id)
        .order_by(Project.created_at.desc(), Project.id)
    )
    if query:
        statement = statement.where(or_(
            Project.name.icontains(query, autoescape=True),
            Project.description.icontains(query, autoescape=True),
        ))
    if activity == "active":
        statement = statement.having(count > 0)
    elif activity == "empty":
        statement = statement.having(count == 0)
    return db.session.execute(statement).all()


def list_runs(project_id=None, limit=None):
    statement = (
        select(Experiment).options(joinedload(Experiment.project))
        .order_by(Experiment.created_at.desc(), Experiment.id)
    )
    if project_id:
        statement = statement.where(Experiment.project_id == project_id)
    if limit is not None:
        statement = statement.limit(limit)
    return db.session.scalars(statement).all()
