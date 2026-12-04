from pydantic import BaseModel, ConfigDict, EmailStr, Field


class FacultyCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    name: str = Field(min_length=1, max_length=120)
    department: str = Field(min_length=1, max_length=80)


class StudentCreate(FacultyCreate):
    roll_no: str = Field(min_length=1, max_length=30)


class CourseCreate(BaseModel):
    code: str = Field(min_length=1, max_length=20)
    name: str = Field(min_length=1, max_length=120)
    faculty_id: int


class EnrollmentCreate(BaseModel):
    student_id: int
    course_id: int


class FacultyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    department: str


class StudentOut(FacultyOut):
    roll_no: str


class CourseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    code: str
    name: str
    faculty_id: int


class EnrollmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    student_id: int
    course_id: int