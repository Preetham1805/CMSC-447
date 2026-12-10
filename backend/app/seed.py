from datetime import datetime, timedelta, timezone
from sqlalchemy import select
from sqlalchemy.orm import Session
from .auth import hash_password
from .models import ServiceRecord, Story, User
from .routers.services import hash_student_reference


def seed_demo_data(db: Session) -> None:
    if db.scalar(select(User).limit(1)):
        return

    admin = User(
        email="admin@umbc.edu",
        full_name="Dashboard Admin",
        password_hash=hash_password("Admin123!"),
        role="admin",
    )
    staff = User(
        email="staff@umbc.edu",
        full_name="Retriever Essentials Staff",
        password_hash=hash_password("Staff123!"),
        role="staff",
    )
    viewer = User(
        email="viewer@umbc.edu",
        full_name="Campus Partner",
        password_hash=hash_password("Viewer123!"),
        role="viewer",
    )
    db.add_all([admin, staff, viewer])
    db.flush()

    now = datetime.now(timezone.utc)
    samples = [
        ("Food Support", 1, 0, "student-a"),
        ("Food Support", 2, 1, "student-b"),
        ("Housing Support", 1, 2, "student-c"),
        ("Emergency Aid", 1, 4, "student-a"),
        ("Food Support", 1, 6, "student-d"),
        ("Transportation", 3, 7, "student-e"),
        ("Housing Support", 1, 9, "student-f"),
        ("Food Support", 2, 12, "student-g"),
    ]
    for service_type, units, days_ago, student in samples:
        db.add(
            ServiceRecord(
                service_type=service_type,
                units=units,
                served_at=now - timedelta(days=days_ago),
                student_hash=hash_student_reference(student),
                source="demo-seed",
                created_by=staff.id,
            )
        )

    db.add(
        Story(
            title="A small intervention with a big academic impact",
            theme="Food Security",
            narrative=(
                "An anonymized student shared that reliable access to groceries reduced the time they spent "
                "searching for food resources and helped them stay focused on classes."
            ),
            approved=True,
            synthetic=True,
            created_by=admin.id,
        )
    )
    db.commit()
