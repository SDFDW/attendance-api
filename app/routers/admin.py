from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import hash_password
from app.dependencies import require_roles
from app.models.academic import Course, Enrollment, Faculty, Student
from app.models.user import User
from app.schemas.admin import (
    CourseCreate,
    CourseOut,
    EnrollmentCreate,
    EnrollmentOut,
    FacultyCreate,
    FacultyOut,
    StudentCreate,
    StudentOut,
)

router = APIRouter(
    prefix="/admin",
    tags=["admin"],
    dependencies=[Depends(require_roles("admin"))],
)


def new_user(db: Session, email: str, password: str, role: str) -> User:
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(status.HTTP_409_CONFLICT, "Email already exists")
    user = User(
        email=email,
        hashed_password=hash_password(password),
        role=role,
        is_active=True,
    )
    db.add(user)
    db.flush()
    return user


@router.post("/faculty", response_model=FacultyOut, status_code=status.HTTP_201_CREATED)
def create_faculty(data: FacultyCreate, db: Session = Depends(get_db)):
    user = new_user(db, data.email, data.password, "faculty")
    faculty = Faculty(user_id=user.id, name=data.name, department=data.department)
    db.add(faculty)
    db.commit()
    db.refresh(faculty)
    return faculty


@router.get("/faculty", response_model=list[FacultyOut])
def list_faculty(limit: int = 50, offset: int = 0, db: Session = Depends(get_db)):
    return db.scalars(select(Faculty).order_by(Faculty.id).limit(limit).offset(offset)).all()


@router.post("/students", response_model=StudentOut, status_code=status.HTTP_201_CREATED)
def create_student(data: StudentCreate, db: Session = Depends(get_db)):
    if db.scalar(select(Student).where(Student.roll_no == data.roll_no)):
        raise HTTPException(status.HTTP_409_CONFLICT, "Roll number already exists")
    user = new_user(db, data.email, data.password, "student")
    student = Student(
        user_id=user.id,
        roll_no=data.roll_no,
        name=data.name,
        department=data.department,
    )
    db.add(student)
    db.commit()
    db.refresh(student)
    return student


@router.get("/students", response_model=list[StudentOut])
def list_students(limit: int = 50, offset: int = 0, db: Session = Depends(get_db)):
    return db.scalars(select(Student).order_by(Student.id).limit(limit).offset(offset)).all()


@router.post("/courses", response_model=CourseOut, status_code=status.HTTP_201_CREATED)
def create_course(data: CourseCreate, db: Session = Depends(get_db)):
    if not db.get(Faculty, data.faculty_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Faculty not found")
    if db.scalar(select(Course).where(Course.code == data.code)):
        raise HTTPException(status.HTTP_409_CONFLICT, "Course code already exists")
    course = Course(code=data.code, name=data.name, faculty_id=data.faculty_id)
    db.add(course)
    db.commit()
    db.refresh(course)
    return course


@router.get("/courses", response_model=list[CourseOut])
def list_courses(limit: int = 50, offset: int = 0, db: Session = Depends(get_db)):
    return db.scalars(select(Course).order_by(Course.id).limit(limit).offset(offset)).all()


@router.post("/enrollments", response_model=EnrollmentOut, status_code=status.HTTP_201_CREATED)
def create_enrollment(data: EnrollmentCreate, db: Session = Depends(get_db)):
    if not db.get(Student, data.student_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Student not found")
    if not db.get(Course, data.course_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Course not found")
    duplicate = db.scalar(
        select(Enrollment).where(
            Enrollment.student_id == data.student_id,
            Enrollment.course_id == data.course_id,
        )
    )
    if duplicate:
        raise HTTPException(status.HTTP_409_CONFLICT, "Student is already enrolled")
    enrollment = Enrollment(student_id=data.student_id, course_id=data.course_id)
    db.add(enrollment)
    db.commit()
    db.refresh(enrollment)
    return enrollment