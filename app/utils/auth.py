from typing import List

import jwt
from fastapi import Request
from jwt.exceptions import PyJWTError
from passlib.context import CryptContext

from app.core.exceptions import AppException
from config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class AuthorizeRequest:
    def __init__(
        self, allowed_roles: List[str] = None, allowed_accounts: List[str] = None
    ):
        self.allowed_roles = allowed_roles
        self.allowed_accounts = allowed_accounts

    async def __call__(self, request: Request):
        from app.models import BusinessUserModel, UserAccountModel

        user: UserAccountModel = UserAccountModel.get_account(
            request.state.jwt_payload.get("id")
        )
        if not user:
            user: UserAccountModel = BusinessUserModel.get_account(
                request.state.jwt_payload.get("id")
            )
        if (
            self.allowed_roles
            and user.account_role.role.name.value not in self.allowed_roles
        ):
            raise AppException.PermissionException(error_message="permission denied")
        if self.allowed_accounts and user.type.value not in self.allowed_accounts:
            raise AppException.PermissionException(error_message="permission denied")
        return user


def generate_token(payload: dict) -> str:
    token = jwt.encode(
        payload=payload,
        key=settings.secret_key,
        algorithm="HS256",
    )

    return token


def decode_token(token: str) -> dict:
    try:
        payload: dict = jwt.decode(
            jwt=token,
            key=settings.secret_key,
            algorithms=settings.jwt_algorithms,
        )
        return payload
    except PyJWTError as exc:
        raise AppException.BadRequestException(error_message=exc.args)


def hash_apikey(value: str):
    try:
        return pwd_context.hash(value, salt=gen_salt(value))
    except Exception:
        raise AppException.BadRequestException(error_message="api key invalid")


def gen_salt(value: str):
    salt = "".join(char for char in value if char not in ["-", "_"])
    return f"{salt[-21:]}e"
