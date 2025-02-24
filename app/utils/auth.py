from typing import List

from fastapi import Request
from passlib.context import CryptContext
from quantum_notify_auth.exceptions import AppException

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class AuthorizeRequest:
    def __init__(
        self, allowed_roles: List[str] = None, allowed_accounts: List[str] = None
    ):
        self.allowed_roles = allowed_roles
        self.allowed_accounts = allowed_accounts

    async def __call__(self, request: Request):
        from app.models import BusinessAccountUserModel, UserAccountModel

        user: UserAccountModel = UserAccountModel.get_account(
            request.state.jwt_payload.get("id")
        )
        if not user:
            user: UserAccountModel = BusinessAccountUserModel.get_account(
                request.state.jwt_payload.get("id")
            )
        if self.allowed_roles and user.role.name not in self.allowed_roles:
            raise AppException.PermissionException(error_message="permission denied")
        if self.allowed_accounts and user.type not in self.allowed_accounts:
            raise AppException.PermissionException(error_message="permission denied")
        return user
