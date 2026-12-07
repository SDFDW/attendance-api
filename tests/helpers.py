from app.core.security import hash_password
from app.models.academic import Course, Enrollment, Faculty, Student
from app.models.user import User


def make_user(db, email, password, role):
    user = User(
        email=email,
        hashed_password=hash_password(password),
        role=role,
        is_active=True,
    )
    db.add(user)
    db.flush()
    return user


def login(client, email, password):
    r = client.post("/auth/login", data={"username": email, "password": password})
    assert r.status_code == 200, r.text
    return {"Authorization": "Bearer " + r.json()["access_token"]}


def make_world(db):
    make_user(db, "admin@test.com", "adminpass1", "admin")
    fuser = make_user(db, "fac@test.com", "facpass123", "faculty")
    faculty = Faculty(user_id=fuser.id, name="Fac One", department="CS")
    suser = make_user(db, "stu@test.com", "stupass123", "student")
    student = Student(user_id=suser.id, roll_no="R1", name="Stu One", department="CS")
    db.add_all([faculty, student])
    db.flush()
    course = Course(code="CS101", name="Data Structures", faculty_id=faculty.id)
    db.add(course)
    db.flush()
    db.add(Enrollment(student_id=student.id, course_id=course.id))
    db.commit()
    return {"course_id": course.id, "student_id": student.id}


def run_sessions(client, headers, course_id, student_id, statuses):
    for day, status in enumerate(statuses, start=1):
        s = client.post(
            "/attendance/sessions",
            json={"course_id": course_id, "session_date": f"2026-12-{day:02d}"},
            headers=headers,
        )
        assert s.status_code == 201, s.text
        m = client.post(
            f"/attendance/sessions/{s.json()['id']}/mark",
            json={"records": [{"student_id": student_id, "status": status}]},
            headers=headers,
        )
        assert m.status_code == 200, m.text
