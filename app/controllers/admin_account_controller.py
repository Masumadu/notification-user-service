from fastapi_pagination import Params
from fastapi_pagination.ext.sqlalchemy import paginate
from quantum_notify_auth.util import AccountRoleEnum, AccountTypeEnum

from app.core.exceptions import AppException
from app.models import AdminAccountModel, UserAccountModel
from app.notifications import EmailNotificationHandler
from app.repositories import (
    AccountRoleRepository,
    AdminAccountRepository,
    ObjectStorageLogRepository,
    RoleRepository,
    UserAccountRepository,
)
from app.services import KeycloakAuthService, ObjectStorageService
from app.utils import remove_none_fields

from .user_management_controller import UserManagementController


class AdminAccountController(UserManagementController):
    def __init__(
        self,
        user_account_repository: UserAccountRepository,
        admin_account_repository: AdminAccountRepository,
        keycloak_auth_service: KeycloakAuthService,
        role_repository: RoleRepository,
        account_role_repository: AccountRoleRepository,
        object_storage_service: ObjectStorageService,
        object_storage_log_repository: ObjectStorageLogRepository,
    ):
        self.user_account_repository = user_account_repository
        self.admin_account_repository = admin_account_repository
        self.keycloak_auth_service = keycloak_auth_service
        self.role_repository = role_repository
        self.account_role_repository = account_role_repository
        self.object_storage_service = object_storage_service
        self.object_storage_log_repository = object_storage_log_repository
        super().__init__(
            user_account_repository=self.user_account_repository,
            account_role_repository=self.account_role_repository,
            keycloak_auth_service=self.keycloak_auth_service,
            object_storage_service=self.object_storage_service,
            object_storage_log_repository=self.object_storage_log_repository,
            role_repository=self.role_repository,
        )

    def get_accounts(self, page_params: Params) -> paginate:
        return self.user_account_repository.find_all(
            filter_param={"type": AccountTypeEnum.admin},
            paginate_data=True,
            page_params=page_params,
        )

    def get_account(self, obj_id: str) -> AdminAccountModel:
        return self.user_account_repository.find_by_id(obj_id)

    def create_account(self, auth_user: dict, obj_data: dict) -> UserAccountModel:
        account = self.create_user(
            object_repository=self.user_account_repository,
            user_data={
                "phone": obj_data.get("phone"),
                "email": obj_data.get("email"),
                "password": obj_data.get("password"),
                "temporal_password": True,
                "type": AccountTypeEnum.business,
            },
        )
        role = self.role_repository.find({"name": AccountRoleEnum.admin})
        self.assign_role(
            auth_user=auth_user, role_id=role.id, user_account_id=account.id
        )
        self.admin_account_repository.create(
            obj_in={
                "user_id": account.id,
                "first_name": obj_data.get("first_name"),
                "last_name": obj_data.get("last_name"),
                "updated_by": account.id,
            }
        )
        return account

    def login(self, obj_data: dict) -> dict:
        return self.user_login(
            object_repository=self.user_account_repository,
            filter_param={
                "username": obj_data.get("username"),
                "type": AccountTypeEnum.admin,
            },
            password=obj_data.get("password"),
        )

    def refresh_token(self, obj_data: dict) -> dict:
        return self.refresh_access_token(
            object_repository=self.user_account_repository,
            user_id=obj_data.get("id"),
            token=obj_data.get("refresh_token"),
        )

    def generate_api_key(self, auth_user: dict) -> dict:
        return self.generate_user_api_key(user_id=auth_user.get("id"))

    def toggle_api_key_status(self, auth_user: dict) -> dict:
        return self.toggle_user_api_key_status(user_id=auth_user.get("id"))

    def reset_password_request(self, obj_data: dict) -> dict:
        user_id = str(obj_data.get("id"))
        temporal_password: str = obj_data.get("temporal_password")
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

    def reset_account_password(self, obj_data: dict) -> dict:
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
                    error_message='constants.EXC_INVALID_INPUT.format("credentials")'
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
                error_message='constants.EXC_NOT_FOUND.format("user account")'
            )

    def change_account_password(self, auth_user: dict, obj_data: dict) -> dict:
        user_id: str = auth_user.get("preferred_username")
        old_password: str = obj_data.get("old_password")
        new_password: str = obj_data.get("new_password")
        try:
            user_account: UserAccountModel = self.user_account_repository.find_by_id(
                obj_id=user_id
            )
            if not user_account.verify_password(old_password):
                raise AppException.BadRequestException(
                    error_message='constants.EXC_INVALID_INPUT.format("credentials")'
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
                error_message='constants.EXC_NOT_FOUND.format("user account")'
            )

    def update_account(self, obj_data: dict, auth_user: dict) -> UserAccountModel:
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
        self.deactivate_user(
            object_repository=self.user_account_repository,
            user_id=auth_user.get("id"),
        )
