from typing import List

import jwt
from fastapi import Request
from jwt.exceptions import PyJWTError

from app import constants
from app.core.exceptions import AppException
from config import settings


class AuthorizeRequest:
    def __init__(self, allowed_roles: List[str] = None):
        self.allowed_roles = allowed_roles

    async def __call__(self, request: Request):
        from app.models import AccountRoleModel

        user_id = request.state.jwt_payload.get("id")
        user_role: AccountRoleModel = AccountRoleModel.get_account_role(user_id=user_id)
        if self.allowed_roles and user_role.role.name.value not in self.allowed_roles:
            raise AppException.PermissionException(error_message="permission denied")
        return user_role


def generate_token(payload: dict) -> str:
    assert payload, constants.ASSERT_OBJECT_IS_NULL
    assert isinstance(payload, dict), constants.ASSERT_OBJECT_NOT_DICT

    token = jwt.encode(
        payload=payload,
        key=settings.secret_key,
        algorithm="HS256",
    )

    return token


def decode_token(token: str) -> dict:
    assert token, constants.ASSERT_OBJECT_IS_NULL

    try:
        payload: dict = jwt.decode(
            jwt=token,
            key=settings.secret_key,
            algorithms=settings.jwt_algorithms,
        )
        return payload
    except PyJWTError as exc:
        raise AppException.BadRequestException(error_message=exc.args)
