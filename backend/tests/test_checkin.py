from fastapi.testclient import TestClient


def test_checkin_submission_and_history(client: TestClient, auth_headers: dict[str, str]) -> None:
    questions_res = client.get("/api/v1/questions", headers=auth_headers)
    assert questions_res.status_code == 200
    questions = questions_res.json()
    assert len(questions) == 5

    checkin_res = client.post(
        "/api/v1/checkin",
        headers=auth_headers,
        json={
            "responses": [
                {"question_id": questions[0]["id"], "answer": "I feel afraid and anxious about my future."},
                {"question_id": questions[1]["id"], "answer": "I could not rest and felt restless."},
                {"question_id": questions[2]["id"], "answer": "I judged others in a conversation."},
            ]
        },
    )
    assert checkin_res.status_code == 200, checkin_res.text
    payload = checkin_res.json()
    assert payload["checkin"]["id"] > 0
    assert len(payload["checkin"]["detected_themes"]) >= 1
    assert len(payload["recommendations"]) >= 1

    history_res = client.get("/api/v1/checkin/history", headers=auth_headers)
    assert history_res.status_code == 200
    history = history_res.json()
    assert len(history) == 1


def test_recommendations_endpoint(client: TestClient, auth_headers: dict[str, str]) -> None:
    questions = client.get("/api/v1/questions", headers=auth_headers).json()
    checkin_res = client.post(
        "/api/v1/checkin",
        headers=auth_headers,
        json={
            "responses": [
                {"question_id": questions[0]["id"], "answer": "I am afraid and unsure today."},
            ]
        },
    )
    assert checkin_res.status_code == 200
    checkin_id = checkin_res.json()["checkin"]["id"]

    rec_res = client.get(f"/api/v1/recommendations?checkin_id={checkin_id}", headers=auth_headers)
    assert rec_res.status_code == 200
    recs = rec_res.json()
    assert len(recs) >= 1

