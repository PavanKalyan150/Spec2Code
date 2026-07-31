def test_project_lifecycle(client):
    # Register & get token
    client.post("/api/v1/auth/register", json={
        "email": "project_owner@example.com",
        "password": "SecretPassword123!",
        "full_name": "Project Owner"
    })
    token = client.post("/api/v1/auth/login", json={
        "email": "project_owner@example.com",
        "password": "SecretPassword123!"
    }).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Create Project
    create_res = client.post("/api/v1/projects", json={
        "name": "AI Code Gen Platform",
        "description": "FastAPI + SQLAlchemy + MySQL backend project."
    }, headers=headers)
    assert create_res.status_code == 201
    project_data = create_res.json()
    project_id = project_data["id"]

    # Get Project
    get_res = client.get(f"/api/v1/projects/{project_id}", headers=headers)
    assert get_res.status_code == 200
    assert get_res.json()["name"] == "AI Code Gen Platform"

    # List Projects
    list_res = client.get("/api/v1/projects", headers=headers)
    assert list_res.status_code == 200
    assert len(list_res.json()) >= 1
