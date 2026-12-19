"""Idempotent dev seed: inserts synthetic employees only if missing."""

from sqlalchemy import select

from app.core.database import SessionLocal
from app.models.employee import Employee

SEED_ACTOR = "seed_dev"

EMPLOYEES = [
    {
        "employee_code": "EMP-001",
        "full_name": "Asha Manager",
        "email": "asha.manager@evabot.local",
        "department": "Engineering",
        "role_title": "Engineering Manager",
        "policy_group": "manager",
        "manager_code": None,
    },
    {
        "employee_code": "EMP-002",
        "full_name": "Ravi Engineer",
        "email": "ravi.engineer@evabot.local",
        "department": "Engineering",
        "role_title": "Software Engineer",
        "policy_group": "standard",
        "manager_code": "EMP-001",
    },
]


def main() -> None:
    with SessionLocal() as db:
        for data in EMPLOYEES:
            data = dict(data)
            manager_code = data.pop("manager_code")
            exists = db.scalar(
                select(Employee).where(
                    Employee.employee_code == data["employee_code"],
                    Employee.deleted_at.is_(None),
                )
            )
            if exists:
                continue
            manager_id = None
            if manager_code:
                manager = db.scalar(
                    select(Employee).where(Employee.employee_code == manager_code)
                )
                manager_id = manager.id if manager else None
            db.add(
                Employee(
                    **data,
                    manager_id=manager_id,
                    created_by=SEED_ACTOR,
                    updated_by=SEED_ACTOR,
                )
            )
            db.flush()
        db.commit()
    print("Dev seed complete.")


if __name__ == "__main__":
    main()
