from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.employee import Employee


class EmployeeRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_code(self, employee_code: str) -> Employee | None:
        stmt = select(Employee).where(
            Employee.employee_code == employee_code,
            Employee.deleted_at.is_(None),
            Employee.is_active.is_(True),
        )
        return self.db.scalar(stmt)