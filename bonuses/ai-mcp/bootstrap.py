"""Initialize a dedicated bonus database and seed synthetic projects."""
import os

from flask_migrate import upgrade

from access import accounts
from service import seed_project, workspace


def main():
    if os.getenv("MODELHUB_BONUS_CONFIRM_DEMO_DB") != "yes":
        raise SystemExit("Confirm that the configured database is dedicated to the bonus.")
    scopes = {scope.project: scope.caller for _, scope in accounts()}
    if not scopes:
        raise SystemExit("Configure MCP access before seeding projects.")
    with workspace().app_context():
        upgrade()
    for project_id, caller in scopes.items():
        seed_project(project_id, f"ModelHub Demo ({caller})")
    print(f"Dedicated database is ready with {len(scopes)} project(s).")


if __name__ == "__main__":
    main()
