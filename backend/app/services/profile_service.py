from sqlalchemy.orm import Session

from app.core.exceptions import AppError
from app.models.employee import Employee
from app.repositories.employee_repo import EmployeeRepository


class ProfileService:
    def __init__(self, db: Session):
        self.repo = EmployeeRepository(db)

    def get_employee_profile(self, employee_code: str) -> Employee:
        employee = self.repo.get_by_code(employee_code)
        if not employee:
            raise AppError(
                code="EMPLOYEE_NOT_FOUND",
                message=f"Active employee '{employee_code}' not found.",
                status_code=404,
            )
        return employee