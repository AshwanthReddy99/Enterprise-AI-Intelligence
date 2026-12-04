
import os
import jwt

from datetime import datetime, timedelta, timezone

from dotenv import load_dotenv
from pwdlib import PasswordHash


load_dotenv()


SECRET_KEY = os.getenv("JWT_SECRET_KEY", "")

ALGORITHM = "HS256"

ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv(
        "ACCESS_TOKEN_EXPIRE_MINUTES",
        "60"
    )
)

TOKEN_ISSUER = "enterprise-ai"

TOKEN_AUDIENCE = "enterprise-ai-users"


if len(SECRET_KEY) < 32:

    raise RuntimeError(
        "JWT_SECRET_KEY must contain at least 32 characters"
    )


if not 1 <= ACCESS_TOKEN_EXPIRE_MINUTES <= 1440:

    raise RuntimeError(
        "Invalid access token expiration"
    )


password_hasher = PasswordHash.recommended()


def hash_password(password):

    return password_hasher.hash(password)


def verify_password(
    plain_password,
    hashed_password
):

    try:

        return password_hasher.verify(
            plain_password,
            hashed_password
        )

    except Exception:

        return False


def create_access_token(user_id):

    now = datetime.now(timezone.utc)

    expiration = now + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": expiration,
        "iss": TOKEN_ISSUER,
        "aud": TOKEN_AUDIENCE,
        "type": "access"
    }

    return jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )


def decode_access_token(token):

    payload = jwt.decode(
        token,
        SECRET_KEY,
        algorithms=[ALGORITHM],
        issuer=TOKEN_ISSUER,
        audience=TOKEN_AUDIENCE,
        options={
            "require": [
                "sub",
                "iat",
                "exp",
                "iss",
                "aud",
                "type"
            ]
        }
    )

    if payload["type"] != "access":

        raise jwt.InvalidTokenError(
            "Invalid token type"
        )

    if not isinstance(payload["sub"], str):

        raise jwt.InvalidTokenError(
            "Invalid user identifier"
        )

    return payload
