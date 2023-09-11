from typing import List

import jwt
from fastapi import Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt.exceptions import PyJWTError

from app import constants
from app.core.exceptions import AppException
from app.enums import AccountRoleEnum
from config import settings


class KeycloakJwtAuthentication(HTTPBearer):
    def __init__(self, auto_error: bool = False, roles: List[AccountRoleEnum] = None):
        super().__init__(auto_error=auto_error)
        self.roles = roles

    async def __call__(self, request: Request):
        credentials: HTTPAuthorizationCredentials = await super().__call__(request)
        if credentials:
            if not credentials.scheme == "Bearer":
                raise AppException.UnauthorizedException(
                    error_message="invalid authentication scheme"
                )
            payload = self.decode_token(token=credentials.credentials)
            self.validate_role_access(user_id=payload.get("preferred_username"))
            return payload
        raise AppException.UnauthorizedException(error_message="authentication required")

    # noinspection PyMethodMayBeStatic
    def decode_token(self, token: str):
        public_key = f"-----BEGIN PUBLIC KEY-----\n{''.join(settings.jwt_public_key.split())}\n-----END PUBLIC KEY-----"  # noqa
        try:
            payload: dict = jwt.decode(
                jwt=token,
                key=public_key,
                algorithms=settings.jwt_algorithms,
                audience="account",
                issuer=f"{settings.keycloak_uri}/realms/{settings.keycloak_realm}",
            )
            return payload
        except PyJWTError as exc:
            raise AppException.BadRequestException(error_message=exc.args)

    def validate_role_access(self, user_id: str):
        from app.models import AccountRoleModel

        role_objects = AccountRoleModel.get_account_roles(user_id=user_id)
        user_roles = [role.name for role in role_objects]
        if self.roles and not set(user_roles).intersection(set(self.roles)):
            raise AppException.PermissionException(error_message="permission denied")
        return user_roles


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
