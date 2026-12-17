# Milestone B · Phase 2

## Database schema

| Table | Columns and constraints |
| --- | --- |
| `projects` | Primary key `id`, required `name`, optional `description`, UTC `created_at` and `updated_at`, and `is_sample`. |
| `experiments` | Primary key `id`, required `project_id`, `name` and `model_name`, optional `learning_rate`, `batch_size` and `epochs`, nullable `accuracy`, `precision`, `recall`, `f1_score` and `loss`, JSONB `additional_hyperparameters`, optional `notes`, UTC `created_at` and `updated_at`, and `is_sample`. |

A project can have many experiments. The foreign key links each experiment to a valid project and cascades deletes when a project is deleted. The app requires confirmation before sending a CSRF-protected delete request. Database checks enforce the metric ranges and the JSON object shape. The experiment indexes support recent-run queries and queries filtered by project. A missing metric stays `NULL`. Zero remains a recorded value.

The dashboard shows the highest recorded F1 within the latest run's project. Compare Runs ranks only the experiments selected from one project and marks the best recorded result for that metric. Loss uses the lowest value.

## Verification

- PostgreSQL 16.16 accepted migration `4a1f02b3c710`. `flask db check` reported that the schema matches the models.
- All 30 pytest tests passed against the separate PostgreSQL test database.
- A Chrome session created **Sentiment Analysis Demo** and both runs through the app. The original Flask process exited, the listener was checked while stopped, and a new Flask process reopened the same project and runs. The browser reported no console errors during the check. [Restart evidence](restart-evidence.txt)
- A direct PostgreSQL query after the restart returned both stored runs. The scores are synthetic demonstration values. [SQL and results](postgres-evidence.txt)

| Experiment | Model | Accuracy | F1-score |
| --- | --- | ---: | ---: |
| Baseline Run | Logistic Regression | 0.85 | 0.82 |
| Improved Run | BERT | 0.94 | 0.93 |

## Screenshots

- [Desktop comparison before restart](screenshots/01-comparison-before-restart-desktop.png)
- [Desktop project after restart](screenshots/02-project-after-restart-desktop.png)
- [Mobile comparison after restart](screenshots/03-comparison-after-restart-mobile.png)
- [Mobile run detail after restart](screenshots/04-experiment-after-restart-mobile.png)

The workspace is for local use and provides shared access to records. The Artifacts page previews planned file features. [Phase 3 verification](../../progress.md#phase-3-verification) records the completed Docker Compose setup.
