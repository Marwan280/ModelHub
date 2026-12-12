from datetime import datetime
from uuid import uuid4

from sqlalchemy import CheckConstraint, DateTime, Double, ForeignKey, Index, String, Text, func, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .extensions import db

METRICS = {
    "accuracy": "Accuracy",
    "precision": "Precision",
    "recall": "Recall",
    "f1": "F1-score",
    "loss": "Loss",
}


class Project(db.Model):
    __tablename__ = "projects"
    __table_args__ = (CheckConstraint("length(btrim(name)) > 0", name="ck_projects_name_present"),)

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=lambda: uuid4().hex)
    name: Mapped[str] = mapped_column(String(80))
    description: Mapped[str | None] = mapped_column(String(300))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    is_sample: Mapped[bool] = mapped_column(server_default=text("false"))

    experiments: Mapped[list["Experiment"]] = relationship(
        back_populates="project", cascade="all, delete-orphan", passive_deletes=True,
    )


class Experiment(db.Model):
    __tablename__ = "experiments"
    __table_args__ = (
        CheckConstraint("length(btrim(name)) > 0", name="ck_experiments_name_present"),
        CheckConstraint("length(btrim(model_name)) > 0", name="ck_experiments_model_present"),
        CheckConstraint("learning_rate > 0 AND learning_rate < 'Infinity'::float8", name="ck_experiments_learning_rate"),
        CheckConstraint("batch_size BETWEEN 1 AND 1000000", name="ck_experiments_batch_size"),
        CheckConstraint("epochs BETWEEN 1 AND 1000000", name="ck_experiments_epochs"),
        CheckConstraint("accuracy BETWEEN 0 AND 1", name="ck_experiments_accuracy"),
        CheckConstraint("precision BETWEEN 0 AND 1", name="ck_experiments_precision"),
        CheckConstraint("recall BETWEEN 0 AND 1", name="ck_experiments_recall"),
        CheckConstraint("f1_score BETWEEN 0 AND 1", name="ck_experiments_f1_score"),
        CheckConstraint("loss >= 0 AND loss < 'Infinity'::float8", name="ck_experiments_loss"),
        CheckConstraint("jsonb_typeof(additional_hyperparameters) = 'object'", name="ck_experiments_hyperparameters_object"),
        CheckConstraint("length(notes) <= 1000", name="ck_experiments_notes_length"),
        Index("ix_experiments_project_created_at", "project_id", "created_at"),
        Index("ix_experiments_created_at", "created_at"),
    )

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=lambda: uuid4().hex)
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(100))
    model_name: Mapped[str] = mapped_column(String(100))
    learning_rate: Mapped[float | None] = mapped_column(Double)
    batch_size: Mapped[int | None] = mapped_column()
    epochs: Mapped[int | None] = mapped_column()
    accuracy: Mapped[float | None] = mapped_column(Double)
    precision: Mapped[float | None] = mapped_column(Double)
    recall: Mapped[float | None] = mapped_column(Double)
    f1_score: Mapped[float | None] = mapped_column(Double)
    loss: Mapped[float | None] = mapped_column(Double)
    additional_hyperparameters: Mapped[dict] = mapped_column(JSONB, server_default=text("'{}'::jsonb"))
    notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    is_sample: Mapped[bool] = mapped_column(server_default=text("false"))

    project: Mapped[Project] = relationship(back_populates="experiments")

    @property
    def metrics(self):
        return {"accuracy": self.accuracy, "precision": self.precision, "recall": self.recall,
                "f1": self.f1_score, "loss": self.loss}
