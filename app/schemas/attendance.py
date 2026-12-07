from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class SessionCreate(BaseModel):
    course_id: int
    session_date: date


class SessionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    course_id: int
    session_date: date
    marked_by: int


class MarkItem(BaseModel):
    student_id: int
    status: Literal["present", "absent"]


class MarkRequest(BaseModel):
    records: list[MarkItem] = Field(min_length=1)


class RecordOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    student_id: int
    status: str
