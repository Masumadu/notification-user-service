from datetime import datetime

from fastapi_pagination import Params
from fastapi_pagination.ext.sqlalchemy import paginate
from quantum_notify_auth.util import AccountStatusEnum, AccountTypeEnum

from app.models import SystemAccountModel
from app.repositories import (
    AccountRoleRepository,
    ObjectStorageLogRepository,
    RoleRepository,
    SystemAccountRepository,
    UserAccountRepository,
)
from app.services import KeycloakAuthService, ObjectStorageService
from app.utils import remove_none_fields

from .user_management_controller import UserManagementController


class SystemAccountController(UserManagementController):
    def __init__(
        self,
        system_account_repository: SystemAccountRepository,
        user_account_repository: UserAccountRepository,
        role_repository: RoleRepository,
        account_role_repository: AccountRoleRepository,
        keycloak_auth_service: KeycloakAuthService,
        object_storage_service: ObjectStorageService,
        object_storage_log_repository: ObjectStorageLogRepository,
    ):
        self.system_account_repository = system_account_repository
        self.user_account_repository = user_account_repository
        self.role_repository = role_repository
        self.account_role_repository = account_role_repository
        self.keycloak_auth_service = keycloak_auth_service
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

    def get_systems(self, page_params: Params) -> paginate:
        return self.system_account_repository.index(
            page_params=page_params, paginate_data=True
        )

    def get_system(self, obj_id: str) -> SystemAccountModel:
        return self.system_account_repository.get_by_id(obj_id)

    def add_system(self, auth_user: dict, obj_data: dict) -> SystemAccountModel:
        user_id = auth_user.get("id")
        return self.system_account_repository.create(
            obj_in={
                **remove_none_fields(obj_data),
                "type": AccountTypeEnum.system.value,
                "is_active": True,
                "status": AccountStatusEnum.inactive.value,
                "created_by": user_id,
                "updated_by": user_id,
            }
        )

    def update_system(
        self, auth_user: dict, obj_id: str, obj_data: dict
    ) -> SystemAccountModel:
        return self.system_account_repository.update_by_id(
            obj_id=obj_id,
            obj_in={**remove_none_fields(obj_data), "updated_by": auth_user.get("id")},
        )

    def generate_api_key(self, obj_id: str) -> dict:
        return self.generate_user_api_key(
            object_repository=self.system_account_repository, user_id=obj_id
        )

    def get_system_by_api_key(self, api_key: str) -> SystemAccountModel:
        return self.get_user_by_api_key(
            object_repository=self.system_account_repository, api_key=api_key
        )

    def toggle_api_key_status(self, obj_id: str) -> dict:
        return self.toggle_user_api_key_status(
            object_repository=self.system_account_repository, user_id=obj_id
        )

    def delete_system(self, obj_id: str) -> None:
        self.system_account_repository.update_by_id(
            obj_id=obj_id,
            obj_in={
                "status": AccountStatusEnum.deactivated.value,
                "is_deleted": True,
                "deleted_at": datetime.utcnow(),
            },
        )
        return None
