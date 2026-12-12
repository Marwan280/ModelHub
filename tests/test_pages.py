import pytest

from conftest import submit


@pytest.mark.parametrize(
    ("path", "heading"),
    [
        ("/", "Overview"),
        ("/projects", "Projects"),
        ("/projects/new", "New project"),
        ("/projects/plant-disease", "Plant Disease Classifier"),
        ("/experiments", "Experiments"),
        ("/experiments/new?project=plant-disease", "Add experiment"),
        ("/compare", "Compare Runs"),
        ("/artifacts", "Artifacts"),
    ],
)
def test_pages_render(client, path, heading):
    response = client.get(path)
    assert response.status_code == 200
    assert f"<h1>{heading}</h1>" in response.get_data(as_text=True)


def test_project_filters(client):
    result = client.get("/projects?q=churn&activity=active").get_data(as_text=True)
    assert "Customer Churn" in result
    assert "Plant Disease Classifier" not in result


def test_create_project_and_run_with_optional_metrics(client):
    project = submit(client, "/projects/new", {"name": "Test vision project", "description": "A local test."})
    assert project.status_code == 303
    project_path = project.headers["Location"]
    project_id = project_path.rsplit("/", 1)[-1]
    assert b"No experiments yet" in client.get(project_path).data

    run = submit(client, "/experiments/new", {"project_id": project_id, "name": "Trial run", "model": "Test model"})
    assert run.status_code == 303
    detail = client.get(project_path).get_data(as_text=True)
    assert "Trial run" in detail
    assert "Test model" in detail
    assert "At least two runs are needed" in client.get(f"/compare?project={project_id}").get_data(as_text=True)


def test_invalid_project_and_experiment(client):
    assert submit(client, "/projects/new", {"name": "  "}).status_code == 422
    response = submit(client,
        "/experiments/new",
        {"project_id": "plant-disease", "name": "Bad values", "model": "Baseline", "accuracy": "1.2", "epochs": "-1", "extra": "[]"},
    )
    assert response.status_code == 422
    assert b"Accuracy must be a number from 0 to 1" in response.data
    assert b"Enter a JSON object" in response.data
    assert b"Bad values" not in client.get("/projects/plant-disease").data


def test_comparison_limits_results_to_the_selected_project(client):
    response = client.get(
        "/compare?project=plant-disease&selection=plant-disease&metric=loss&run=sample-1&run=sample-2&run=sample-3"
    ).get_data(as_text=True)
    assert "Loss by run" in response
    assert "Lower is better" in response
    assert "Side-by-side comparison" in response
    assert "Tuned baseline" not in response
    assert "Some selections are unavailable" in response


def test_comparison_handles_no_scores(client):
    response = client.get("/compare?project=plant-disease&metric=precision")
    assert b"No scores for this metric" in response.data


def test_artifacts_category_and_missing_project(client):
    assert b"No trained models yet" in client.get("/artifacts?type=models").data
    assert client.get("/projects/unknown").status_code == 404


def test_workspace_before_any_data_exists(app):
    client = app.test_client()
    assert b"Start with a project" in client.get("/").data
    assert b"No projects yet" in client.get("/projects").data
    assert b"Create a project first" in client.get("/experiments/new").data
    assert b"No runs to compare" in client.get("/compare").data
