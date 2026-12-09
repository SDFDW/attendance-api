![Tests](https://github.com/SDFDW/attendance-api/actions/workflows/ci.yml/badge.svg)

# Attendance API

A backend API for tracking college attendance. Colleges often track attendance on paper or in spreadsheets, so students learn their percentage too late. This API lets faculty mark attendance per class session, lets students see their percentage per course, and gives faculty and admin a list of students below the 75% rule.

## Features

- JWT login with three roles: **admin**, **faculty** and **student**
- Admin manages faculty, students, courses and enrollments
- Faculty create class sessions and mark attendance for **their own courses only**
- Students see their own attendance percentage per course
- Faculty (own courses) and admin (all courses) get a list of students below 75%
- Passwords are stored as bcrypt hashes; secrets are read from environment variables
- 13 automated tests, run on every push with GitHub Actions

## Tech stack

Python, FastAPI, Pydantic, PostgreSQL, SQLAlchemy, Alembic, pytest, Docker, Docker Compose, GitHub Actions, AWS EC2

## API overview

Interactive docs are served at `/docs` (Swagger).

| Method and path | Who can use it | What it does |
|---|---|---|
| `GET /health` | Anyone | Health check |
| `POST /auth/login` | Anyone | Log in and receive a JWT |
| `GET /auth/me` | Logged-in users | Show the current user and role |
| `POST` / `GET /admin/faculty` | Admin | Create and list faculty |
| `POST` / `GET /admin/students` | Admin | Create and list students |
| `POST` / `GET /admin/courses` | Admin | Create and list courses |
| `POST /admin/enrollments` | Admin | Enroll a student in a course |
| `POST /attendance/sessions` | Faculty (own course) | Create a class session |
| `POST /attendance/sessions/{id}/mark` | Faculty (own course) | Mark attendance for enrolled students |
| `GET /reports/my-attendance` | Student | Own percentage per course |
| `GET /reports/below-threshold` | Faculty, admin | Students below the threshold (default 75%) |

Business rules enforced by the API:

- A faculty member can only create sessions and mark attendance for courses they teach
- Only students enrolled in the course can be marked
- One session per course per date; marking a session again updates the records
- A student, course or email cannot be created twice
- Exactly 75% is **not** flagged; only strictly below the threshold is

## Project structure

```
app/
  core/          settings, database session, password and token helpers
  models/        SQLAlchemy tables
  schemas/       Pydantic request and response shapes
  routers/       auth, admin, attendance, reports
  dependencies.py   current-user and role checks
  main.py
alembic/         database migrations
scripts/         seed_admin.py (creates the first admin)
tests/           pytest tests
.github/workflows/ci.yml   runs the tests on every push
Dockerfile
docker-compose.yml
```

## Configuration

Create a `.env` file in the project root (it is ignored by Git). Never commit it.

| Variable | Purpose |
|---|---|
| `DATABASE_URL` | Database connection, used when running outside Docker |
| `SECRET_KEY` | Signs login tokens |
| `POSTGRES_PASSWORD` | Password for the database container |
| `ADMIN_PASSWORD` | Password for the first admin (at least 12 characters) |

Generate random values with:

```
python -c "import secrets; print(secrets.token_hex(32))"
```

## Run with Docker

1. Create `.env` as described above.
2. Start the app and database: `docker compose up --build -d`
3. Create the first admin (default email `admin@college.edu`): `docker compose exec api python -m scripts.seed_admin`
4. Open `http://127.0.0.1:8000/docs`

Database tables are created automatically on start with Alembic migrations.

## Run the tests

The tests use a separate PostgreSQL database named `attendance_test`. Start PostgreSQL, create that database, install the packages and run:

```
pip install -r requirements.txt
python -m pytest -q
```

The tests cover login and roles, attendance marking, ownership and duplicate rules, and the percentage maths (including exactly 75%).

## Deployment

The API has been deployed on an AWS EC2 instance (Ubuntu, t3.micro) with Docker Compose.

- Secrets live in a server-only `.env` file
- The database port is not exposed
- Security group rules limit access to known IP addresses
- Migrations run automatically when the API container starts

## Limitations and next steps

- No HTTPS yet (needs a domain and a reverse proxy such as Caddy)
- No timetable endpoints, and no update or delete endpoints for admin records
- No endpoint for admin password resets (done manually with a script)
- No database backups or automated deployment
