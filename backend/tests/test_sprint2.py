"""Sprint 2 regression and integration tests. Run: pytest -q."""

from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, sessionmaker

from app.database import Base, get_db
from app.deps import get_current_user
from app.main import app
from app.models import ServiceRecord, User


@pytest.fixture
def environment(tmp_path, monkeypatch):
    monkeypatch.setenv("SEED_DEMO_DATA", "false")
    engine = create_engine(
        f"sqlite:///{tmp_path / 'sprint2-test.db'}", connect_args={"check_same_thread": False}
    )
    @event.listens_for(engine, "connect")
    def foreign_keys(dbapi_connection, _connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, expire_on_commit=False)
    with factory() as db:
        admin = User(email="admin@example.test", full_name="Admin", role="admin", password_hash="demo")
        staff = User(email="staff@example.test", full_name="Staff", role="staff", password_hash="demo")
        viewer = User(email="viewer@example.test", full_name="Viewer", role="viewer", password_hash="demo")
        db.add_all([admin, staff, viewer]); db.commit()
        ids = {"admin": admin.id, "staff": staff.id, "viewer": viewer.id}

    chosen_role = {"role": "staff"}
    def override_db():
        with factory() as db:
            yield db
    def override_user():
        with factory() as db:
            return db.get(User, ids[chosen_role["role"]])

    app.dependency_overrides[get_db] = override_db
    app.dependency_overrides[get_current_user] = override_user
    # No TestClient context manager: lifespan creates demo data in the default DB.
    client = TestClient(app)
    yield client, factory, chosen_role, ids
    client.close()
    app.dependency_overrides.clear()
    engine.dispose()


def create_record(client, **overrides):
    payload = {
        "service_type": "Food Support", "units": 2,
        "served_at": "2026-10-10T12:00:00Z", "student_reference": "TEST-STUDENT-1",
        "source": "manual",
    }
    payload.update(overrides)
    return client.post("/api/services", json=payload)


def test_service_usage_and_filters(environment):
    client, _, _, _ = environment
    assert create_record(client).status_code == 201
    assert create_record(client, service_type="Housing Support", units=3,
                         served_at="2026-10-11T08:00:00Z").status_code == 201
    assert create_record(client, units=4, served_at="2026-10-12T11:00:00Z").status_code == 201

    response = client.get("/api/metrics/summary")
    assert response.status_code == 200
    assert response.json()["total_interactions"] == 3
    assert response.json()["total_units"] == 9
    assert response.json()["unique_students"] == 1
    assert all("student_hash" not in record for record in response.json()["recent_records"])

    filtered = client.get("/api/metrics/summary", params={
        "start_date": "2026-10-10", "end_date": "2026-10-11", "service_type": "Food Support"
    })
    assert filtered.status_code == 200
    assert filtered.json()["total_interactions"] == 1
    assert filtered.json()["total_units"] == 2

    usage = client.get("/api/metrics/service-usage")
    assert usage.status_code == 200
    assert len(usage.json()) == 3
    assert sum(row["total_units"] for row in usage.json()) == 9

    options = client.get("/api/metrics/filters")
    assert options.status_code == 200
    assert "Food Support" in options.json()["categories"]
    assert options.json()["first_date"] == "2026-10-10"
    assert options.json()["last_date"] == "2026-10-12"


def test_no_matching_data_and_invalid_filters(environment):
    client, _, _, _ = environment
    assert create_record(client).status_code == 201
    result = client.get("/api/metrics/summary", params={"service_type": "Transportation"})
    assert result.status_code == 200
    assert result.json()["total_units"] == 0
    assert result.json()["categories"] == []
    assert result.json()["recent_records"] == []
    assert client.get("/api/metrics/service-usage", params={"start_date": "2026-11-01"}).json() == []
    assert client.get("/api/metrics/summary", params={
        "start_date": "2026-10-12", "end_date": "2026-10-10"
    }).status_code == 422
    assert client.get("/api/metrics/summary", params={"start_date": "invalid"}).status_code == 422


def test_input_validation_and_role_restriction(environment):
    client, factory, role, _ = environment
    assert create_record(client, units=0).status_code == 422
    assert create_record(client, units=10001).status_code == 422
    assert create_record(client, service_type="Unknown Category").status_code == 422
    assert create_record(client, service_type="   ").status_code == 422
    assert create_record(client, source="  ").status_code == 422
    role["role"] = "viewer"
    assert create_record(client).status_code == 403
    assert client.get("/api/metrics/summary").status_code == 200
    assert client.get("/api/metrics/service-usage").status_code == 200


def test_database_constraints_foreign_keys_and_updates(environment):
    client, factory, _, ids = environment
    created = create_record(client)
    assert created.status_code == 201
    with factory() as db:
        record = db.get(ServiceRecord, created.json()["id"])
        assert len(record.student_hash) == 64
        assert record.student_hash != "TEST-STUDENT-1"
        record.units = 5
        db.commit()
        assert db.get(ServiceRecord, record.id).units == 5

    with factory() as db:
        with pytest.raises(IntegrityError):
            db.add(ServiceRecord(service_type="Food Support", units=0,
                                 served_at=datetime.now(timezone.utc), created_by=ids["staff"]))
            db.commit()
        db.rollback()
        with pytest.raises(IntegrityError):
            db.add(ServiceRecord(service_type="Food Support", units=1,
                                 served_at=datetime.now(timezone.utc), created_by=99999))
            db.commit()
        db.rollback()
