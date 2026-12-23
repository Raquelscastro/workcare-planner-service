from fastapi import APIRouter, Depends, HTTPException, status

from app.auth.schema import LoginRequest, TokenResponse
from app.auth.service import InvalidCredentialsError, login
from app.database import get_db

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse)
def login_route(data: LoginRequest, conn=Depends(get_db)):
    try:
        token = login(conn, data.email, data.password)
    except InvalidCredentialsError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    return TokenResponse(access_token=token)