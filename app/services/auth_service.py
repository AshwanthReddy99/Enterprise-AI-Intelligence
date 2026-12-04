
from uuid import uuid4
from datetime import datetime, timezone

from pymongo.errors import DuplicateKeyError

from app.database.connection import (
    documents_collection
)

from app.core.security import (
    hash_password,
    verify_password
)


database = documents_collection.database

users_collection = database["users"]


VALID_ROLES = {
    "admin",
    "analyst",
    "employee"
}


def initialize_auth_database():

    users_collection.create_index(
        "email",
        unique=True
    )

    users_collection.create_index(
        "id",
        unique=True
    )

    return "Authentication database initialized"


def public_user(user):

    return {
        "id": user["id"],
        "full_name": user["full_name"],
        "email": user["email"],
        "role": user["role"],
        "is_active": user["is_active"],
        "created_at": user["created_at"]
    }


def get_user_by_email(email):

    return users_collection.find_one(
        {
            "email": str(email).strip().lower()
        },
        {"_id": 0}
    )


def get_user_by_id(user_id):

    return users_collection.find_one(
        {"id": user_id},
        {"_id": 0}
    )


def create_user(
    full_name,
    email,
    password,
    role="employee"
):

    if role not in VALID_ROLES:

        raise ValueError(
            "Invalid user role"
        )

    if not 8 <= len(password) <= 128:

        raise ValueError(
            "Password must contain 8 to 128 characters"
        )

    normalized_email = str(
        email
    ).strip().lower()

    user = {
        "id": str(uuid4()),
        "full_name": full_name.strip(),
        "email": normalized_email,
        "password_hash": hash_password(
            password
        ),
        "role": role,
        "is_active": True,
        "created_at": datetime.now(
            timezone.utc
        ).isoformat()
    }

    try:

        users_collection.insert_one(user)

    except DuplicateKeyError:

        raise ValueError(
            "Email is already registered"
        )

    return public_user(user)


DUMMY_PASSWORD_HASH = hash_password(
    str(uuid4())
)


def authenticate_user(email, password):

    user = get_user_by_email(email)

    stored_hash = (
        user["password_hash"]
        if user
        else DUMMY_PASSWORD_HASH
    )

    password_valid = verify_password(
        password,
        stored_hash
    )

    if not user or not password_valid:

        return None

    if not user.get("is_active"):

        return None

    return public_user(user)


def get_all_users():

    users = users_collection.find(
        {},
        {
            "_id": 0,
            "password_hash": 0
        }
    ).sort(
        "created_at",
        -1
    ).limit(500)

    return [
        public_user(user)
        for user in users
    ]


def update_user_role(user_id, role):

    if role not in VALID_ROLES:

        raise ValueError(
            "Invalid user role"
        )

    result = users_collection.update_one(
        {"id": user_id},
        {
            "$set": {
                "role": role
            }
        }
    )

    if result.matched_count == 0:

        return None

    return public_user(
        get_user_by_id(user_id)
    )


def update_user_status(
    user_id,
    is_active
):

    result = users_collection.update_one(
        {"id": user_id},
        {
            "$set": {
                "is_active": is_active
            }
        }
    )

    if result.matched_count == 0:

        return None

    return public_user(
        get_user_by_id(user_id)
    )
