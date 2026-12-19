from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_employee_code
from app.core.database import get_db
from app.schemas.profile import EmployeeProfileResponse
from app.services.profile_service import ProfileService

router = APIRouter(tags=["Profile"])


@router.get("/me/profile", response_model=EmployeeProfileResponse)
def get_my_profile(
    employee_code: Annotated[str, Depends(get_current_employee_code)],
    db: Annotated[Session, Depends(get_db)],
) -> EmployeeProfileResponse:
    employee = ProfileService(db).get_employee_profile(employee_code)
    return EmployeeProfileResponse.model_validate(employee)
