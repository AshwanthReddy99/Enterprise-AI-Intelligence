
import jwt

from unittest.mock import patch

from fastapi import HTTPException

from fastapi.security import (
    HTTPAuthorizationCredentials
)

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token
)

from app.core.dependencies import (
    get_current_user,
    require_admin,
    require_analyst
)


print("=" * 50)
print("AUTHENTICATION AND SECURITY TESTS")
print("=" * 50)


password = "TestPassword123!"

hashed = hash_password(password)

assert hashed != password

assert verify_password(
    password,
    hashed
) is True

print("Test 1: Password hashing - PASSED")


assert verify_password(
    "WrongPassword",
    hashed
) is False

print("Test 2: Wrong password rejected - PASSED")


token = create_access_token(
    "test-user-id"
)

payload = decode_access_token(token)

assert payload["sub"] == "test-user-id"

assert payload["type"] == "access"

print("Test 3: JWT creation and decoding - PASSED")


try:

    decode_access_token(
        "invalid.token.value"
    )

except jwt.InvalidTokenError:

    print("Test 4: Invalid JWT rejected - PASSED")

else:

    raise AssertionError(
        "Invalid JWT was accepted"
    )


admin = {
    "id": "admin-1",
    "role": "admin"
}

employee = {
    "id": "employee-1",
    "role": "employee"
}

analyst = {
    "id": "analyst-1",
    "role": "analyst"
}


assert require_admin(admin) == admin

print("Test 5: Admin permission - PASSED")


try:

    require_admin(employee)

except HTTPException as error:

    assert error.status_code == 403

    print("Test 6: Employee access denied - PASSED")

else:

    raise AssertionError(
        "Employee received admin access"
    )


assert require_analyst(analyst) == analyst

print("Test 7: Analyst permission - PASSED")


try:

    get_current_user(None)

except HTTPException as error:

    assert error.status_code == 401

    print("Test 8: Missing token rejected - PASSED")

else:

    raise AssertionError(
        "Missing token was accepted"
    )


credentials = HTTPAuthorizationCredentials(
    scheme="Bearer",
    credentials=token
)

with patch(
    "app.core.dependencies.get_user_by_id",
    return_value={
        "id": "test-user-id",
        "is_active": False
    }
):

    try:

        get_current_user(credentials)

    except HTTPException as error:

        assert error.status_code == 403

        print("Test 9: Disabled user blocked - PASSED")

    else:

        raise AssertionError(
            "Disabled user was accepted"
        )


print("=" * 50)
print("ALL SECURITY TESTS PASSED")
print("=" * 50)
