from app.models.academic import Faculty
from tests.helpers import login, make_user, make_world


def test_faculty_marks_attendance(client, db):
    ids = make_world(db)
    headers = login(client, "fac@test.com", "facpass123")
    s = client.post(
        "/attendance/sessions",
        json={"course_id": ids["course_id"], "session_date": "2026-12-01"},
        headers=headers,
    )
    assert s.status_code == 201
    m = client.post(
        f"/attendance/sessions/{s.json()['id']}/mark",
        json={"records": [{"student_id": ids["student_id"], "status": "present"}]},
        headers=headers,
    )
    assert m.status_code == 200
    assert m.json()[0]["status"] == "present"


def test_other_faculty_cannot_use_course(client, db):
    ids = make_world(db)
    other = make_user(db, "other@test.com", "otherpass1", "faculty")
    db.add(Faculty(user_id=other.id, name="Other", department="CS"))
    db.commit()
    headers = login(client, "other@test.com", "otherpass1")
    r = client.post(
        "/attendance/sessions",
        json={"course_id": ids["course_id"], "session_date": "2026-12-01"},
        headers=headers,
    )
    assert r.status_code == 403


def test_unenrolled_student_rejected(client, db):
    ids = make_world(db)
    headers = login(client, "fac@test.com", "facpass123")
    s = client.post(
        "/attendance/sessions",
        json={"course_id": ids["course_id"], "session_date": "2026-12-01"},
        headers=headers,
    )
    m = client.post(
        f"/attendance/sessions/{s.json()['id']}/mark",
        json={"records": [{"student_id": 999, "status": "present"}]},
        headers=headers,
    )
    assert m.status_code == 400


def test_duplicate_session_rejected(client, db):
    ids = make_world(db)
    headers = login(client, "fac@test.com", "facpass123")
    body = {"course_id": ids["course_id"], "session_date": "2026-12-01"}
    first = client.post("/attendance/sessions", json=body, headers=headers)
    second = client.post("/attendance/sessions", json=body, headers=headers)
    assert first.status_code == 201
    assert second.status_code == 409
