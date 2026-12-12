from flask import Blueprint, render_template, request
from sqlalchemy import func, select

from ..extensions import db
from ..models import Experiment
from ..queries import list_runs, projects_with_counts

bp = Blueprint("dashboard", __name__)

ARTIFACT_TYPES = {
    "datasets": "Datasets",
    "models": "Trained models",
    "plots": "Plots",
    "outputs": "Experiment outputs",
}


@bp.get("/")
def index():
    project_rows = projects_with_counts()
    runs = list_runs(limit=4)
    best_run = None
    if runs:
        best_run = db.session.scalar(
            select(Experiment).where(Experiment.project_id == runs[0].project_id, Experiment.f1_score.is_not(None))
            .order_by(Experiment.f1_score.desc(), Experiment.created_at.desc(), Experiment.id).limit(1)
        )
    return render_template(
        "dashboard.html", project_rows=project_rows, runs=runs, best_run=best_run,
        has_samples=any(project.is_sample for project, _ in project_rows),
        run_count=db.session.scalar(select(func.count()).select_from(Experiment)),
    )


@bp.get("/artifacts")
def artifacts():
    category = request.args.get("type", "all")
    if category not in ARTIFACT_TYPES:
        category = "all"
    return render_template("artifacts.html", categories=ARTIFACT_TYPES, category=category)
