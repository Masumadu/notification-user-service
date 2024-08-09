from datetime import datetime

from fastapi_pagination import Params
from fastapi_pagination.ext.sqlalchemy import paginate
from quantum_notify_auth.util import AccountStatusEnum, AccountTypeEnum

from app.models import ProjectModel
from app.repositories import (
    AccountRoleRepository,
    ObjectStorageLogRepository,
    ProjectRepository,
    RoleRepository,
    UserAccountRepository,
)
from app.services import KeycloakAuthService, ObjectStorageService
from app.utils import remove_none_fields

from .user_management_controller import UserManagementController


class ProjectController(UserManagementController):
    def __init__(
        self,
        project_repository: ProjectRepository,
        user_account_repository: UserAccountRepository,
        role_repository: RoleRepository,
        account_role_repository: AccountRoleRepository,
        keycloak_auth_service: KeycloakAuthService,
        object_storage_service: ObjectStorageService,
        object_storage_log_repository: ObjectStorageLogRepository,
    ):
        self.project_repository = project_repository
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

    def get_projects(self, page_params: Params) -> paginate:
        print("over here")
        return self.project_repository.index(page_params=page_params, paginate_data=True)

    def get_project(self, obj_id: str) -> ProjectModel:
        return self.project_repository.get_by_id(obj_id)

    def add_project(self, auth_user: dict, obj_data: dict) -> ProjectModel:
        user_id = auth_user.get("id")
        return self.project_repository.create(
            obj_in={
                **remove_none_fields(obj_data),
                "type": AccountTypeEnum.project.value,
                "is_active": False,
                "status": AccountStatusEnum.inactive.value,
                "created_by": user_id,
                "updated_by": user_id,
            }
        )

    def update_project(
        self, auth_user: dict, obj_id: str, obj_data: dict
    ) -> ProjectModel:
        return self.project_repository.update_by_id(
            obj_id=obj_id,
            obj_in={**remove_none_fields(obj_data), "updated_by": auth_user.get("id")},
        )

    def generate_api_key(self, obj_id: str) -> dict:
        return self.generate_user_api_key(
            object_repository=self.project_repository, user_id=obj_id
        )

    def get_project_by_api_key(self, api_key: str) -> ProjectModel:
        return self.get_user_by_api_key(
            object_repository=self.project_repository, api_key=api_key
        )

    def toggle_api_key_status(self, obj_id: str) -> dict:
        return self.toggle_user_api_key_status(
            object_repository=self.project_repository, user_id=obj_id
        )

    def delete_project(self, obj_id: str) -> None:
        self.project_repository.update_by_id(
            obj_id=obj_id,
            obj_in={
                "status": AccountStatusEnum.deactivated.value,
                "is_deleted": True,
                "deleted_at": datetime.utcnow(),
            },
        )
        return None
