from app.employees.repository import EmployeesRepository
from app.security import create_access_token, verify_password


class InvalidCredentialsError(Exception):
    pass


def login(conn, email: str, password: str) -> str:
    employee = EmployeesRepository(conn).get_by_email(email)
    if employee is None or not employee["is_active"]:
        raise InvalidCredentialsError
    if not verify_password(password, employee["password_hash"]):
        raise InvalidCredentialsError
    return create_access_token(employee["id"])