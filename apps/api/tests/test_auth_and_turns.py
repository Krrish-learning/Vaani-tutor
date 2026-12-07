from uuid import uuid4

from fastapi.testclient import TestClient


def _auth_headers(client: TestClient) -> dict[str, str]:
    email = f"learner-{uuid4().hex[:8]}@example.com"
    reg = client.post(
        "/api/auth/register",
        json={"email": email, "password": "password123", "display_name": "Learner"},
    )
    assert reg.status_code == 200, reg.text
    token = reg.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_demo_turn_contract(client: TestClient) -> None:
    response = client.post(
        "/api/turns/demo",
        json={"user_text": "Um I think maybe I can basically explain my project."},
    )
    assert response.status_code == 200
    body = response.json()
    assert "reply" in body and "top_fix" in body and "better" in body
    assert set(body["scores"]) == {"clarity", "structure", "brevity", "confidence"}


def test_session_turn_flow(client: TestClient) -> None:
    headers = _auth_headers(client)
    session = client.post(
        "/api/sessions",
        headers=headers,
        json={"scenario": "interview"},
    )
    assert session.status_code == 200, session.text
    session_id = session.json()["id"]

    turn = client.post(
        f"/api/sessions/{session_id}/turns",
        headers=headers,
        json={"user_text": "I worked on a payments tool that helped customers pay faster."},
    )
    assert turn.status_code == 200, turn.text
    feedback = turn.json()["feedback"]
    assert feedback["reply"]
    assert 0 <= feedback["scores"]["clarity"] <= 100

    ended = client.post(f"/api/sessions/{session_id}/end", headers=headers)
    assert ended.status_code == 200
    assert ended.json()["turn_count"] == 1
