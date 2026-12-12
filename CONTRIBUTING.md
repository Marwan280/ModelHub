# Contributing to ModelHub

1. Start from an up-to-date `main` and create a short-lived branch named for the change, such as `feature/artifact-upload` or `docs/network-evidence`.
2. Keep each pull request focused. Link the relevant issue or milestone when available. Include migration files when a change updates the database schema.
3. Run the relevant [local checks](docs/development.md#run-the-tests) and describe the actual results in the pull request. For UI changes, include a screenshot when it helps review the change.
4. Request a teammate's review and check the GitHub Actions result before merging.

Use synthetic records for demos and screenshots. Before committing, review the staged diff for credentials, personal data, and generated files. Follow the [security guidance](SECURITY.md) when reporting sensitive findings.

Record each person's technical work with the date, task, and commit, pull request, or evidence link. Use [the contribution log](docs/contributions.md) for work completed before Git history was available and for other work that needs an evidence reference. Credit external sources and document any AI-assisted work the team reviewed.
