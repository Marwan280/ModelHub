from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from sqlalchemy import func, select

from ..extensions import db
from ..models import Experiment, Project
from ..queries import list_runs, projects_with_counts

bp = Blueprint("projects", __name__, url_prefix="/projects")


def get_project(project_id):
    project = db.session.get(Project, project_id) if len(project_id) <= 32 and "\x00" not in project_id else None
    if project is None:
        abort(404)
    return project


@bp.get("")
def index():
    query = request.args.get("q", "").replace("\x00", "").strip()[:120]
    activity = request.args.get("activity", "all")
    if activity not in ("all", "active", "empty"):
        activity = "all"
    return render_template(
        "projects/index.html", project_rows=projects_with_counts(query, activity), query=query,
        activity=activity, total=db.session.scalar(select(func.count()).select_from(Project)),
    )


@bp.route("/new", methods=["GET", "POST"])
def new():
    return project_form()


@bp.route("/<project_id>/edit", methods=["GET", "POST"])
def edit(project_id):
    return project_form(get_project(project_id))


def project_form(project=None):
    values = {"name": project.name, "description": project.description or ""} if project else {"name": "", "description": ""}
    errors = {}
    if request.method == "POST":
        values = {field: request.form.get(field, "").strip() for field in values}
        if not 1 <= len(values["name"]) <= 80 or "\x00" in values["name"]:
            errors["name"] = "Enter a valid project name with up to 80 characters."
        if len(values["description"]) > 300 or "\x00" in values["description"]:
            errors["description"] = "Enter a description of up to 300 characters."
        if not errors:
            record = project if project else Project()
            record.name = values["name"]
            record.description = values["description"] or None
            db.session.add(record)
            db.session.commit()
            flash("Project updated." if project else "Project created.")
            return redirect(url_for("projects.detail", project_id=record.id), code=303)
    return render_template("projects/new.html", values=values, errors=errors, project=project), 422 if errors else 200


@bp.get("/<project_id>")
def detail(project_id):
    project = get_project(project_id)
    return render_template("projects/detail.html", project=project, runs=list_runs(project_id))


@bp.route("/<project_id>/delete", methods=["GET", "POST"])
def delete(project_id):
    project = get_project(project_id)
    if request.method == "POST":
        db.session.delete(project)
        db.session.commit()
        flash("Project and its experiment runs deleted.")
        return redirect(url_for("projects.index"), code=303)
    run_count = db.session.scalar(select(func.count()).select_from(Experiment).where(Experiment.project_id == project_id))
    return render_template(
        "confirm_delete.html", kind="project", record=project, run_count=run_count,
        cancel_url=url_for("projects.detail", project_id=project_id),
    )
