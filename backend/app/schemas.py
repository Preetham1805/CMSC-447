from datetime import datetime, timezone
from pydantic import BaseModel, ConfigDict, Field, field_validator, field_serializer
from typing import Literal

from .service_catalog import SERVICE_CATEGORIES


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: str
    full_name: str
    role: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class ServiceRecordCreate(BaseModel):
    service_type: str = Field(min_length=2, max_length=80)
    units: int = Field(default=1, ge=1, le=10000)
    served_at: datetime
    student_reference: str | None = Field(default=None, max_length=200)
    source: str = Field(default="manual", min_length=2, max_length=40)

    @field_validator("service_type")
    @classmethod
    def approved_category(cls, value: str) -> str:
        value = value.strip()
        if value not in SERVICE_CATEGORIES:
            raise ValueError("Choose a service type from the approved categories")
        return value

    @field_validator("source")
    @classmethod
    def nonempty_source(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Source cannot be empty")
        return value

    @field_validator("served_at")
    @classmethod
    def normalize_utc(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            # Date/time-local input from the frontend has no timezone. Treat it as UTC
            # only for API clients that omitted an offset; UI sends an ISO UTC value.
            return value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)


class ServiceRecordUpdate(ServiceRecordCreate):
    pass


class ServiceRecordOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    service_type: str
    units: int
    served_at: datetime
    source: str
    created_by: int
    created_at: datetime

    @field_serializer("served_at", "created_at")
    def utc_output(self, value):
        return (value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)).isoformat()


class AdminUserOut(UserOut):
    is_active: bool


class UserUpdate(BaseModel):
    role: Literal["admin", "staff", "viewer"]
    is_active: bool


class UserCreate(UserUpdate):
    model_config = ConfigDict(str_strip_whitespace=True)
    email: str = Field(min_length=5, max_length=255, pattern=r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
    full_name: str = Field(min_length=2, max_length=120)
    password: str = Field(min_length=10, max_length=72)

    @field_validator("password")
    @classmethod
    def password_bytes(cls, value):
        if len(value.encode()) > 72:
            raise ValueError("Password must be at most 72 UTF-8 bytes")
        return value


class CategoryMetric(BaseModel):
    service_type: str
    total_units: int
    interactions: int


class DashboardSummary(BaseModel):
    total_units: int
    total_interactions: int
    unique_students: int
    categories: list[CategoryMetric]
    recent_records: list[ServiceRecordOut]


class StoryCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    title: str = Field(min_length=3, max_length=140)
    theme: str = Field(min_length=2, max_length=80)
    narrative: str = Field(min_length=10, max_length=4000)


class StoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    theme: str
    narrative: str
    approved: bool
    rejected: bool = False
    synthetic: bool = False
    reviewed_by: int | None = None
    reviewed_at: datetime | None = None
    created_by: int
    created_at: datetime
