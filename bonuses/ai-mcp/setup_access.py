"""Generate two isolated demo workspaces and private local client tokens."""
import argparse
import hashlib
import json
import secrets
import uuid
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="Private directory outside the repository")
    root = parser.parse_args().directory.resolve()
    repo = Path(__file__).resolve().parents[2]
    if root == repo or repo in root.parents:
        parser.error("Choose a directory outside the ModelHub repository.")
    root.mkdir(parents=True, exist_ok=False)
    records = {}
    scopes = []
    for caller, mode in (("presenter", "write"), ("reviewer", "read")):
        token = secrets.token_urlsafe(40)
        project_id = uuid.uuid4().hex
        records[caller] = {"token": token, "project_id": project_id, "mode": mode}
        digest = hashlib.sha256(token.encode("ascii")).hexdigest()
        scopes.append(f"{caller}:{project_id}:{mode}:{digest}")
    (root / "client-tokens.json").write_text(json.dumps(records, indent=2), encoding="utf-8")
    (root / "accounts.txt").write_text("\n".join(scopes), encoding="utf-8")
    (root / "app-secret.txt").write_text(secrets.token_urlsafe(48), encoding="utf-8")
    print("Generated access files. Keep the directory private.")


if __name__ == "__main__":
    main()
