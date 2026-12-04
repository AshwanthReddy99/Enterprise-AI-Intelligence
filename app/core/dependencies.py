
import jwt

from fastapi import (
    Depends,
    HTTPException,
    Request,
    status
)

from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials
)

from app.core.security import (
    decode_access_token
)

from app.services.auth_service import (
    get_user_by_id,
    public_user
)


bearer_scheme = HTTPBearer(
    auto_error=False
)


def unauthorized_exception():

    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired access token",
        headers={
            "WWW-Authenticate": "Bearer"
        }
    )


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = (
        Depends(bearer_scheme)
    )
):

    if credentials is None:

        raise unauthorized_exception()

    if credentials.scheme.lower() != "bearer":

        raise unauthorized_exception()

    try:

        payload = decode_access_token(
            credentials.credentials
        )

    except jwt.InvalidTokenError:

        raise unauthorized_exception()

    user = get_user_by_id(
        payload["sub"]
    )

    if not user:

        raise unauthorized_exception()

    if not user.get("is_active"):

        raise HTTPException(
            status_code=403,
            detail="User account is disabled"
        )

    return public_user(user)


def require_roles(*allowed_roles):

    def role_checker(
        current_user=Depends(
            get_current_user
        )
    ):

        if current_user["role"] not in allowed_roles:

            raise HTTPException(
                status_code=403,
                detail="Insufficient permissions"
            )

        return current_user

    return role_checker


require_admin = require_roles(
    "admin"
)


require_analyst = require_roles(
    "admin",
    "analyst"
)


def enforce_document_permissions(
    request: Request,
    current_user=Depends(
        get_current_user
    )
):

    role = current_user["role"]

    method = request.method.upper()

    if method in {"GET", "HEAD"}:

        return current_user

    if method == "POST":

        if role in {"admin", "analyst"}:

            return current_user

    elif method in {
        "PUT",
        "PATCH",
        "DELETE"
    }:

        if role == "admin":

            return current_user

    raise HTTPException(
        status_code=403,
        detail="Document permission denied"
    )


def enforce_vector_permissions(
    request: Request,
    current_user=Depends(
        get_current_user
    )
):

    role = current_user["role"]

    method = request.method.upper()

    path = request.url.path.rstrip("/")

    if method == "GET":

        return current_user

    if (
        method == "POST"
        and path.endswith("/vectors/search")
    ):

        return current_user

    if (
        method == "POST"
        and "/vectors/index/" in path
        and role in {"admin", "analyst"}
    ):

        return current_user

    if role == "admin":

        return current_user

    raise HTTPException(
        status_code=403,
        detail="Vector operation permission denied"
    )


def enforce_agent_permissions(
    request: Request,
    current_user=Depends(
        get_current_user
    )
):

    path = request.url.path.rstrip("/")

    if path.endswith(
        (
            "/agents/workflow",
            "/agents/decision"
        )
    ):

        if current_user["role"] not in {
            "admin",
            "analyst"
        }:

            raise HTTPException(
                status_code=403,
                detail="Analyst or admin role required"
            )

    return current_user
