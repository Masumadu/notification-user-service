from datetime import datetime

from fastapi_pagination import Params
from fastapi_pagination.ext.sqlalchemy import paginate
from quantum_notify_auth.util import AccountRoleEnum, AccountStatusEnum, AccountTypeEnum

from app import constants
from app.core.exceptions import AppException
from app.core.notifications import Notifier
from app.models import AdminAccountModel, UserAccountModel
from app.notifications import EmailNotificationHandler
from app.repositories import (
    AccountRoleRepository,
    AdminAccountRepository,
    RoleRepository,
    UserAccountRepository,
)
from app.services import KeycloakAuthService
from app.utils import remove_none_fields


class AdminAccountController(Notifier):
    def __init__(
        self,
        user_account_repository: UserAccountRepository,
        admin_account_repository: AdminAccountRepository,
        keycloak_auth_service: KeycloakAuthService,
        role_repository: RoleRepository,
        account_role_repository: AccountRoleRepository,
    ):
        self.user_account_repository = user_account_repository
        self.admin_account_repository = admin_account_repository
        self.keycloak_auth_service = keycloak_auth_service
        self.role_repository = role_repository
        self.account_role_repository = account_role_repository

    def get_all_accounts(self, page_params: Params) -> paginate:
        return self.user_account_repository.find_all(
            filter_param={"type": AccountTypeEnum.admin},
            paginate_data=True,
            page_params=page_params,
        )

    def get_account(self, obj_id: str) -> AdminAccountModel:
        assert obj_id, constants.ASSERT_OBJECT_IS_NULL

        try:
            return self.user_account_repository.find_by_id(obj_id)
        except AppException.NotFoundException:
            raise AppException.NotFoundException(
                error_message=constants.EXC_NOT_FOUND.format("account")
            )

    def create_account(self, obj_data: dict) -> UserAccountModel:
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL

        result = self.user_account_repository.create(
            obj_in={
                "username": obj_data.get("username"),
                "email": obj_data.get("email"),
                "phone": obj_data.get("phone"),
                "password": obj_data.get("password"),
                "type": AccountTypeEnum.admin,
            }
        )
        self._assign_role(user_id=result.id)
        self.admin_account_repository.create(
            obj_in={
                "user_id": result.id,
                "first_name": obj_data.get("first_name"),
                "last_name": obj_data.get("last_name"),
                "updated_by": result.id,
            }
        )
        auth_user: dict = self.keycloak_auth_service.create_user(
            obj_data={
                "username": str(result.id),
                "password": obj_data.get("password"),
            }
        )
        return self.user_account_repository.update_by_id(
            obj_id=str(result.id), obj_in={"auth_provider_id": auth_user.get("id")}
        )

    def _assign_role(self, user_id: str):
        try:
            role = self.role_repository.find(
                filter_param={"name": AccountRoleEnum.admin}
            )
            return self.account_role_repository.create(
                obj_in={
                    "user_account_id": user_id,
                    "role_id": role.id,
                    "created_by": user_id,
                    "updated_by": user_id,
                }
            )
        except AppException.NotFoundException:
            raise AppException.BadRequestException(error_message="role not found")

    def login_account(self, obj_data: dict) -> dict:
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL

        password: str = obj_data.get("password")
        try:
            user_account: UserAccountModel = self.user_account_repository.find(
                filter_param={
                    "username": obj_data.get("username"),
                    "type": AccountTypeEnum.admin,
                }
            )
            self._deny_temporal_password(account=user_account)
            if not user_account.verify_password(password):
                raise AppException.BadRequestException(
                    error_message=constants.EXC_INVALID_INPUT.format("credentials")
                )
            self._verify_account_status(account=user_account)
            result: dict = self.keycloak_auth_service.get_token(
                obj_data={"username": user_account.id, "password": password}
            )
            self.user_account_repository.update_by_id(
                obj_id=str(user_account.id),
                obj_in={
                    "last_active": datetime.now(),
                    "status": AccountStatusEnum.active,
                },
            )
            result["id"] = user_account.id
            return result
        except AppException.NotFoundException:
            raise AppException.BadRequestException(
                error_message=constants.EXC_INVALID_INPUT.format("credentials")
            )

    def refresh_access_token(self, obj_data: dict) -> dict:
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL

        user_id: str = obj_data.get("id")
        try:
            self.user_account_repository.find_by_id(user_id)
            result: dict = self.keycloak_auth_service.refresh_token(
                refresh_token=obj_data.get("refresh_token")
            )
            result["id"] = user_id
            return result
        except AppException.NotFoundException:
            raise AppException.NotFoundException(
                error_message=constants.EXC_NOT_FOUND.format("account")
            )

    def reset_password_request(self, obj_data: dict) -> dict:
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL

        user_id = str(obj_data.get("id"))
        temporal_password: str = obj_data.get("temporal_password")
        try:
            user_account: UserAccountModel = self.user_account_repository.update_by_id(
                obj_id=user_id,
                obj_in={"password": temporal_password, "temporal_password": True},
            )
            self.notify(
                EmailNotificationHandler(
                    recipients=[user_account.email],
                    template_name="account_temporal_password.html",
                    plain_text=None,
                    metadata={
                        "user_id": str(user_account.id),
                        "username": user_account.username,
                        "password": temporal_password,
                        "subject": "Account Temporal Password",
                    },
                )
            )
            return {"id": user_id}
        except AppException.NotFoundException:
            raise AppException.NotFoundException(
                error_message=constants.EXC_NOT_FOUND.format("account")
            )

    def reset_account_password(self, obj_data: dict) -> dict:
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL

        username: str = obj_data.get("username")
        temporal_password: str = obj_data.get("temporal_password")
        new_password: str = obj_data.get("new_password")
        try:
            user_account: UserAccountModel = self.user_account_repository.find(
                filter_param={"username": username}
            )
            if not user_account.temporal_password:
                raise AppException.BadRequestException(
                    error_message="temporal password not available"
                )

            if not user_account.verify_password(temporal_password):
                raise AppException.BadRequestException(
                    error_message=constants.EXC_INVALID_INPUT.format("credentials")
                )
            if not user_account.auth_provider_id:
                auth_user: dict = self.keycloak_auth_service.create_user(
                    obj_data={"username": str(user_account.id), "password": new_password}
                )
                user_account.auth_provider_id = auth_user.get("id")
            self.user_account_repository.update_by_id(
                obj_id=str(user_account.id),
                obj_in={
                    "password": new_password,
                    "temporal_password": False,
                    "auth_provider_id": user_account.auth_provider_id,
                },
            )
            self.keycloak_auth_service.change_password(
                data={"username": str(user_account.id), "new_password": new_password}
            )
            return {"id": user_account.id}
        except AppException.NotFoundException:
            raise AppException.NotFoundException(
                error_message=constants.EXC_NOT_FOUND.format("user account")
            )

    def change_account_password(self, auth_user: dict, obj_data: dict) -> dict:
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL
        assert isinstance(auth_user, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert auth_user, constants.ASSERT_OBJECT_IS_NULL

        user_id: str = auth_user.get("preferred_username")
        old_password: str = obj_data.get("old_password")
        new_password: str = obj_data.get("new_password")
        try:
            user_account: UserAccountModel = self.user_account_repository.find_by_id(
                obj_id=user_id
            )
            if not user_account.verify_password(old_password):
                raise AppException.BadRequestException(
                    error_message=constants.EXC_INVALID_INPUT.format("credentials")
                )
            self.user_account_repository.update_by_id(
                obj_id=str(user_account.id), obj_in={"password": new_password}
            )
            self.keycloak_auth_service.change_password(
                data={"username": str(user_account.id), "new_password": new_password}
            )
            return {"id": user_account.id}
        except AppException.NotFoundException:
            raise AppException.NotFoundException(
                error_message=constants.EXC_NOT_FOUND.format("user account")
            )

    def update_account(self, obj_data: dict, auth_user: dict) -> UserAccountModel:
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL
        assert isinstance(auth_user, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert auth_user, constants.ASSERT_OBJECT_IS_NULL

        user_id: str = auth_user.get("preferred_username")
        try:
            result: AdminAccountModel = self.admin_account_repository.update(
                filter_params={"user_id": user_id},
                obj_in={**remove_none_fields(obj_data), "updated_by": user_id},
            )
        except AppException.NotFoundException:
            obj_data["user_id"] = user_id
            obj_data["updated_by"] = user_id
            result = self.admin_account_repository.create(obj_in=obj_data)
        self.user_account_repository.redis_service.delete(user_id)
        self.user_account_repository.find_by_id(user_id)
        return result

    def deactivate_account(self, auth_user: dict) -> None:
        assert isinstance(auth_user, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert auth_user, constants.ASSERT_OBJECT_IS_NULL

        try:
            self.user_account_repository.update_by_id(
                obj_id=auth_user.get("preferred_username"),
                obj_in={
                    "status": AccountStatusEnum.deactivated,
                    "is_deleted": True,
                    "deleted_by": auth_user.get("id"),
                    "deleted_at": datetime.now(),
                },
            )
            return None
        except AppException.NotFoundException:
            raise AppException.NotFoundException(
                error_message=constants.EXC_NOT_FOUND.format("user account")
            )

    # noinspection PyMethodMayBeStatic
    def _verify_account_status(self, account: UserAccountModel):
        if account.status not in [AccountStatusEnum.inactive, AccountStatusEnum.active]:
            raise AppException.BadRequestException(
                error_message=f"account has been {account.status.value}"
            )

    # noinspection PyMethodMayBeStatic
    def _deny_temporal_password(self, account: UserAccountModel):
        if account.temporal_password:
            raise AppException.BadRequestException(
                error_message="can't login with temporal password"
            )
