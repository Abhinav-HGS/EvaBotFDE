from fastapi import Header


def get_current_employee_code(
    x_employee_code: str = Header(
        default="EMP-002",
        alias="X-Employee-Code",
        min_length=3,
        max_length=32,
        pattern=r"^[A-Za-z0-9_-]+$",
    ),
) -> str:
    """Week 1 synthetic auth stub. Replaced by SSO/JWT in Phase 2."""
    return x_employee_code