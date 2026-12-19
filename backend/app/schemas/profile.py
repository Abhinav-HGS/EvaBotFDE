import uuid

from pydantic import BaseModel, ConfigDict


class EmployeeProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    employee_code: str
    full_name: str
    email: str
    department: str
    role_title: str
    policy_group: str
    manager_id: uuid.UUID | None = None
    is_active: bool