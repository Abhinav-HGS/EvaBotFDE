def test_get_profile_success(client):
    res = client.get("/me/profile", headers={"X-Employee-Code": "EMP-002"})
    assert res.status_code == 200
    body = res.json()
    assert body["employee_code"] == "EMP-002"
    assert "deleted_at" not in body  # Ensures internal audit fields never leak


def test_get_profile_not_found(client):
    res = client.get("/me/profile", headers={"X-Employee-Code": "EMP-999"})
    assert res.status_code == 404
    body = res.json()
    assert body["error_code"] == "EMPLOYEE_NOT_FOUND"
    assert "trace_id" in body