from fastapi.testclient import TestClient


def _submit_checkin(client: TestClient, headers: dict[str, str], question_id: int, answer: str) -> None:
    response = client.post(
        "/api/v1/checkin",
        headers=headers,
        json={"responses": [{"question_id": question_id, "answer": answer}]},
    )
    assert response.status_code == 200


def test_dashboard_endpoints(client: TestClient, auth_headers: dict[str, str]) -> None:
    questions = client.get("/api/v1/questions", headers=auth_headers).json()
    question_id = questions[0]["id"]

    _submit_checkin(client, auth_headers, question_id, "I am afraid and insecure about my work.")
    _submit_checkin(client, auth_headers, question_id, "I am restless and need constant noise.")

    trend_res = client.get("/api/v1/dashboard/themes-trend", headers=auth_headers)
    assert trend_res.status_code == 200
    trend_items = trend_res.json()["items"]
    assert len(trend_items) >= 1

    recent_res = client.get("/api/v1/dashboard/recent-checkins", headers=auth_headers)
    assert recent_res.status_code == 200
    recent_items = recent_res.json()["items"]
    assert len(recent_items) == 2

