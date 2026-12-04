
from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from app.schemas.auth import (
    UserResponse,
    UpdateRoleRequest,
    UpdateStatusRequest
)

from app.services.auth_service import (
    get_all_users,
    get_user_by_id,
    public_user,
    update_user_role,
    update_user_status
)

from app.core.dependencies import (
    require_admin
)


router = APIRouter(
    dependencies=[
        Depends(require_admin)
    ]
)


@router.get(
    "",
    response_model=list[UserResponse]
)
def list_users_api():

    return get_all_users()


@router.get(
    "/{user_id}",
    response_model=UserResponse
)
def get_user_api(user_id: str):

    user = get_user_by_id(user_id)

    if user is None:

        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return public_user(user)


@router.patch(
    "/{user_id}/role",
    response_model=UserResponse
)
def update_role_api(
    user_id: str,
    request: UpdateRoleRequest,
    current_admin=Depends(require_admin)
):

    if user_id == current_admin["id"]:

        raise HTTPException(
            status_code=400,
            detail="You cannot change your own role"
        )

    user = update_user_role(
        user_id=user_id,
        role=request.role
    )

    if user is None:

        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return user


@router.patch(
    "/{user_id}/status",
    response_model=UserResponse
)
def update_status_api(
    user_id: str,
    request: UpdateStatusRequest,
    current_admin=Depends(require_admin)
):

    if user_id == current_admin["id"]:

        raise HTTPException(
            status_code=400,
            detail="You cannot disable your own account"
        )

    user = update_user_status(
        user_id=user_id,
        is_active=request.is_active
    )

    if user is None:

        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return user
