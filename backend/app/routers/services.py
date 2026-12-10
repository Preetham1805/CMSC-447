import hashlib
import hmac
import os
from fastapi import APIRouter, Depends, Query, HTTPException, Response
from sqlalchemy import desc, select
from sqlalchemy.orm import Session
from ..database import get_db
from ..deps import get_current_user, require_roles
from ..models import ServiceRecord, User, AuditEvent, utcnow
from ..schemas import ServiceRecordCreate, ServiceRecordOut, ServiceRecordUpdate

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
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return list(db.scalars(select(ServiceRecord).order_by(desc(ServiceRecord.served_at), desc(ServiceRecord.id)).offset(offset).limit(limit)).all())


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


@router.put("/{record_id}", response_model=ServiceRecordOut)
def update_record(record_id: int, payload: ServiceRecordUpdate, db: Session = Depends(get_db), user: User = Depends(require_roles("admin", "staff"))):
    record = db.get(ServiceRecord, record_id)
    if not record:
        raise HTTPException(404, "Service record not found")
    record.service_type, record.units, record.served_at, record.source = payload.service_type, payload.units, payload.served_at, payload.source
    # Omitted reference preserves existing hash; explicitly null clears it.
    if "student_reference" in payload.model_fields_set:
        record.student_hash = hash_student_reference(payload.student_reference)
    record.updated_by, record.updated_at = user.id, utcnow()
    db.add(AuditEvent(actor_id=user.id, action="service.update", target_id=record.id))
    db.commit(); db.refresh(record)
    return record


@router.delete("/{record_id}", status_code=204)
def delete_record(record_id: int, db: Session = Depends(get_db), user: User = Depends(require_roles("admin"))):
    record = db.get(ServiceRecord, record_id)
    if not record:
        raise HTTPException(404, "Service record not found")
    db.add(AuditEvent(actor_id=user.id, action="service.delete", target_id=record.id))
    db.delete(record); db.commit()
    return Response(status_code=204)
