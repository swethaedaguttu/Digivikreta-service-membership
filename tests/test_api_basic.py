from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_member_and_plan_and_subscription_and_attendance_flow():
    # create member
    m_resp = client.post(
        "/members",
        json={"name": "Test User", "phone": "1234567890", "status": "active"},
    )
    assert m_resp.status_code == 201
    member_id = m_resp.json()["id"]

    # create plan
    p_resp = client.post(
        "/plans",
        json={"name": "Test Plan", "price": 100.0, "duration_days": 10},
    )
    assert p_resp.status_code == 201
    plan_id = p_resp.json()["id"]

    # create subscription
    s_resp = client.post(
        "/subscriptions",
        json={"member_id": member_id, "plan_id": plan_id, "start_date": "2025-01-01"},
    )
    assert s_resp.status_code == 201

    # attendance check-in
    a_resp = client.post("/attendance/check-in", json={"member_id": member_id})
    assert a_resp.status_code == 200

    # verify attendance list
    att_list = client.get(f"/members/{member_id}/attendance")
    assert att_list.status_code == 200
    data = att_list.json()
    assert len(data) >= 1


