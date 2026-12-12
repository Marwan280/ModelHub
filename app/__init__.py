from flask import Flask, render_template
from flask_wtf.csrf import CSRFError
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from .config import ROOT, load_config
from .extensions import csrf, db, migrate
from .routes import dashboard, experiments, projects
from .sample_data import seed_demo


def create_app(config=None):
    app = Flask(__name__)
    load_config(app, config)
    db.init_app(app)
    migrate.init_app(app, db, directory=str(ROOT / "migrations"))
    csrf.init_app(app)
    app.cli.add_command(seed_demo)
    app.register_blueprint(dashboard.bp)
    app.register_blueprint(projects.bp)
    app.register_blueprint(experiments.bp)

    @app.template_filter("score")
    def score(value, metric="accuracy"):
        if value is None:
            return "—"
        return f"{value:.4g}" if metric == "loss" else f"{value:.1%}"

    @app.template_filter("short_date")
    def short_date(value):
        return f"{value:%b} {value.day}, {value.year}"

    @app.errorhandler(CSRFError)
    def invalid_form(_error):
        return render_template("error.html", title="Form session expired", message="Reload the form and try again."), 400

    @app.errorhandler(404)
    def missing_record(_error):
        return render_template("error.html", title="Page not found", message="The page or record may have been removed."), 404

    @app.errorhandler(413)
    def oversized_form(_error):
        return render_template("error.html", title="Form is too large", message="Shorten the submitted text and try again."), 413

    @app.errorhandler(IntegrityError)
    def record_conflict(error):
        db.session.rollback()
        app.logger.warning("A database constraint rejected a change (%s)", type(error).__name__)
        return render_template("error.html", title="Could not save the change", message="Refresh the page and try again. The related record may have changed."), 409

    @app.errorhandler(SQLAlchemyError)
    def database_unavailable(error):
        db.session.rollback()
        app.logger.error("A database operation failed (%s)", type(error).__name__)
        return render_template("error.html", title="Database unavailable", message="Check that the local ModelHub database is running and up to date."), 503

    return app
