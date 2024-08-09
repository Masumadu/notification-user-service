from fastapi import UploadFile
from fastapi_pagination import Params
from fastapi_pagination.ext.sqlalchemy import paginate
from quantum_notify_auth.util import AccountRoleEnum, AccountTypeEnum

from app.models import UserAccountModel
from app.repositories import (
    AccountRoleRepository,
    IndividualAccountRepository,
    ObjectStorageLogRepository,
    RoleRepository,
    UserAccountRepository,
)
from app.services import KeycloakAuthService, ObjectStorageService
from app.utils import remove_none_fields

from .user_management_controller import UserManagementController


class IndividualAccountController(UserManagementController):
    def __init__(
        self,
        user_account_repository: UserAccountRepository,
        individual_account_repository: IndividualAccountRepository,
        role_repository: RoleRepository,
        account_role_repository: AccountRoleRepository,
        keycloak_auth_service: KeycloakAuthService,
        object_storage_service: ObjectStorageService,
        object_storage_log_repository: ObjectStorageLogRepository,
    ):
        self.user_account_repository = user_account_repository
        self.individual_account_repository = individual_account_repository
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

    def get_accounts(self, page_params: Params) -> paginate:
        return self.user_account_repository.find_all(
            filter_param={"type": AccountTypeEnum.individual.value},
            page_params=page_params,
            paginate_data=True,
        )

    def get_account(self, obj_id: str) -> UserAccountModel:
        return self.user_account_repository.get_by_id(obj_id)

    def register(self, obj_data: dict, verification_url: str) -> UserAccountModel:
        obj_data = remove_none_fields(data=obj_data)
        account = self.create_user(
            object_repository=self.user_account_repository,
            user_data={
                "phone": obj_data.get("phone"),
                "email": obj_data.get("email"),
                "password": obj_data.get("password"),
                "type": AccountTypeEnum.individual,
            },
        )
        role = self.role_repository.find({"name": AccountRoleEnum.admin})
        self.assign_role(
            auth_user={"id": str(account.id)},
            role_id=role.id,
            user_account_id=account.id,
        )
        self.individual_account_repository.create(
            obj_in={
                "user_id": account.id,
                "first_name": obj_data.get("first_name"),
                "last_name": obj_data.get("last_name"),
                "created_by": account.id,
                "updated_by": account.id,
            }
        )
        self.send_user_otp(
            object_repository=self.user_account_repository, phone=account.phone
        )
        self.send_user_verification_link(
            object_repository=self.user_account_repository,
            user_id=str(account.id),
            verification_url=verification_url,
        )
        return account

    def verify_email(self, token: str) -> str:
        return self.verify_user_email(
            object_repository=self.user_account_repository, token=token
        )

    def verify_phone(self, phone: str, otp: str) -> dict:
        return self.verify_user_phone(
            object_repository=self.user_account_repository, phone=phone, otp=otp
        )

    def send_verification_link(
        self, auth_user: dict, verification_url: str
    ) -> UserAccountModel:
        return self.send_user_verification_link(
            object_repository=self.user_account_repository,
            user_id=auth_user.get("id"),
            verification_url=verification_url,
        )

    def update_profile(self, auth_user: dict, obj_data: dict) -> UserAccountModel:
        user_id: str = auth_user.get("id")
        self.user_account_repository.redis_service.delete(user_id)
        result = self.individual_account_repository.update(
            filter_params={"user_id": user_id}, obj_in=remove_none_fields(data=obj_data)
        )
        self.user_account_repository.find_by_id(user_id)
        return result

    def setup_avatar(self, auth_user: dict, file: UploadFile) -> dict:
        return self.setup_user_avatar(
            object_repository=self.user_account_repository,
            user_id=auth_user.get("id"),
            file=file,
        )

    def login(self, obj_data: dict) -> dict:
        return self.user_login(
            object_repository=self.user_account_repository,
            filter_param={
                "phone": obj_data.get("phone"),
                "type": AccountTypeEnum.individual.value,
            },
            password=obj_data.get("password"),
        )

    def refresh_token(self, obj_data: dict) -> dict:
        return self.refresh_access_token(
            object_repository=self.user_account_repository,
            user_id=obj_data.get("id"),
            token=obj_data.get("refresh_token"),
        )

    def account_profile(self, auth_user: dict) -> UserAccountModel:
        return self.user_account_repository.find(
            filter_param={"id": auth_user.get("id"), "type": AccountTypeEnum.individual}
        )

    def generate_api_key(self, auth_user: dict) -> dict:
        return self.generate_user_api_key(user_id=auth_user.get("id"))

    def get_account_by_api_key(self, api_key: str) -> UserAccountModel:
        return self.get_user_by_api_key(api_key)

    def toggle_api_key_status(self, auth_user: dict) -> dict:
        return self.toggle_user_api_key_status(user_id=auth_user.get("id"))

    def reset_password_request(self, obj_data: dict) -> dict:
        return self.reset_user_password_request(
            object_repository=self.user_account_repository, phone=obj_data.get("phone")
        )

    def reset_password(self, obj_data: dict) -> dict:
        return self.reset_user_password(
            object_repository=self.user_account_repository,
            user_id=obj_data.get("id"),
            new_password=obj_data.get("new_password"),
            sec_code=obj_data.get("sec_code"),
        )

    def change_password_request(self, auth_user: dict) -> dict:
        return self.change_user_password_request(
            object_repository=self.user_account_repository, user_id=auth_user.get("id")
        )

    def change_password(self, auth_user: dict, obj_data: dict) -> dict:
        return self.change_user_password(
            object_repository=self.user_account_repository,
            user_id=auth_user.get("id"),
            old_password=obj_data.get("old_password"),
            new_password=obj_data.get("new_password"),
            sec_code=obj_data.get("sec_code"),
        )

    def deactivate_account(self, auth_user: dict) -> None:
        self.deactivate_user(
            object_repository=self.user_account_repository, user_id=auth_user.get("id")
        )

    def send_one_time_password(self, obj_data: dict) -> dict:
        return self.send_user_otp(
            object_repository=self.user_account_repository,
            phone=obj_data.get("phone"),
            email=obj_data.get("email"),
        )

    def confirm_one_time_password(self, obj_data: dict) -> dict:
        return self.confirm_user_otp(
            user_id=obj_data.get("id"), otp_code=obj_data.get("otp_code")
        )
