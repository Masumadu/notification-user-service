from datetime import datetime
from typing import Union

from fastapi import UploadFile
from fastapi_pagination import Params
from fastapi_pagination.ext.sqlalchemy import paginate
from quantum_notify_auth.util import AccountRoleEnum, AccountTypeEnum

from app.core.exceptions import AppException
from app.models import BusinessAccountModel, BusinessUserModel, UserAccountModel
from app.repositories import (
    AccountRoleRepository,
    BusinessAccountRepository,
    BusinessUserRepository,
    ObjectStorageLogRepository,
    RoleRepository,
    UserAccountRepository,
)
from app.services import KeycloakAuthService, ObjectStorageService
from app.utils import remove_none_fields

from .user_management_controller import UserManagementController


class BusinessAccountController(UserManagementController):
    def __init__(
        self,
        user_account_repository: UserAccountRepository,
        business_account_repository: BusinessAccountRepository,
        role_repository: RoleRepository,
        account_role_repository: AccountRoleRepository,
        keycloak_auth_service: KeycloakAuthService,
        object_storage_service: ObjectStorageService,
        object_storage_log_repository: ObjectStorageLogRepository,
        business_user_repository: BusinessUserRepository,
    ):
        self.user_account_repository = user_account_repository
        self.business_account_repository = business_account_repository
        self.role_repository = role_repository
        self.account_role_repository = account_role_repository
        self.keycloak_auth_service = keycloak_auth_service
        self.object_storage_service = object_storage_service
        self.object_storage_log_repository = object_storage_log_repository
        self.business_user_repository = business_user_repository
        super().__init__(
            user_account_repository=self.user_account_repository,
            account_role_repository=self.account_role_repository,
            keycloak_auth_service=self.keycloak_auth_service,
            object_storage_service=self.object_storage_service,
            object_storage_log_repository=self.object_storage_log_repository,
            role_repository=self.role_repository,
        )

    def get_accounts(self, page_params: Params, business_id: str) -> paginate:
        if business_id:
            return self.business_account_repository.find_all(
                filter_param={"id": business_id},
                page_params=page_params,
                paginate_data=True,
            )
        return self.business_account_repository.index(
            page_params=page_params, paginate_data=True
        )

    def get_users(self, page_params: Params, business_id: str, user_id: str) -> paginate:
        self.business_account_repository.find_by_id(business_id)
        if user_id:
            return self.business_user_repository.find_all(
                filter_param={"id": user_id},
                paginate_data=True,
                page_params=page_params,
            )
        return self.business_user_repository.find_all(
            filter_param={"business_id": business_id},
            paginate_data=True,
            page_params=page_params,
        )

    def get_admin(self, business_id: str) -> UserAccountModel:
        business = self.business_account_repository.find_by_id(business_id)
        if not business.user_id:
            raise AppException.NotFoundException(
                error_message=f"(business, {business_id}) admin does not exist"
            )
        return self.user_account_repository.find_by_id(business.user_id)

    def register(
        self, obj_data: dict, auth_user: Union[dict, None]
    ) -> BusinessAccountModel:
        if auth_user:
            user_id = auth_user.get("id")
            obj_data.update(
                {
                    "approved": True,
                    "approved_by": user_id,
                    "approved_at": datetime.utcnow(),
                    "created_by": user_id,
                    "updated_by": user_id,
                }
            )
        return self.business_account_repository.create(obj_in=obj_data)

    def registration_approval(
        self, auth_user: dict, obj_data: dict
    ) -> BusinessAccountModel:
        approval_status = obj_data.get("approve")
        request_time = datetime.utcnow()
        user_id = auth_user.get("id")
        if approval_status:
            obj_data.update(
                {
                    "approved": True,
                    "approved_by": user_id,
                    "approved_at": request_time,
                    "rejected": False,
                    "rejected_by": None,
                    "rejected_at": None,
                    "updated_by": user_id,
                }
            )
        else:
            obj_data.update(
                {
                    "rejected": True,
                    "rejected_by": user_id,
                    "rejected_at": request_time,
                    "approved": False,
                    "approved_by": None,
                    "approved_at": None,
                    "updated_by": user_id,
                }
            )
        return self.business_account_repository.update_by_id(
            obj_id=obj_data.get("business_id"), obj_in=obj_data
        )

    def update_business(self, obj_id: str, obj_data: dict) -> BusinessAccountModel:
        business = self.business_account_repository.update_by_id(
            obj_id, remove_none_fields(obj_data)
        )
        self.user_account_repository.refresh_cache(str(business.user_id))
        return business

    def create_admin_account(
        self, auth_user: dict, business_id: str, obj_data: dict, verification_url: str
    ) -> UserAccountModel:
        business = self.business_account_repository.find_by_id(business_id)
        if business.user_id:
            raise AppException.BadRequestException(
                error_message="admin account already exists"
            )
        if not business.approved:
            raise AppException.BadRequestException(
                error_message="business awaiting approval"
            )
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
        self.business_account_repository.update_by_id(
            obj_id=business_id, obj_in={"user_id": account.id}
        )
        self.send_user_otp(
            object_repository=self.user_account_repository, phone=account.phone
        )
        self.send_user_verification_link(
            object_repository=self.user_account_repository,
            user_id=str(account.id),
            verification_url=verification_url,
        )
        return self.user_account_repository.refresh_cache(obj_id=str(account.id))

    def create_user_account(
        self, auth_user: dict, business_id: str, obj_data: dict, verification_url: str
    ) -> BusinessUserModel:
        self.business_account_repository.find_by_id(business_id)
        business_users = self.business_user_repository.find_all(
            filter_param={"business_id": business_id}
        )
        if len(business_users) == 2:
            raise AppException.BadRequestException(
                error_message="business user account limit reached"
            )
        account = self.create_user(
            object_repository=self.business_user_repository,
            user_data={
                "business_id": business_id,
                "phone": obj_data.get("phone"),
                "email": obj_data.get("email"),
                "password": obj_data.get("password"),
                "temporal_password": True,
                "type": AccountTypeEnum.business,
            },
        )
        role = self.role_repository.find({"name": AccountRoleEnum.user.value})
        self.assign_role(
            auth_user=auth_user, role_id=role.id, business_user_id=account.id
        )
        self.send_user_otp(
            object_repository=self.business_user_repository, phone=account.phone
        )
        self.send_user_verification_link(
            object_repository=self.business_user_repository,
            user_id=str(account.id),
            verification_url=verification_url,
        )
        self._send_email(
            obj_data={
                "email": account.email,
                "template_name": "account_temporal_password.html",
                "metadata": {
                    "user_id": str(account.id),
                    "username": account.email,
                    "password": obj_data.get("password"),
                    "subject": "Account Temporal Password",
                },
            }
        )
        return account

    def verify_email(self, token: str, **kwargs) -> str:
        try:
            return self.verify_user_email(
                object_repository=self.user_account_repository, token=token
            )
        except AppException.NotFoundException:
            return self.verify_user_email(
                object_repository=self.business_user_repository, token=token
            )

    def verify_phone(self, phone: str, otp: str, **kwargs) -> dict:
        try:
            return self.verify_user_phone(
                object_repository=self.user_account_repository, phone=phone, otp=otp
            )
        except AppException.NotFoundException:
            return self.verify_user_phone(
                object_repository=self.business_user_repository, phone=phone, otp=otp
            )

    def send_email_verification_link(
        self, auth_user: dict, verification_url: str
    ) -> Union[UserAccountModel, BusinessUserModel]:
        try:
            return self.send_user_verification_link(
                object_repository=self.user_account_repository,
                user_id=auth_user.get("id"),
                verification_url=verification_url,
            )
        except AppException.NotFoundException:
            return self.send_user_verification_link(
                object_repository=self.business_user_repository,
                user_id=auth_user.get("id"),
                verification_url=verification_url,
            )

    def setup_avatar(self, auth_user: dict, file: UploadFile) -> dict:
        try:
            return self.setup_user_avatar(
                object_repository=self.user_account_repository,
                user_id=auth_user.get("id"),
                file=file,
            )
        except AppException.NotFoundException:
            return self.setup_user_avatar(
                object_repository=self.business_user_repository,
                user_id=auth_user.get("id"),
                file=file,
            )

    def login(self, obj_data: dict) -> dict:
        try:
            return self.user_login(
                object_repository=self.user_account_repository,
                filter_param={
                    "email": obj_data.get("email"),
                    "type": AccountTypeEnum.business.value,
                },
                password=obj_data.get("password"),
            )
        except AppException.NotFoundException:
            return self.user_login(
                object_repository=self.business_user_repository,
                filter_param={
                    "email": obj_data.get("email"),
                    "type": AccountTypeEnum.business.value,
                },
                password=obj_data.get("password"),
            )

    def refresh_token(self, obj_data: dict) -> dict:
        try:
            return self.refresh_access_token(
                object_repository=self.user_account_repository,
                user_id=obj_data.get("id"),
                token=obj_data.get("refresh_token"),
            )
        except AppException.NotFoundException:
            return self.refresh_access_token(
                object_repository=self.business_user_repository,
                user_id=obj_data.get("id"),
                token=obj_data.get("refresh_token"),
            )

    def user_profile(self, auth_user: dict) -> BusinessUserModel:
        return self.business_user_repository.find_by_id(obj_id=auth_user.get("id"))

    def admin_profile(self, auth_user: dict) -> BusinessUserModel:
        return self.user_account_repository.find_by_id(obj_id=auth_user.get("id"))

    def generate_api_key(self, auth_user: dict) -> dict:
        return self.generate_user_api_key(user_id=auth_user.get("id"))

    def get_account_by_api_key(self, api_key: str) -> UserAccountModel:
        return self.get_user_by_api_key(api_key)

    def toggle_api_key_status(self, auth_user: dict) -> dict:
        return self.toggle_user_api_key_status(user_id=auth_user.get("id"))

    def reset_password_request(self, email: str) -> dict:
        try:
            return self.reset_user_password_request(
                object_repository=self.user_account_repository, email=email
            )
        except AppException.NotFoundException:
            return self.reset_user_password_request(
                object_repository=self.business_user_repository, email=email
            )

    def reset_temporal_password(self, obj_data: dict) -> dict:
        try:
            return self.reset_user_temporal_password(
                object_repository=self.user_account_repository,
                filter_params={"email": obj_data.get("email")},
                temp_password=obj_data.get("temporal_password"),
                new_password=obj_data.get("new_password"),
            )
        except AppException.NotFoundException:
            return self.reset_user_temporal_password(
                object_repository=self.business_user_repository,
                filter_params={"email": obj_data.get("email")},
                temp_password=obj_data.get("temporal_password"),
                new_password=obj_data.get("new_password"),
            )

    def reset_password(self, obj_data: dict) -> dict:
        try:
            return self.reset_user_password(
                object_repository=self.user_account_repository,
                user_id=obj_data.get("id"),
                new_password=obj_data.get("new_password"),
                sec_code=obj_data.get("sec_code"),
            )
        except AppException.NotFoundException:
            return self.reset_user_password(
                object_repository=self.business_user_repository,
                user_id=obj_data.get("id"),
                new_password=obj_data.get("new_password"),
                sec_code=obj_data.get("sec_code"),
            )

    def change_password_request(self, auth_user: dict) -> dict:
        try:
            return self.change_user_password_request(
                object_repository=self.user_account_repository,
                user_id=auth_user.get("id"),
            )
        except AppException.NotFoundException:
            return self.change_user_password_request(
                object_repository=self.business_user_repository,
                user_id=auth_user.get("id"),
            )

    def change_password(self, auth_user: dict, obj_data: dict) -> dict:
        try:
            return self.change_user_password(
                object_repository=self.user_account_repository,
                user_id=auth_user.get("id"),
                old_password=obj_data.get("old_password"),
                new_password=obj_data.get("new_password"),
                sec_code=obj_data.get("sec_code"),
            )
        except AppException.NotFoundException:
            return self.change_user_password(
                object_repository=self.business_user_repository,
                user_id=auth_user.get("id"),
                old_password=obj_data.get("old_password"),
                new_password=obj_data.get("new_password"),
                sec_code=obj_data.get("sec_code"),
            )

    def deactivate_user_account(self, auth_user: dict, account_id: str) -> None:
        self.deactivate_user(
            object_repository=self.business_user_repository, user_id=account_id
        )
        return None

    def deactivate_admin_account(self, auth_user: dict, account_id: str) -> None:
        account = self.deactivate_user(
            object_repository=self.user_account_repository, user_id=account_id
        )
        business_users: [BusinessUserModel] = self.business_user_repository.find_all(
            filter_param={"business_id": account.id}
        )
        for user in business_users:
            self.deactivate_user(
                object_repository=self.business_user_repository, user_id=user.id
            )
        return None

    def send_one_time_password(self, obj_data: dict) -> dict:
        try:
            return self.send_user_otp(
                object_repository=self.user_account_repository,
                phone=obj_data.get("phone"),
                email=obj_data.get("email"),
            )
        except AppException.NotFoundException:
            return self.send_user_otp(
                object_repository=self.business_user_repository,
                phone=obj_data.get("phone"),
                email=obj_data.get("email"),
            )

    def confirm_one_time_password(self, obj_data: dict) -> dict:
        return self.confirm_user_otp(
            user_id=obj_data.get("id"), otp_code=obj_data.get("otp_code")
        )
