from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies import require_roles
from app.models.academic import Course, Enrollment, Faculty
from app.models.attendance import AttendanceRecord, ClassSession
from app.models.user import User
from app.schemas.attendance import MarkRequest, RecordOut, SessionCreate, SessionOut

router = APIRouter(prefix="/attendance", tags=["attendance"])


def current_faculty(
    user: User = Depends(require_roles("faculty")), db: Session = Depends(get_db)
) -> Faculty:
    faculty = db.scalar(select(Faculty).where(Faculty.user_id == user.id))
    if not faculty:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "No faculty profile for this account")
    return faculty


def own_session(db: Session, faculty: Faculty, session_id: int) -> ClassSession:
    session = db.get(ClassSession, session_id)
    if not session:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Session not found")
    course = db.get(Course, session.course_id)
    if course.faculty_id != faculty.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "You do not teach this course")
    return session


@router.post("/sessions", response_model=SessionOut, status_code=status.HTTP_201_CREATED)
def create_session(
    data: SessionCreate,
    faculty: Faculty = Depends(current_faculty),
    db: Session = Depends(get_db),
):
    course = db.get(Course, data.course_id)
    if not course:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Course not found")
    if course.faculty_id != faculty.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "You do not teach this course")
    duplicate = db.scalar(
        select(ClassSession).where(
            ClassSession.course_id == data.course_id,
            ClassSession.session_date == data.session_date,
        )
    )
    if duplicate:
        raise HTTPException(status.HTTP_409_CONFLICT, "A session already exists for this date")
    session = ClassSession(
        course_id=data.course_id, session_date=data.session_date, marked_by=faculty.id
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


@router.post("/sessions/{session_id}/mark", response_model=list[RecordOut])
def mark_attendance(
    session_id: int,
    data: MarkRequest,
    faculty: Faculty = Depends(current_faculty),
    db: Session = Depends(get_db),
):
    session = own_session(db, faculty, session_id)
    ids = [item.student_id for item in data.records]
    if len(ids) != len(set(ids)):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "A student appears more than once")
    enrolled = set(
        db.scalars(
            select(Enrollment.student_id).where(
                Enrollment.course_id == session.course_id,
                Enrollment.student_id.in_(ids),
            )
        ).all()
    )
    missing = sorted(set(ids) - enrolled)
    if missing:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            f"Students not enrolled in this course: {missing}",
        )
    existing = {
        r.student_id: r
        for r in db.scalars(
            select(AttendanceRecord).where(AttendanceRecord.session_id == session_id)
        ).all()
    }
    for item in data.records:
        record = existing.get(item.student_id)
        if record:
            record.status = item.status
        else:
            db.add(
                AttendanceRecord(
                    session_id=session_id, student_id=item.student_id, status=item.status
                )
            )
    db.commit()
    return db.scalars(
        select(AttendanceRecord)
        .where(AttendanceRecord.session_id == session_id)
        .order_by(AttendanceRecord.student_id)
    ).all()
