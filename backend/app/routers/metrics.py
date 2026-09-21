from collections import defaultdict
from fastapi import APIRouter, Depends
from sqlalchemy import desc, select
from sqlalchemy.orm import Session
from ..database import get_db
from ..deps import get_current_user
from ..models import ServiceRecord, User
from ..schemas import CategoryMetric, DashboardSummary, ServiceRecordOut

router = APIRouter(prefix="/api/metrics", tags=["metrics"])


@router.get("/summary", response_model=DashboardSummary)
def summary(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    records = list(db.scalars(select(ServiceRecord).order_by(desc(ServiceRecord.served_at))).all())

    total_units = sum(r.units for r in records)
    unique_students = len({r.student_hash for r in records if r.student_hash})

    grouped: dict[str, dict[str, int]] = defaultdict(lambda: {"total_units": 0, "interactions": 0})
    for record in records:
        grouped[record.service_type]["total_units"] += record.units
        grouped[record.service_type]["interactions"] += 1

    categories = [
        CategoryMetric(service_type=name, total_units=data["total_units"], interactions=data["interactions"])
        for name, data in sorted(grouped.items())
    ]

    return DashboardSummary(
        total_units=total_units,
        total_interactions=len(records),
        unique_students=unique_students,
        categories=categories,
        recent_records=[ServiceRecordOut.model_validate(r) for r in records[:8]],
    )
