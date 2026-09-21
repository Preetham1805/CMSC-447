import hashlib
import hmac
import os
from fastapi import APIRouter, Depends, Query
from sqlalchemy import desc, select
from sqlalchemy.orm import Session
from ..database import get_db
from ..deps import get_current_user, require_roles
from ..models import ServiceRecord, User
from ..schemas import ServiceRecordCreate, ServiceRecordOut

router = APIRouter(prefix="/api/services", tags=["services"])
STUDENT_HASH_SECRET = os.getenv("STUDENT_HASH_SECRET", "dev-student-hash-secret").encode()


def hash_student_reference(reference: str | None) -> str | None:
    if not reference or not reference.strip():
        return None
    normalized = reference.strip().lower().encode()
    return hmac.new(STUDENT_HASH_SECRET, normalized, hashlib.sha256).hexdigest()


@router.get("", response_model=list[ServiceRecordOut])
def list_records(
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return list(db.scalars(select(ServiceRecord).order_by(desc(ServiceRecord.served_at)).limit(limit)).all())


@router.post("", response_model=ServiceRecordOut, status_code=201)
def create_record(
    payload: ServiceRecordCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "staff")),
):
    record = ServiceRecord(
        service_type=payload.service_type.strip(),
        units=payload.units,
        served_at=payload.served_at,
        student_hash=hash_student_reference(payload.student_reference),
        source=payload.source.strip(),
        created_by=current_user.id,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record
