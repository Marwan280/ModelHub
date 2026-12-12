"""Create projects and experiments.

Revision ID: 4a1f02b3c710
Revises:
"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "4a1f02b3c710"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "projects",
        sa.Column("id", sa.String(32), primary_key=True),
        sa.Column("name", sa.String(80), nullable=False),
        sa.Column("description", sa.String(300)),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("is_sample", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.CheckConstraint("length(btrim(name)) > 0", name="ck_projects_name_present"),
    )
    op.create_table(
        "experiments",
        sa.Column("id", sa.String(32), primary_key=True),
        sa.Column("project_id", sa.String(32), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("model_name", sa.String(100), nullable=False),
        sa.Column("learning_rate", sa.Double()),
        sa.Column("batch_size", sa.Integer()),
        sa.Column("epochs", sa.Integer()),
        sa.Column("accuracy", sa.Double()),
        sa.Column("precision", sa.Double()),
        sa.Column("recall", sa.Double()),
        sa.Column("f1_score", sa.Double()),
        sa.Column("loss", sa.Double()),
        sa.Column("additional_hyperparameters", postgresql.JSONB(), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("notes", sa.Text()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("is_sample", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.CheckConstraint("length(btrim(name)) > 0", name="ck_experiments_name_present"),
        sa.CheckConstraint("length(btrim(model_name)) > 0", name="ck_experiments_model_present"),
        sa.CheckConstraint("learning_rate > 0 AND learning_rate < 'Infinity'::float8", name="ck_experiments_learning_rate"),
        sa.CheckConstraint("batch_size BETWEEN 1 AND 1000000", name="ck_experiments_batch_size"),
        sa.CheckConstraint("epochs BETWEEN 1 AND 1000000", name="ck_experiments_epochs"),
        sa.CheckConstraint("accuracy BETWEEN 0 AND 1", name="ck_experiments_accuracy"),
        sa.CheckConstraint("precision BETWEEN 0 AND 1", name="ck_experiments_precision"),
        sa.CheckConstraint("recall BETWEEN 0 AND 1", name="ck_experiments_recall"),
        sa.CheckConstraint("f1_score BETWEEN 0 AND 1", name="ck_experiments_f1_score"),
        sa.CheckConstraint("loss >= 0 AND loss < 'Infinity'::float8", name="ck_experiments_loss"),
        sa.CheckConstraint("jsonb_typeof(additional_hyperparameters) = 'object'", name="ck_experiments_hyperparameters_object"),
        sa.CheckConstraint("length(notes) <= 1000", name="ck_experiments_notes_length"),
    )
    op.create_index("ix_experiments_project_created_at", "experiments", ["project_id", "created_at"])
    op.create_index("ix_experiments_created_at", "experiments", ["created_at"])


def downgrade():
    op.drop_table("experiments")
    op.drop_table("projects")
