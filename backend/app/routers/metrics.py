"""Authenticated, privacy-preserving dashboard metrics and filter options."""

from collections import defaultdict
from datetime import date, datetime, time, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user
from ..models import ServiceRecord, User
from ..schemas import CategoryMetric, DashboardSummary, ServiceRecordOut
from ..service_catalog import SERVICE_CATEGORIES

router = APIRouter(prefix="/api/metrics", tags=["metrics"])


class MetricFilters(BaseModel):
    start_date: date | None = None
    end_date: date | None = None
    service_type: str | None = None


class FilterOptions(BaseModel):
    categories: list[str]
    entry_categories: list[str]
    first_date: date | None
    last_date: date | None


class ServiceUsagePoint(BaseModel):
    date: date
    service_type: str
    total_units: int
    interactions: int


def get_filters(
    start_date: date | None = Query(default=None, description="Inclusive first day (YYYY-MM-DD)"),
    end_date: date | None = Query(default=None, description="Inclusive last day (YYYY-MM-DD)"),
    service_type: str | None = Query(default=None, max_length=80),
) -> MetricFilters:
    if start_date and end_date and start_date > end_date:
        raise HTTPException(status_code=422, detail="Start date must be on or before end date")
    return MetricFilters(start_date=start_date, end_date=end_date, service_type=service_type)


def filtered_records(db: Session, filters: MetricFilters) -> list[ServiceRecord]:
    stmt = select(ServiceRecord)
    if filters.start_date:
        beginning = datetime.combine(filters.start_date, time.min, tzinfo=timezone.utc)
        stmt = stmt.where(ServiceRecord.served_at >= beginning)
    if filters.end_date:
        end_exclusive = datetime.combine(filters.end_date + timedelta(days=1), time.min, tzinfo=timezone.utc)
        stmt = stmt.where(ServiceRecord.served_at < end_exclusive)
    if filters.service_type:
        stmt = stmt.where(ServiceRecord.service_type == filters.service_type)
    return list(db.scalars(stmt.order_by(desc(ServiceRecord.served_at), desc(ServiceRecord.id))).all())


@router.get("/filters", response_model=FilterOptions, summary="Available dashboard filters")
def filter_options(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    # Keep old/imported category values visible without exposing student identifiers.
    existing = set(db.scalars(select(ServiceRecord.service_type).distinct()).all())
    earliest, latest = db.execute(
        select(func.min(ServiceRecord.served_at), func.max(ServiceRecord.served_at))
    ).one()
    return FilterOptions(
        categories=sorted(set(SERVICE_CATEGORIES) | existing),
        entry_categories=list(SERVICE_CATEGORIES),
        first_date=earliest.date() if earliest else None,
        last_date=latest.date() if latest else None,
    )


@router.get("/summary", response_model=DashboardSummary, summary="Dashboard summary (supports filters)")
def summary(
    filters: MetricFilters = Depends(get_filters),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    records = filtered_records(db, filters)
    grouped: dict[str, dict[str, int]] = defaultdict(lambda: {"total_units": 0, "interactions": 0})
    for record in records:
        grouped[record.service_type]["total_units"] += record.units
        grouped[record.service_type]["interactions"] += 1

    return DashboardSummary(
        total_units=sum(r.units for r in records),
        total_interactions=len(records),
        unique_students=len({r.student_hash for r in records if r.student_hash}),
        categories=[
            CategoryMetric(service_type=name, **data)
            for name, data in sorted(grouped.items())
        ],
        recent_records=[ServiceRecordOut.model_validate(r) for r in records[:8]],
    )


@router.get(
    "/service-usage",
    response_model=list[ServiceUsagePoint],
    summary="Daily service usage by category (supports filters)",
)
def service_usage(
    filters: MetricFilters = Depends(get_filters),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    grouped: dict[tuple[date, str], dict[str, int]] = defaultdict(
        lambda: {"total_units": 0, "interactions": 0}
    )
    for record in filtered_records(db, filters):
        day = record.served_at.date()
        key = (day, record.service_type)
        grouped[key]["total_units"] += record.units
        grouped[key]["interactions"] += 1

    return [
        ServiceUsagePoint(date=day, service_type=category, **data)
        for (day, category), data in sorted(grouped.items())
    ]
