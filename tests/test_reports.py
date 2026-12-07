from tests.helpers import login, make_world, run_sessions


def test_exactly_75_percent_is_not_flagged(client, db):
    ids = make_world(db)
    fac = login(client, "fac@test.com", "facpass123")
    run_sessions(
        client, fac, ids["course_id"], ids["student_id"],
        ["present", "present", "present", "absent"],
    )
    r = client.get("/reports/below-threshold", headers=fac)
    assert r.status_code == 200
    assert r.json() == []


def test_below_75_percent_is_flagged(client, db):
    ids = make_world(db)
    fac = login(client, "fac@test.com", "facpass123")
    run_sessions(
        client, fac, ids["course_id"], ids["student_id"],
        ["present", "present", "present", "absent", "absent"],
    )
    r = client.get("/reports/below-threshold", headers=fac)
    assert r.status_code == 200
    rows = r.json()
    assert len(rows) == 1
    assert rows[0]["percentage"] == 60.0


def test_student_sees_own_percentage(client, db):
    ids = make_world(db)
    fac = login(client, "fac@test.com", "facpass123")
    run_sessions(
        client, fac, ids["course_id"], ids["student_id"],
        ["present", "present", "present", "absent", "absent"],
    )
    stu = login(client, "stu@test.com", "stupass123")
    r = client.get("/reports/my-attendance", headers=stu)
    assert r.status_code == 200
    row = r.json()[0]
    assert row["sessions_held"] == 5
    assert row["sessions_present"] == 3
    assert row["percentage"] == 60.0


def test_no_sessions_gives_no_percentage(client, db):
    make_world(db)
    stu = login(client, "stu@test.com", "stupass123")
    r = client.get("/reports/my-attendance", headers=stu)
    assert r.status_code == 200
    assert r.json()[0]["percentage"] is None


def test_student_cannot_see_low_attendance_list(client, db):
    make_world(db)
    stu = login(client, "stu@test.com", "stupass123")
    r = client.get("/reports/below-threshold", headers=stu)
    assert r.status_code == 403
