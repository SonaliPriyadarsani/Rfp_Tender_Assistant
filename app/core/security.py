
from pwdlib import PasswordHash
import os
from datetime import datetime, timedelta, timezone

import jwt
from dotenv import load_dotenv

password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:
    return password_hash.verify(
        plain_password,
        hashed_password
    )


load_dotenv()

JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")

ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
)

if not JWT_SECRET_KEY:
    raise RuntimeError("JWT_SECRET_KEY is missing from .env")

def create_access_token(
    user_id: int,
    account_type: str = "platform_admin",
    organization_id: int | None = None
) -> str:

    if account_type not in {
        "platform_admin",
        "organization_admin"
    }:
        raise ValueError("Invalid account type")

    if account_type == "organization_admin":
        if organization_id is None or organization_id <= 0:
            raise ValueError(
                "Organization ID is required for organization admins"
            )

    if account_type == "platform_admin" and organization_id is not None:
        raise ValueError(
            "Platform Admin tokens must not contain an organization ID"
        )

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(user_id),
        "account_type": account_type,
        "exp": expire
    }

    if account_type == "organization_admin":
        payload["organization_id"] = organization_id

    token = jwt.encode(
        payload,
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM
    )

    return token

def decode_access_token(token: str) -> dict:

    payload = jwt.decode(
        token,
        JWT_SECRET_KEY,
        algorithms=[JWT_ALGORITHM]
    )

    return payload
