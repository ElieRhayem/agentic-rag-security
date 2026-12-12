
from argon2 import PasswordHasher
from argon2.exceptions import (
    InvalidHashError,
    VerificationError,
    VerifyMismatchError,
)

_password_hasher = PasswordHasher()

MIN_PASSWORD_LENGTH = 12
MAX_PASSWORD_LENGTH = 128


def hash_password(password: str) -> str:

    if not isinstance(password, str):
        raise TypeError("Invalid password type.")

    if len(password) < MIN_PASSWORD_LENGTH:
        raise ValueError(
            "Password must contain at least 12 characters."
        )

    if len(password) > MAX_PASSWORD_LENGTH:
        raise ValueError(
            "Password exceeds the maximum length."
        )

    return _password_hasher.hash(password)


def verify_password(
    password: str,
    password_hash: str,
) -> bool:

    if not isinstance(password, str):
        return False

    if not isinstance(password_hash, str):
        return False

    if not password or len(password) > MAX_PASSWORD_LENGTH:
        return False

    try:
        return _password_hasher.verify(
            password_hash,
            password,
        )

    except (
        VerifyMismatchError,
        VerificationError,
        InvalidHashError,
    ):
        return False


def password_needs_rehash(password_hash: str) -> bool:

    return _password_hasher.check_needs_rehash(
        password_hash
    )
