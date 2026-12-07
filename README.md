![Tests](https://github.com/SDFDW/attendance-api/actions/workflows/ci.yml/badge.svg)

# Attendance API

A backend API for tracking college attendance. Admins manage students, faculty and courses, faculty mark attendance for class sessions, and students see their attendance percentage per course. Faculty and admin get a list of students below 75%.

## Features

- Login with JWT tokens and three roles: admin, faculty, student
- Admin endpoints for faculty, students, courses and enrollments
- Faculty mark attendance for their own courses only
- Students see their own percentage per course
- Below-75% list for faculty (own courses) and admin (all courses)
- Automated tests run on every push with GitHub Actions

## Tech stack

Python, FastAPI, Pydantic, PostgreSQL, SQLAlchemy, Alembic, pytest, Docker, GitHub Actions

## Run it

1. Create a `.env` file with `DATABASE_URL`, `SECRET_KEY` and `POSTGRES_PASSWORD`.
2. Start everything: `docker compose up --build`
3. Create the first admin: `docker compose exec api python -m scripts.seed_admin`
4. Open `http://127.0.0.1:8000/docs` for the interactive API docs.

## Run the tests

Start a PostgreSQL database with a database named `attendance_test`, then run `python -m pytest -q`.
