from fastapi import APIRouter, HTTPException, status

from ..schemas.auth import (
    RegisterRequest,
    LoginRequest,
    TokenResponse
)

from ...services.auth_service import (
    register_user,
    authenticate_user
)


from ...security.jwt_handler import create_access_token
from ..dependencies.auth import get_current_user
from fastapi import Depends
from fastapi.security import OAuth2PasswordRequestForm

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED
)
def register(data: RegisterRequest):
    try:
        user = register_user(
            email=str(data.email),
            password=data.password
        )

        token = create_access_token(user.user_id)

        return TokenResponse(access_token=token)

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )


@router.post(
    "/login",
    response_model=TokenResponse
)
def login(data: LoginRequest):
    user = authenticate_user(
        email=str(data.email),
        password=data.password
    )

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    token = create_access_token(user.user_id)

    return TokenResponse(access_token=token)


@router.get("/me")
def get_me(
    current_user = Depends(get_current_user)
):
    return {
        "user_id": current_user.user_id,
        "email": current_user.email
    }

@router.post(
    "/token",
    response_model=TokenResponse
)
def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends()
):
    user = authenticate_user(
        email=form_data.username,
        password=form_data.password
    )

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    token = create_access_token(user.user_id)

    return TokenResponse(access_token=token)