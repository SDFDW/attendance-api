from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel
from sqlalchemy import and_, func, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies import require_roles
from app.models.academic import Course, Enrollment, Faculty, Student
from app.models.attendance import AttendanceRecord, ClassSession
from app.models.user import User

router = APIRouter(prefix="/reports", tags=["reports"])

DEFAULT_THRESHOLD = 75


class CourseAttendance(BaseModel):
    course_id: int
    code: str
    name: str
    sessions_held: int
    sessions_present: int
    percentage: float | None


class LowAttendance(BaseModel):
    student_id: int
    roll_no: str
    student_name: str
    course_id: int
    course_code: str
    sessions_held: int
    sessions_present: int
    percentage: float


def held_subquery():
    return (
        select(ClassSession.course_id.label("course_id"), func.count(ClassSession.id).label("held"))
        .group_by(ClassSession.course_id)
        .subquery()
    )


def present_subquery():
    return (
        select(
            ClassSession.course_id.label("course_id"),
            AttendanceRecord.student_id.label("student_id"),
            func.count(AttendanceRecord.id).label("present"),
        )
        .select_from(ClassSession)
        .join(AttendanceRecord, AttendanceRecord.session_id == ClassSession.id)
        .where(AttendanceRecord.status == "present")
        .group_by(ClassSession.course_id, AttendanceRecord.student_id)
        .subquery()
    )


@router.get("/my-attendance", response_model=list[CourseAttendance])
def my_attendance(
    user: User = Depends(require_roles("student")), db: Session = Depends(get_db)
):
    student = db.scalar(select(Student).where(Student.user_id == user.id))
    if not student:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "No student profile for this account")
    held = held_subquery()
    present = present_subquery()
    rows = db.execute(
        select(
            Course.id,
            Course.code,
            Course.name,
            func.coalesce(held.c.held, 0),
            func.coalesce(present.c.present, 0),
        )
        .select_from(Enrollment)
        .join(Course, Course.id == Enrollment.course_id)
        .outerjoin(held, held.c.course_id == Course.id)
        .outerjoin(
            present,
            and_(present.c.course_id == Course.id, present.c.student_id == student.id),
        )
        .where(Enrollment.student_id == student.id)
        .order_by(Course.code)
    ).all()
    return [
        CourseAttendance(
            course_id=r[0],
            code=r[1],
            name=r[2],
            sessions_held=r[3],
            sessions_present=r[4],
            percentage=round(r[4] * 100 / r[3], 1) if r[3] else None,
        )
        for r in rows
    ]


@router.get("/below-threshold", response_model=list[LowAttendance])
def below_threshold(
    threshold: float = Query(DEFAULT_THRESHOLD, ge=0, le=100),
    user: User = Depends(require_roles("faculty", "admin")),
    db: Session = Depends(get_db),
):
    held = held_subquery()
    present = present_subquery()
    present_count = func.coalesce(present.c.present, 0)
    query = (
        select(
            Student.id,
            Student.roll_no,
            Student.name,
            Course.id,
            Course.code,
            held.c.held,
            present_count,
        )
        .select_from(Enrollment)
        .join(Student, Student.id == Enrollment.student_id)
        .join(Course, Course.id == Enrollment.course_id)
        .join(held, held.c.course_id == Course.id)
        .outerjoin(
            present,
            and_(present.c.course_id == Course.id, present.c.student_id == Student.id),
        )
        .where(present_count * 100.0 / held.c.held < threshold)
        .order_by(Course.code, Student.roll_no)
    )
    if user.role == "faculty":
        faculty = db.scalar(select(Faculty).where(Faculty.user_id == user.id))
        if not faculty:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "No faculty profile for this account")
        query = query.where(Course.faculty_id == faculty.id)
    rows = db.execute(query).all()
    return [
        LowAttendance(
            student_id=r[0],
            roll_no=r[1],
            student_name=r[2],
            course_id=r[3],
            course_code=r[4],
            sessions_held=r[5],
            sessions_present=r[6],
            percentage=round(r[6] * 100 / r[5], 1),
        )
        for r in rows
    ]
