
from getpass import getpass

from pydantic import (
    EmailStr,
    TypeAdapter,
    ValidationError
)

from app.services.auth_service import (
    initialize_auth_database,
    create_user
)


def main():

    print("=" * 50)
    print("CREATE ENTERPRISE AI ADMIN")
    print("=" * 50)

    full_name = input(
        "Admin full name: "
    ).strip()

    email = input(
        "Admin email: "
    ).strip()

    password = getpass(
        "Admin password: "
    )

    confirm_password = getpass(
        "Confirm password: "
    )

    if len(full_name) < 2:

        print("Invalid full name")

        return

    try:

        email = TypeAdapter(
            EmailStr
        ).validate_python(email)

    except ValidationError:

        print("Invalid email address")

        return

    if password != confirm_password:

        print("Passwords do not match")

        return

    if len(password) < 12:

        print(
            "Admin password must contain "
            "at least 12 characters"
        )

        return

    try:

        initialize_auth_database()

        user = create_user(
            full_name=full_name,
            email=email,
            password=password,
            role="admin"
        )

        print("\nAdmin created successfully")

        print("User ID:", user["id"])

        print("Email:", user["email"])

        print("Role:", user["role"])

    except ValueError as error:

        print("Error:", str(error))


if __name__ == "__main__":

    main()
