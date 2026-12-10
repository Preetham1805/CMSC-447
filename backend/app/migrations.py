"""Add Sprint 3 fields to an existing SQLite database without dropping records."""
from sqlalchemy import inspect


def migrate(engine):
    if engine.dialect.name != 'sqlite':
        return
    additions = {
        'service_records': {'updated_by': 'INTEGER REFERENCES users(id)', 'updated_at': 'DATETIME'},
        'stories': {'rejected': 'BOOLEAN NOT NULL DEFAULT 0', 'reviewed_by': 'INTEGER REFERENCES users(id)', 'reviewed_at': 'DATETIME', 'synthetic': 'BOOLEAN NOT NULL DEFAULT 0'},
    }
    with engine.begin() as conn:
        for table, fields in additions.items():
            existing = {c['name'] for c in inspect(conn).get_columns(table)}
            for field, ddl in fields.items():
                if field not in existing:
                    conn.exec_driver_sql(f'ALTER TABLE {table} ADD COLUMN {field} {ddl}')
