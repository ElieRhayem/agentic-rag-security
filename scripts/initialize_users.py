
from getpass import getpass

from app.database.connection import (
    get_connection,
    initialize_database,
)
from app.database.users import create_user
from app.security.passwords import (
    MAX_PASSWORD_LENGTH,
    MIN_PASSWORD_LENGTH,
)

USERS = [
    {
        "user_id": "student_001",
        "username": "student1",
        "role": "student",
    },
    {
        "user_id": "student_002",
        "username": "student2",
        "role": "student",
    },
    {
        "user_id": "admin_001",
        "username": "admin",
        "role": "admin",
    },
]


def user_exists(user_id: str) -> bool:

    connection = get_connection()

    try:
        row = connection.execute(
            """
            SELECT user_id
            FROM users
            WHERE user_id = ?
            """,
            (user_id,),
        ).fetchone()

        return row is not None

    finally:
        connection.close()


def read_password(username: str) -> str:

    while True:
        password = getpass(
            f"Enter password for {username}: "
        )

        if not (
            MIN_PASSWORD_LENGTH
            <= len(password)
            <= MAX_PASSWORD_LENGTH
        ):
            print(
                "Password must contain "
                "between 12 and 128 characters."
            )
            continue

        confirmation = getpass(
            "Confirm password: "
        )

        if password != confirmation:
            print("Passwords do not match.")
            continue

        return password


def main():

    initialize_database()

    print("=" * 60)
    print("SYNTHETIC USER INITIALIZATION")
    print("=" * 60)

    for user_data in USERS:

        user_id = user_data["user_id"]

        if user_exists(user_id):
            print(
                f"User already exists: "
                f"{user_data['username']}"
            )
            continue

        password = read_password(
            user_data["username"]
        )

        user = create_user(
            user_id=user_id,
            username=user_data["username"],
            password=password,
            role=user_data["role"],
        )

        print(
            f"Created user: "
            f"{user_data['username']} "
            f"({user.role})"
        )

    print("\nConfigured users:")

    connection = get_connection()

    try:
        rows = connection.execute(
            """
            SELECT
                user_id,
                username,
                role,
                is_active
            FROM users
            ORDER BY user_id
            """
        ).fetchall()

        for row in rows:
            print(dict(row))

        expected_users = {
            user["user_id"]
            for user in USERS
        }

        actual_users = {
            row["user_id"]
            for row in rows
        }

        assert expected_users.issubset(actual_users)

    finally:
        connection.close()

    print("\nUSER_INITIALIZATION_PASSED")


if __name__ == "__main__":
    main()
