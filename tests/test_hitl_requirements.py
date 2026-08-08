import time
from app.workflows.requirement_gathering import RequirementGatheringWorkflow

def test_hitl_requirements_flow(client, test_db):
    # Register & get token
    client.post("/api/v1/auth/register", json={
        "email": "hitl_user@example.com",
        "password": "SecretPassword123!",
        "full_name": "HITL User"
    })
    token = client.post("/api/v1/auth/login", json={
        "email": "hitl_user@example.com",
        "password": "SecretPassword123!"
    }).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Create Project
    create_res = client.post("/api/v1/projects", json={
        "name": "HITL Workflow Test Project",
        "description": "Testing HITL requirement gathering approval flow"
    }, headers=headers)
    assert create_res.status_code == 201
    project_id = create_res.json()["id"]

    # 1. Trigger Requirements Workflow
    req_res = client.post(f"/api/v1/projects/{project_id}/workflows/requirements", headers=headers)
    assert req_res.status_code == 202
    run_id = req_res.json()["id"]

    # Synchronously run the workflow execution to simulate background task
    RequirementGatheringWorkflow.run(test_db, run_id, project_id)

    # 2. Check Requirement Run Status -> should be 'paused' awaiting HITL approval
    status_res = client.get(f"/api/v1/projects/{project_id}/workflows/runs/{run_id}", headers=headers)
    assert status_res.status_code == 200
    run_data = status_res.json()
    assert run_data["status"] == "paused"
    assert run_data["checkpoint_id"] == f"hitl_req_approval_{run_id}"
    assert run_data["result_artifact"] is not None

    # 3. Attempting to trigger Planning workflow should fail (400) because Requirements is not yet approved
    plan_blocked_res = client.post(f"/api/v1/projects/{project_id}/workflows/planning", headers=headers)
    assert plan_blocked_res.status_code == 400
    assert "Requirement Gathering workflow must be completed and approved" in plan_blocked_res.json()["detail"]

    # 4. Approve the Requirement Spec via HITL resume endpoint
    resume_res = client.post(
        f"/api/v1/projects/{project_id}/workflows/runs/{run_id}/resume",
        json={"action": "approve"},
        headers=headers
    )
    assert resume_res.status_code == 200
    assert resume_res.json()["status"] == "completed"

    # 5. Now triggering Planning workflow should succeed (202)
    plan_allowed_res = client.post(f"/api/v1/projects/{project_id}/workflows/planning", headers=headers)
    assert plan_allowed_res.status_code == 202
