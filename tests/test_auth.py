from tests.helpers import login, make_world


def test_login_wrong_password(client, db):
    make_world(db)
    r = client.post("/auth/login", data={"username": "fac@test.com", "password": "wrong"})
    assert r.status_code == 401


def test_login_and_me(client, db):
    make_world(db)
    headers = login(client, "fac@test.com", "facpass123")
    r = client.get("/auth/me", headers=headers)
    assert r.status_code == 200
    assert r.json()["role"] == "faculty"


def test_protected_endpoint_needs_token(client, db):
    r = client.get("/auth/me")
    assert r.status_code == 401


def test_student_cannot_use_admin_endpoint(client, db):
    make_world(db)
    headers = login(client, "stu@test.com", "stupass123")
    r = client.get("/admin/students", headers=headers)
    assert r.status_code == 403
