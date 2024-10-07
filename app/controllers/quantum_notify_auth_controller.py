from app.core.exceptions import AppException
from app.models import UserAccountModel
from app.repositories import (
    AccountRoleRepository,
    ObjectStorageLogRepository,
    ProjectAccountRepository,
    RoleRepository,
    SystemAccountRepository,
    UserAccountRepository,
)
from app.services import KeycloakAuthService, ObjectStorageService

from .user_management_controller import UserManagementController


class QuantumNotifyAuthController(UserManagementController):
    def __init__(
        self,
        user_account_repository: UserAccountRepository,
        role_repository: RoleRepository,
        account_role_repository: AccountRoleRepository,
        keycloak_auth_service: KeycloakAuthService,
        object_storage_service: ObjectStorageService,
        object_storage_log_repository: ObjectStorageLogRepository,
        project_account_repository: ProjectAccountRepository,
        system_account_repository: SystemAccountRepository,
    ):
        self.user_account_repository = user_account_repository
        self.project_account_repository = project_account_repository
        self.system_account_repository = system_account_repository
        super().__init__(
            user_account_repository=self.user_account_repository,
            account_role_repository=account_role_repository,
            keycloak_auth_service=keycloak_auth_service,
            object_storage_service=object_storage_service,
            object_storage_log_repository=object_storage_log_repository,
            role_repository=role_repository,
        )

    def get_account(self, obj_id: str) -> UserAccountModel:
        try:
            return self.user_account_repository.get_by_id(obj_id)
        except AppException.NotFoundException:
            try:
                return self.project_account_repository.get_by_id(obj_id)
            except AppException.NotFoundException:
                return self.system_account_repository.get_by_id(obj_id)

    def get_account_by_api_key(self, api_key: str) -> UserAccountModel:
        try:
            return self.get_user_by_api_key(api_key)
        except AppException.NotFoundException:
            try:
                return self.get_user_by_api_key(
                    api_key=api_key,
                    object_repository=self.project_account_repository,
                )
            except AppException.NotFoundException:
                return self.get_user_by_api_key(
                    api_key=api_key,
                    object_repository=self.system_account_repository,
                )
