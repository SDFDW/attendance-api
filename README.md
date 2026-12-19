# CampusTrack – Attendance Management API

A backend REST API built with **Python and FastAPI** to simplify college attendance management. It enables administrators to manage students, faculty, courses and enrollments, while faculty can record attendance and students can track their attendance percentage course-wise.

The system also identifies students whose attendance falls below the mandatory **75% threshold**.

## Key Features

- **JWT Authentication:** Secure login with role-based access for admin, faculty and students.
- **Admin Management:** Create and manage faculty, students, courses and student enrollments.
- **Attendance Management:** Faculty can create class sessions and mark attendance for their assigned courses.
- **Course Ownership:** Faculty can only manage attendance for courses they teach.
- **Student Reports:** Students can view their own attendance percentage for each enrolled course.
- **Low Attendance Reports:** Faculty can view students below 75% in their courses, while administrators can view reports across all courses.
- **Secure Password Storage:** Passwords are stored as bcrypt hashes.
- **Environment-based Configuration:** Sensitive credentials and application secrets are loaded through environment variables.
- **Automated Testing:** 13 automated tests using pytest.
- **Continuous Integration:** GitHub Actions runs automated tests on every push.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend Framework | FastAPI |
| Data Validation | Pydantic |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Database Migrations | Alembic |
| Authentication | JWT |
| Password Hashing | bcrypt |
| Testing | pytest |
| Containerization | Docker, Docker Compose |
| CI/CD | GitHub Actions |
| Cloud Deployment | AWS EC2 |
| Container Registry | Amazon ECR |

## System Architecture

The application follows a containerized backend architecture.

```text
       Developer
           |
           v
       GitHub
           |
           v
      Docker Image
           |
           v
       Amazon ECR
           |
           v
        AWS EC2
           |
           v
     Docker Compose
           |
      +----+----+
      |         |
      v         v
   FastAPI   PostgreSQL
      |
      v
   REST API
      |
      v
 Swagger UI (/docs)
```

## API Documentation

Interactive API documentation is available through FastAPI Swagger UI.

**Swagger URL:**

`http://YOUR_EC2_PUBLIC_IP:8000/docs`

Replace `YOUR_EC2_PUBLIC_IP` with the current public IP of the EC2 instance.

### API Endpoints

| Method | Endpoint | Access | Description |
|---|---|---|---|
| GET | `/health` | Public | Check API health |
| POST | `/auth/login` | Public | Authenticate and receive JWT |
| GET | `/auth/me` | Authenticated | Get current user details |
| POST | `/admin/faculty` | Admin | Create faculty |
| GET | `/admin/faculty` | Admin | List faculty |
| POST | `/admin/students` | Admin | Create student |
| GET | `/admin/students` | Admin | List students |
| POST | `/admin/courses` | Admin | Create course |
| GET | `/admin/courses` | Admin | List courses |
| POST | `/admin/enrollments` | Admin | Enroll students in courses |
| POST | `/attendance/sessions` | Faculty | Create class session |
| POST | `/attendance/sessions/{id}/mark` | Faculty | Mark attendance |
| GET | `/reports/my-attendance` | Student | View personal attendance |
| GET | `/reports/below-threshold` | Faculty, Admin | View students below attendance threshold |

## User Roles and Permissions

### 1. Administrator
- Create and manage faculty accounts.
- Create and manage student accounts.
- Create and manage courses.
- Enroll students in courses.
- View low-attendance reports across all courses.

### 2. Faculty
- Create class sessions for assigned courses.
- Mark attendance for enrolled students.
- View students below the 75% attendance threshold in their own courses.

### 3. Student
- Log in securely.
- View personal attendance percentage.
- Check attendance course-wise.

## Business Rules

The API enforces the following rules:

1. Faculty members can only create sessions for their assigned courses.
2. Faculty members can only mark attendance for their own courses.
3. Only students enrolled in a course can be marked for attendance.
4. Only one session per course per date is allowed.
5. Updating attendance for an existing session updates its records.
6. Duplicate students, courses and email addresses are not allowed.
7. Students with exactly 75% attendance are not flagged.
8. Only students with attendance strictly below the configured threshold are included in low-attendance reports.

## Project Structure

```text
attendance-api/
│
├── app/
│   ├── core/
│   │   ├── settings.py
│   │   ├── database.py
│   │   ├── security.py
│   │   └── ...
│   │
│   ├── models/
│   ├── schemas/
│   ├── routers/
│   │   ├── auth.py
│   │   ├── admin.py
│   │   ├── attendance.py
│   │   └── reports.py
│   │
│   ├── dependencies.py
│   └── main.py
│
├── alembic/
├── scripts/
│   └── seed_admin.py
│
├── tests/
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .dockerignore
├── .gitignore
└── README.md
```

## Local Setup and Installation

### Prerequisites

Install the following:

- Python 3.11 or later (use a version compatible with the project dependencies).
- Docker Desktop
- Git
- PostgreSQL (only if running tests outside Docker)

### 1. Clone the repository

```bash
git clone https://github.com/SDFDW/attendance-api.git

cd attendance-api
```

### 2. Configure environment variables

Create a `.env` file in the project root.

```env
DATABASE_URL=postgresql+psycopg://attendance:YOUR_DB_PASSWORD@db:5432/attendance

SECRET_KEY=YOUR_RANDOM_SECRET_KEY

POSTGRES_USER=attendance
POSTGRES_PASSWORD=YOUR_DB_PASSWORD
POSTGRES_DB=attendance

ADMIN_PASSWORD=YOUR_ADMIN_PASSWORD
```

Generate a secure secret key using Python:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

**Important:** Never upload your actual `.env` file, database passwords, JWT secrets or administrator credentials to GitHub.

### 3. Start the application

Build and start the API and PostgreSQL containers:

```bash
docker compose up --build -d
```

### 4. Create the first administrator

```bash
docker compose exec api python -m scripts.seed_admin
```

Default administrator email:

```text
admin@college.edu
```

Use the administrator password configured in your `.env` file.

### 5. Access Swagger documentation

Open:

```text
http://127.0.0.1:8000/docs
```

You can explore endpoints, authenticate and test API requests through Swagger UI.

## Running Automated Tests

The project includes 13 automated tests covering authentication, authorization, attendance management and business rules.

The tests use a separate PostgreSQL database named `attendance_test`.

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the test suite:

```bash
python -m pytest -q
```

## Continuous Integration

GitHub Actions is configured to run automated tests whenever code is pushed to the repository.

Workflow location:

```text
.github/workflows/ci.yml
```

This helps identify errors before changes are merged into the project.

## AWS Deployment

The application is deployed on **Amazon EC2** using Docker Compose.

### Deployment Details

| Component | Configuration |
|---|---|
| Cloud Provider | AWS |
| Compute Service | Amazon EC2 |
| Instance Type | t3.micro |
| Operating System | Amazon Linux 2023 |
| Container Registry | Amazon ECR |
| Containerization | Docker |
| Orchestration | Docker Compose |
| Backend | FastAPI |
| Database | PostgreSQL |
| Application Port | 8000 |
| AWS Region | ap-southeast-2 |

### Deployment Process

1. Build the Docker image locally.
2. Create and configure an Amazon ECR repository.
3. Authenticate Docker with Amazon ECR.
4. Push the application image to ECR.
5. Launch an EC2 instance.
6. Configure the EC2 IAM role for ECR image access.
7. Install and configure Docker on EC2.
8. Pull the application image from ECR.
9. Configure environment variables on the EC2 instance.
10. Start the API and database using Docker Compose.
11. Verify the deployed API using Swagger documentation.

### Deployment Security

- Application secrets are stored in a server-side `.env` file.
- The PostgreSQL database port is not publicly exposed.
- EC2 uses an IAM role for accessing Amazon ECR.
- SSH access should be restricted to trusted IP addresses.
- Production deployment should use HTTPS through a reverse proxy or load balancer.

## Screenshots

Screenshots of the following can be added here:

- Swagger API documentation.
- Successful administrator login.
- JWT authentication.
- Student attendance report.
- Faculty attendance marking.
- Below-75% attendance report.
- AWS EC2 deployment.
- GitHub Actions test results.

## Future Improvements

- Frontend dashboard for administrators, faculty and students.
- Email notifications for students below 75% attendance.
- Attendance analytics and graphical reports.
- Export attendance reports to Excel and PDF.
- HTTPS configuration with a custom domain.
- Improved deployment automation.

## Author

**Aditya Jadhav**

GitHub: https://github.com/SDFDW

---

**Project:** CampusTrack – Attendance Management API

**Built with:** Python, FastAPI, PostgreSQL, Docker and AWS EC2.
