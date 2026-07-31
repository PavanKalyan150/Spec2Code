def test_register_and_login(client):
    # Register user
    reg_response = client.post("/api/v1/auth/register", json={
        "email": "developer@example.com",
        "password": "SecretPassword123!",
        "full_name": "Test Builder"
    })
    assert reg_response.status_code == 201
    data = reg_response.json()
    assert data["email"] == "developer@example.com"

    # Login user
    login_response = client.post("/api/v1/auth/login", json={
        "email": "developer@example.com",
        "password": "SecretPassword123!"
    })
    assert login_response.status_code == 200
    token_data = login_response.json()
    assert "access_token" in token_data
    token = token_data["access_token"]

    # Access /me endpoint
    me_response = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_response.status_code == 200
    assert me_response.json()["email"] == "developer@example.com"
