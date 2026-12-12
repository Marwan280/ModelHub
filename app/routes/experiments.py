import json
import math

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from ..extensions import db
from ..models import METRICS, Experiment
from ..queries import list_projects, list_runs
from .projects import get_project

bp = Blueprint("experiments", __name__)
NUMBER_FIELDS = {"learning_rate": "Learning rate", "batch_size": "Batch size", "epochs": "Epochs", **METRICS}


def read_numbers(values, errors):
    numbers = {}
    for key, label in NUMBER_FIELDS.items():
        if not values[key]:
            continue
        if key in ("batch_size", "epochs"):
            try:
                number = int(values[key])
                if not 1 <= number <= 1_000_000:
                    raise ValueError
            except ValueError:
                errors[key] = f"{label} must be a whole number from 1 to 1,000,000."
                continue
        else:
            try:
                number = float(values[key])
            except ValueError:
                number = math.nan
            if key == "learning_rate" and (not math.isfinite(number) or number <= 0):
                errors[key] = "Enter a learning rate greater than zero."
            elif key == "loss" and (not math.isfinite(number) or number < 0):
                errors[key] = "Enter a loss of zero or greater."
            elif key in METRICS and key != "loss" and not 0 <= number <= 1:
                errors[key] = f"{label} must be a number from 0 to 1."
        numbers[key] = number
    return numbers


@bp.get("/experiments")
def index():
    project_id = request.args.get("project", "")
    if project_id:
        get_project(project_id)
    return render_template(
        "experiments/index.html", projects=list_projects(), project_id=project_id, runs=list_runs(project_id),
    )


@bp.route("/experiments/new", methods=["GET", "POST"])
def new():
    return experiment_form()


def get_run(run_id):
    run = db.session.get(Experiment, run_id) if len(run_id) <= 32 and "\x00" not in run_id else None
    if run is None:
        abort(404)
    return run


@bp.get("/experiments/<run_id>")
def detail(run_id):
    return render_template("experiments/detail.html", run=get_run(run_id), metrics=METRICS)


@bp.route("/experiments/<run_id>/edit", methods=["GET", "POST"])
def edit(run_id):
    return experiment_form(get_run(run_id))


@bp.route("/experiments/<run_id>/delete", methods=["GET", "POST"])
def delete(run_id):
    run = get_run(run_id)
    project_id = run.project_id
    if request.method == "POST":
        db.session.delete(run)
        db.session.commit()
        flash("Experiment deleted.")
        return redirect(url_for("projects.detail", project_id=project_id), code=303)
    return render_template(
        "confirm_delete.html", kind="experiment", record=run,
        cancel_url=url_for("experiments.detail", run_id=run_id),
    )


def experiment_form(run=None):
    projects = list_projects()
    project_ids = {project.id for project in projects}
    field_names = ("project_id", "name", "model", *NUMBER_FIELDS, "extra", "notes")
    errors = {}
    if request.method == "GET":
        values = dict.fromkeys(field_names, "")
        if run:
            values.update(project_id=run.project_id, name=run.name, model=run.model_name, notes=run.notes or "")
            numbers = {"learning_rate": run.learning_rate, "batch_size": run.batch_size, "epochs": run.epochs, **run.metrics}
            values.update({key: value for key, value in numbers.items() if value is not None})
            if run.additional_hyperparameters:
                values["extra"] = json.dumps(run.additional_hyperparameters, ensure_ascii=False)
        else:
            values["project_id"] = request.args.get("project", "")
            if values["project_id"]:
                get_project(values["project_id"])
    else:
        values = {field: request.form.get(field, "").strip() for field in field_names}
        if values["project_id"] not in project_ids:
            errors["project_id"] = "Choose a project for this run."
        for key, label in (("name", "experiment name"), ("model", "model name")):
            if not 1 <= len(values[key]) <= 100 or "\x00" in values[key]:
                errors[key] = f"Enter a valid {label} with up to 100 characters."
        if len(values["notes"]) > 1000 or "\x00" in values["notes"]:
            errors["notes"] = "Enter notes of up to 1,000 characters."
        numbers = read_numbers(values, errors)
        extra = {}
        if values["extra"]:
            try:
                if len(values["extra"]) > 1000:
                    raise ValueError
                extra = json.loads(values["extra"])
                if not isinstance(extra, dict):
                    raise ValueError
                serialized = json.dumps(extra, allow_nan=False, ensure_ascii=False)
                serialized.encode("utf-8")
                if r"\u0000" in serialized.replace("\\\\", ""):
                    raise ValueError
            except (ValueError, RecursionError):
                errors["extra"] = 'Enter a JSON object inside braces, such as {"optimizer": "Adam"}, up to 1,000 characters.'
        if not errors:
            record = run if run else Experiment()
            record.project_id = values["project_id"]
            record.name = values["name"]
            record.model_name = values["model"]
            record.notes = values["notes"] or None
            record.additional_hyperparameters = extra
            for key in NUMBER_FIELDS:
                setattr(record, "f1_score" if key == "f1" else key, numbers.get(key))
            db.session.add(record)
            db.session.commit()
            if run:
                flash("Experiment updated.")
                return redirect(url_for("experiments.detail", run_id=record.id), code=303)
            flash("Experiment saved.")
            return redirect(url_for("projects.detail", project_id=record.project_id, _anchor=record.id), code=303)

    return render_template(
        "experiments/new.html", projects=projects, project_ids=project_ids, values=values, errors=errors,
        metrics=METRICS, run=run,
    ), 422 if errors else 200


@bp.get("/compare")
def compare():
    projects = list_projects()
    project_id = request.args.get("project", "")
    if project_id:
        get_project(project_id)
    elif projects:
        project_id = projects[0].id
    candidates = list_runs(project_id) if project_id else []
    metric = request.args.get("metric", "f1")
    if metric not in METRICS:
        metric = "f1"

    submitted = request.args.get("selection") == project_id and "selection" in request.args
    requested = set(request.args.getlist("run")) if submitted else {run.id for run in candidates[:3]}
    selected = [run for run in candidates if run.id in requested]
    invalid_runs = bool(requested - {run.id for run in selected})
    too_many = len(selected) > 4
    selected = selected[:4]
    scored = [run.metrics[metric] for run in selected if run.metrics[metric] is not None]
    scale = max(scored, default=0) if metric == "loss" else 1
    best_score = (min(scored) if metric == "loss" else max(scored)) if scored else None
    return render_template(
        "experiments/compare.html", projects=projects, project_id=project_id, candidates=candidates, selected=selected,
        metric=metric, metrics=METRICS, scale=scale, best_score=best_score, too_many=too_many, invalid_runs=invalid_runs,
    )
