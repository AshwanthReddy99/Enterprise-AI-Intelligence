
from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from app.schemas.auth import (
    RegisterRequest,
    LoginRequest,
    UserResponse,
    TokenResponse
)

from app.services.auth_service import (
    create_user,
    authenticate_user
)

from app.core.security import (
    create_access_token,
    ACCESS_TOKEN_EXPIRE_MINUTES
)

from app.core.dependencies import (
    get_current_user
)


router = APIRouter()


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=201
)
def register_api(
    request: RegisterRequest
):

    try:

        return create_user(
            full_name=request.full_name,
            email=request.email,
            password=request.password,
            role="employee"
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.post(
    "/login",
    response_model=TokenResponse
)
def login_api(
    request: LoginRequest
):

    user = authenticate_user(
        email=request.email,
        password=request.password
    )

    if user is None:

        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
            headers={
                "WWW-Authenticate": "Bearer"
            }
        )

    access_token = create_access_token(
        user["id"]
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": (
            ACCESS_TOKEN_EXPIRE_MINUTES * 60
        ),
        "user": user
    }


@router.get(
    "/me",
    response_model=UserResponse
)
def current_user_api(
    current_user=Depends(
        get_current_user
    )
):

    return current_user
