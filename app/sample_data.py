from datetime import UTC, datetime

import click
from flask.cli import with_appcontext
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert

from .extensions import db
from .models import Experiment, Project

SAMPLE_PROJECTS = (
    ("plant-disease", "Plant Disease Classifier", "Identify common leaf diseases from images of tomato plants."),
    ("customer-churn", "Customer Churn", "Compare models for predicting customer churn from account activity."),
    ("review-sentiment", "Review Sentiment", "Classify short product reviews by sentiment."),
)

# These illustrative numbers are manually defined and do not represent measured training results.
SAMPLE_RUNS = (
    ("plant-disease", "Augmented training", "EfficientNet-B0", "2026-12-09", 0.952, 0.941, 0.123, 0.0005, 32, 24),
    ("customer-churn", "Tuned baseline", "XGBoost", "2026-12-08", 0.893, 0.867, 0.241, 0.03, None, None),
    ("plant-disease", "Frozen backbone", "ResNet-18", "2026-12-07", 0.913, 0.896, 0.208, 0.001, 32, 20),
    ("review-sentiment", "TF-IDF baseline", "Logistic Regression", "2026-12-06", 0.872, 0.851, None, None, None, None),
    ("plant-disease", "First baseline", "MobileNetV3", "2026-12-05", 0.876, 0.859, 0.334, 0.001, 16, 15),
    ("customer-churn", "Random forest baseline", "Random Forest", "2026-12-04", 0.861, 0.823, None, None, None, None),
)


@click.command("seed-demo")
@with_appcontext
def seed_demo():
    """Add labeled demonstration projects and runs."""
    project_rows = [
        {"id": project_id, "name": name, "description": description, "is_sample": True,
         "created_at": datetime(2026, 12, 1, tzinfo=UTC), "updated_at": datetime(2026, 12, 1, tzinfo=UTC)}
        for project_id, name, description in SAMPLE_PROJECTS
    ]
    with db.session.begin():
        projects_added = len(db.session.scalars(
            insert(Project).values(project_rows).on_conflict_do_nothing(index_elements=[Project.id]).returning(Project.id)
        ).all())
        eligible_ids = set(db.session.scalars(select(Project.id).where(
            Project.id.in_([row["id"] for row in project_rows]), Project.is_sample.is_(True),
        )))
        runs = []
        for index, sample in enumerate(SAMPLE_RUNS, start=1):
            project_id, name, model, date, accuracy, f1, loss, rate, batch_size, epochs = sample
            if project_id not in eligible_ids:
                continue
            timestamp = datetime.fromisoformat(date).replace(tzinfo=UTC)
            runs.append({
                "id": f"sample-{index}", "project_id": project_id, "name": name, "model_name": model,
                "created_at": timestamp, "updated_at": timestamp, "is_sample": True,
                "accuracy": accuracy, "f1_score": f1, "loss": loss, "learning_rate": rate,
                "batch_size": batch_size, "epochs": epochs,
            })
        runs_added = 0
        if runs:
            runs_added = len(db.session.scalars(
                insert(Experiment).values(runs).on_conflict_do_nothing(index_elements=[Experiment.id]).returning(Experiment.id)
            ).all())
    click.echo(f"Added {projects_added} sample projects and {runs_added} sample runs.")
