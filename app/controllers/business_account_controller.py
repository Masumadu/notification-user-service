import mimetypes
import os
import secrets
import uuid
from datetime import datetime, timedelta
from random import choices
from string import digits
from typing import List
from app.utils import remove_none_fields
from fastapi import UploadFile
from fastapi_pagination import Params
from fastapi_pagination.ext.sqlalchemy import paginate
from jinja2 import Environment as Jinja2Environment
from jinja2 import FileSystemLoader
from quantum_notify_auth.util import encrypt_string

from app import constants
from app.core.exceptions import AppException, HTTPException
from app.core.notifications import Notifier
from app.enums import AccountRoleEnum, AccountStatusEnum, AccountTypeEnum
from app.models import BusinessAccountModel, BusinessUserModel, UserAccountModel
from app.notifications import EmailNotificationHandler, SMSNotificationHandler
from app.repositories import (
    AccountRoleRepository,
    BusinessAccountRepository,
    BusinessUserRepository,
    IndividualAccountRepository,
    ObjectStorageLogRepository,
    RoleRepository,
    UserAccountRepository,
)
from app.services import KeycloakAuthService, ObjectStorageService
from app.utils import (
    create_directory,
    decode_token,
    file_exist,
    generate_token,
    validate_phone_number,
)
from config import settings

EMAIL_TEMPLATE_DIR = "templates/email"


class BusinessAccountController(Notifier):
    def __init__(
        self,
        user_account_repository: UserAccountRepository,
        individual_account_repository: IndividualAccountRepository,
        business_account_repository: BusinessAccountRepository,
        role_repository: RoleRepository,
        account_role_repository: AccountRoleRepository,
        keycloak_auth_service: KeycloakAuthService,
        object_storage_service: ObjectStorageService,
        object_storage_log_repository: ObjectStorageLogRepository,
        business_user_repository: BusinessUserRepository,
    ):
        self.user_account_repository = user_account_repository
        self.individual_account_repository = individual_account_repository
        self.business_account_repository = business_account_repository
        self.role_repository = role_repository
        self.account_role_repository = account_role_repository
        self.keycloak_auth_service = keycloak_auth_service
        self.object_storage_service = object_storage_service
        self.object_storage_log_repository = object_storage_log_repository
        self.business_user_repository = business_user_repository
        self.jinja2_environment = Jinja2Environment(
            loader=FileSystemLoader(
                searchpath=create_directory(
                    path=settings.upload_directory, dir_name=EMAIL_TEMPLATE_DIR
                )
            )
        )

    def get_business_accounts(self, page_params: Params, business_id: str) -> paginate:
        assert page_params, constants.ASSERT_OBJECT_IS_NULL

        if business_id:
            try:
                return self.business_account_repository.find_by_id(business_id)
            except AppException.NotFoundException:
                raise AppException.NotFoundException(
                    error_message="business account not found"
                )
        return self.business_account_repository.index(
            page_params=page_params, paginate_data=True
        )

    def get_business_users(
        self, page_params: Params, business_id: str, user_id: str
    ) -> paginate:
        assert business_id, constants.ASSERT_OBJECT_IS_NULL
        assert page_params, constants.ASSERT_OBJECT_IS_NULL
        try:
            self.business_account_repository.find_by_id(business_id)
            if user_id:
                return self.business_user_repository.find_all(
                    filter_param={"id": user_id},
                    paginate_data=True,
                    page_params=page_params
                )
            return self.business_user_repository.find_all(
                filter_param={"business_id": business_id},
                paginate_data=True,
                page_params=page_params
            )
        except AppException.NotFoundException:
            raise AppException.NotFoundException(
                error_message="business account not found"
            )

    def get_business_admin(self, business_id: str) -> paginate:
        assert business_id, constants.ASSERT_OBJECT_IS_NULL

        try:
            business = self.business_account_repository.find_by_id(business_id)
            try:
                return self.user_account_repository.find_by_id(business.user_id)
            except AppException.NotFoundException:
                raise AppException.BadRequestException(
                    error_message="admin account not found"
                )
        except AppException.NotFoundException:
            raise AppException.BadRequestException(
                error_message="business account not found"
            )

    def register_business(self, obj_data: dict, auth_user: dict = None):
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL

        if auth_user:
            try:
                account_role = self.account_role_repository.find(
                    filter_param={"user_account_id": auth_user.get("id")}
                )
                obj_data.update(
                    {
                        "created_by": auth_user.get("id"),
                        "updated_by": auth_user.get("id"),
                    }
                )
                if account_role.role.name == AccountRoleEnum.super_admin:
                    obj_data.update(
                        {
                            "approved": True,
                            "approved_by": auth_user.get("id"),
                            "approved_at": datetime.utcnow(),
                        }
                    )
            except AppException.NotFoundException:
                raise AppException.BadRequestException(
                    error_message="account role not found"
                )
        return self.business_account_repository.create(obj_in=obj_data)

    def business_registration_approval(
        self, auth_user: dict, obj_data: dict
    ) -> UserAccountModel:
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL
        assert isinstance(auth_user, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert auth_user, constants.ASSERT_OBJECT_IS_NULL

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
        try:
            return self.business_account_repository.update_by_id(
                obj_id=obj_data.get("business_id"), obj_in=obj_data
            )
        except AppException.NotFoundException:
            raise AppException.NotFoundException(
                error_message="business account not found"
            )

    def create_business_admin_account(
        self, auth_user: dict, business_id: str, obj_data: dict, verification_url: str
    ) -> UserAccountModel:
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL
        assert business_id, constants.ASSERT_OBJECT_IS_NULL
        assert isinstance(auth_user, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert auth_user, constants.ASSERT_OBJECT_IS_NULL
        assert verification_url, constants.ASSERT_OBJECT_IS_NULL

        try:
            business = self.business_account_repository.find_by_id(business_id)
            if business.user_id:
                raise AppException.BadRequestException(
                    error_message="admin account already exists"
                )
            if not business.approved:
                raise AppException.BadRequestException(
                    error_message="business awaiting approval"
                )
            account = self.user_account_repository.create(
                obj_in={
                    "phone": obj_data.get("phone"),
                    "email": obj_data.get("email"),
                    "password": obj_data.get("password"),
                    "temporal_password": True,
                    "type": AccountTypeEnum.business,
                }
            )
            self._assign_role(
                auth_id=account.id,
                role=AccountRoleEnum.admin,
                user_account_id=account.id,
            )
            auth_user: dict = self.keycloak_auth_service.create_user(
                obj_data={
                    "username": str(account.id),
                    "password": obj_data.get("password"),
                }
            )
            self.business_account_repository.update_by_id(
                obj_id=business_id, obj_in={"user_id": account.id}
            )
            token = generate_token(
                payload={
                    "id": str(account.id),
                    "exp": datetime.utcnow() + timedelta(minutes=5),
                }
            )
            self.send_one_time_password(obj_data={"phone": account.phone})
            self._send_email(
                obj_data={
                    "email": account.email,
                    "template_name": "email_verification.html",
                    "metadata": {
                        "user_id": str(account.id),
                        "email": account.email,
                        "verification_link": f"{verification_url}?token={token}",
                        "subject": "Verify Account Email",
                    },
                }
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
            return self.user_account_repository.update_by_id(
                obj_id=str(account.id), obj_in={"auth_provider_id": auth_user.get("id")}
            )
        except AppException.NotFoundException:
            raise AppException.NotFoundException(error_message="business does not exist")

    def create_business_user_account(
        self, auth_user: dict, business_id: str, obj_data: dict, verification_url: str
    ) -> UserAccountModel:
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL
        assert business_id, constants.ASSERT_OBJECT_IS_NULL
        assert isinstance(auth_user, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert auth_user, constants.ASSERT_OBJECT_IS_NULL
        assert verification_url, constants.ASSERT_OBJECT_IS_NULL

        try:
            self.business_account_repository.find_by_id(business_id)
            business_users = self.business_user_repository.find_all(
                filter_param={"business_id": business_id}
            )
            if len(business_users) == 2:
                raise AppException.BadRequestException(
                    error_message="business user account limit reached"
                )
            account = self.business_user_repository.create(
                obj_in={
                    "business_id": business_id,
                    "phone": obj_data.get("phone"),
                    "email": obj_data.get("email"),
                    "password": obj_data.get("password"),
                    "temporal_password": True,
                    "type": AccountTypeEnum.business,
                }
            )
            self._assign_role(
                auth_id=account.id,
                business_user_id=account.id,
                role=AccountRoleEnum.user,
            )
            auth_user: dict = self.keycloak_auth_service.create_user(
                obj_data={
                    "username": str(account.id),
                    "password": obj_data.get("password"),
                }
            )
            token = generate_token(
                payload={
                    "id": str(account.id),
                    "exp": datetime.utcnow() + timedelta(minutes=5),
                }
            )
            self.send_one_time_password(obj_data={"phone": account.phone})
            self._send_email(
                obj_data={
                    "email": account.email,
                    "template_name": "email_verification.html",
                    "metadata": {
                        "user_id": str(account.id),
                        "email": account.email,
                        "verification_link": f"{verification_url}?token={token}",
                        "subject": "Verify Account Email",
                    },
                }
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
            return self.business_user_repository.update_by_id(
                obj_id=str(account.id), obj_in={"auth_provider_id": auth_user.get("id")}
            )
        except AppException.NotFoundException:
            raise AppException.NotFoundException(
                error_message="business account not found"
            )

    def verify_email(self, token: str, **kwargs) -> str:
        assert token, constants.ASSERT_OBJECT_IS_NULL

        try:
            payload: dict = decode_token(token)
            try:
                account: UserAccountModel = self.user_account_repository.update_by_id(
                    obj_id=payload.get("id"), obj_in={"is_email_verified": True}
                )
            except AppException.NotFoundException:
                try:
                    account: BusinessUserModel = (
                        self.business_user_repository.update_by_id(
                            obj_id=payload.get("id"), obj_in={"is_email_verified": True}
                        )
                    )
                except AppException.NotFoundException:
                    raise AppException.NotFoundException(
                        error_message="account not found"
                    )
            response_template = file_exist(
                path=f"{settings.upload_directory}/{EMAIL_TEMPLATE_DIR}",
                file_name="email_verification_success.html",
            )
            template = self.jinja2_environment.get_template(name=response_template)
            return template.render(email=account.email)
        except AppException.BadRequestException:
            response_template = file_exist(
                path=f"{settings.upload_directory}/{EMAIL_TEMPLATE_DIR}",
                file_name="expired_email_verification.html",
            )
            template = self.jinja2_environment.get_template(name=response_template)
            return template.render()

    def verify_phone(self, phone: str, otp: str, **kwargs) -> dict:
        assert otp, constants.ASSERT_OBJECT_IS_NULL
        assert phone, constants.ASSERT_OBJECT_IS_NULL

        try:
            account: UserAccountModel = self.user_account_repository.find(
                filter_param={"phone": validate_phone_number(phone)}
            )
        except AppException.NotFoundException:
            try:
                account: BusinessUserModel = self.business_user_repository.find(
                    filter_param={"phone": validate_phone_number(phone)}
                )
            except AppException.NotFoundException:
                raise AppException.NotFoundException(
                    error_message="account does not exist"
                )
        result = self.confirm_one_time_password(
            obj_data={"id": account.id, "otp_code": otp}
        )
        self._confirm_sec_code(user_id=result.get("id"), sec_code=result.get("sec_code"))
        if hasattr(account, "business_id"):
            self.business_user_repository.update_by_id(
                obj_id=str(account.id), obj_in={"is_phone_verified": True}
            )
        else:
            self.user_account_repository.update_by_id(
                obj_id=str(account.id), obj_in={"is_phone_verified": True}
            )
        return {"id": account.id}

    def send_email_verification_link(
        self, auth_user: dict, verification_url: str
    ) -> UserAccountModel:
        assert isinstance(auth_user, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert auth_user, constants.ASSERT_OBJECT_IS_NULL
        assert verification_url, constants.ASSERT_OBJECT_IS_NULL

        try:
            account: UserAccountModel = self.user_account_repository.find_by_id(
                obj_id=auth_user.get("id")
            )
        except AppException.NotFoundException:
            try:
                account: BusinessUserModel = self.business_user_repository.find_by_id(
                    obj_id=auth_user.get("id")
                )
            except AppException.NotFoundException:
                raise AppException.NotFoundException(error_message="account not found")
        if account.is_email_verified:
            raise AppException.BadRequestException(error_message="email already verified")
        token = generate_token(
            payload={
                "id": str(account.id),
                "exp": datetime.utcnow() + timedelta(minutes=5),
            }
        )
        self._send_email(
            obj_data={
                "email": account.email,
                "template_name": "email_verification.html",
                "metadata": {
                    "user_id": str(account.id),
                    "email": account.email,
                    "verification_link": f"{verification_url}/{token}",
                    "subject": "Verify Account Email",
                },
            }
        )
        return account

    def setup_profile_avatar(self, auth_user: dict, file: UploadFile) -> dict:
        assert file, constants.ASSERT_OBJECT_IS_NULL
        assert isinstance(auth_user, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert auth_user, constants.ASSERT_OBJECT_IS_NULL

        obj_storage_key = f"{auth_user.get('id')}/{uuid.uuid4()}"
        _, content_type = self._validate_extension(
            file=file, allowed_extensions=["jpg", "png", "jpeg"]
        )
        self._validate_file_size(file=file, allowed_size_in_mb=5)
        self.object_storage_service.upload(key=obj_storage_key, file=file.file)
        self.object_storage_log_repository.create(
            obj_in={
                "user_id": auth_user.get("id"),
                "bucket": settings.object_storage_bucket,
                "key": obj_storage_key,
                "name": file.filename,
                "description": "account profile picture",
                "content_type": content_type,
                "created_by": auth_user.get("id"),
                "updated_by": auth_user.get("id"),
            }
        )
        try:
            result = self.user_account_repository.update_by_id(
                obj_id=auth_user.get("id"), obj_in={"avatar_id": obj_storage_key}
            )
        except AppException.NotFoundException:
            try:
                result = self.business_user_repository.update_by_id(
                    obj_id=auth_user.get("id"), obj_in={"avatar_id": obj_storage_key}
                )
            except AppException.NotFoundException:
                raise AppException.NotFoundException(
                    error_message="account does not exist"
                )
        result.avatar_id = self.object_storage_service.pre_signed_get(
            key=obj_storage_key
        )
        return result

    # noinspection PyMethodMayBeStatic
    def _validate_extension(self, allowed_extensions: List[str], file: UploadFile):
        assert file, constants.ASSERT_OBJECT_IS_NULL
        assert isinstance(allowed_extensions, list), constants.ASSERT_OBJECT_IS_NULL
        assert allowed_extensions, constants.ASSERT_OBJECT_IS_NULL

        file_extension = file.filename.split(".")[-1]
        if not file_extension:
            # reminder: use the content_type to determine the file extension
            guessed_extension = mimetypes.guess_extension(file.content_type)
            file_extension = guessed_extension[1:] if guessed_extension else None
        if file_extension not in allowed_extensions:
            raise AppException.BadRequestException(error_message="file not allowed")
        return file_extension, file.content_type

    # noinspection PyMethodMayBeStatic
    def _validate_file_size(self, allowed_size_in_mb: int, file: UploadFile):
        assert allowed_size_in_mb, constants.ASSERT_OBJECT_IS_NULL
        assert file, constants.ASSERT_OBJECT_IS_NULL

        # reminder: get the file size (in bytes)
        file_size = os.fstat(file.file.fileno()).st_size
        if file_size > allowed_size_in_mb * 1024 * 1024:
            raise AppException.BadRequestException(error_message="file too large")
        return file_size

    def account_login(self, obj_data: dict) -> dict:
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL

        email: str = obj_data.get("email")
        password: str = obj_data.get("password")
        try:
            user_account: UserAccountModel = self.user_account_repository.find(
                filter_param={"email": email, "type": AccountTypeEnum.business.value}
            )
        except AppException.NotFoundException:
            try:
                user_account: BusinessUserModel = self.business_user_repository.find(
                    filter_param={"email": email, "type": AccountTypeEnum.business.value}
                )
            except AppException.NotFoundException:
                raise AppException.BadRequestException(
                    error_message="invalid credentials"
                )
        self._deny_temporal_password(account=user_account)
        if not user_account.verify_password(password):
            raise AppException.BadRequestException(error_message="invalid credentials")
        self._verify_account_status(account=user_account)
        result: dict = self.keycloak_auth_service.get_token(
            obj_data={"username": user_account.id, "password": password}
        )
        if hasattr(user_account, "business_id"):
            self.business_user_repository.update_by_id(
                obj_id=str(user_account.id),
                obj_in={
                    "last_active": datetime.utcnow(),
                    "status": AccountStatusEnum.active,
                },
            )
        else:
            self.user_account_repository.update_by_id(
                obj_id=str(user_account.id),
                obj_in={
                    "last_active": datetime.utcnow(),
                    "status": AccountStatusEnum.active,
                },
            )
        result["id"] = user_account.id
        return result

    def _deny_temporal_password(self, account: UserAccountModel):
        if account.temporal_password:
            raise AppException.BadRequestException(
                error_message="can't login with temporal password"
            )

    def _verify_account_status(self, account: UserAccountModel):
        if account.status not in [
            AccountStatusEnum.inactive,
            AccountStatusEnum.active,
        ]:
            raise AppException.BadRequestException(
                error_message=f"account is {account.status.value}"
            )

    def refresh_access_token(self, obj_data: dict) -> dict:
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL

        user_id: str = obj_data.get("id")
        try:
            self.user_account_repository.find_by_id(user_id)
        except AppException.NotFoundException:
            try:
                self.business_user_repository.find_by_id(user_id)
            except AppException.NotFoundException:
                raise AppException.NotFoundException(
                    error_message="account does not exist"
                )
        result: dict = self.keycloak_auth_service.refresh_token(
            refresh_token=obj_data.get("refresh_token")
        )
        result["id"] = user_id
        return result

    def business_user_profile(self, auth_user: dict) -> BusinessUserModel:
        assert isinstance(auth_user, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert auth_user, constants.ASSERT_OBJECT_IS_NULL

        try:
            return self.business_user_repository.find_by_id(obj_id=auth_user.get("id"))
        except AppException.NotFoundException:
            raise AppException.NotFoundException(error_message="account does not exist")

    def business_admin_profile(self, auth_user: dict) -> BusinessUserModel:
        assert isinstance(auth_user, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert auth_user, constants.ASSERT_OBJECT_IS_NULL

        try:
            return self.user_account_repository.find_by_id(obj_id=auth_user.get("id"))
        except AppException.NotFoundException:
            raise AppException.NotFoundException(error_message="account does not exist")

    def generate_api_key(self, auth_user: dict) -> dict:
        assert isinstance(auth_user, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert auth_user, constants.ASSERT_OBJECT_IS_NULL

        key = secrets.token_urlsafe(32)
        _, _, encrypted_string = encrypt_string(key)
        user_id = auth_user.get("preferred_username")
        try:
            account = self.user_account_repository.find_by_id(user_id)
            result: UserAccountModel = self.user_account_repository.update_by_id(
                obj_id=str(account.id),
                obj_in={
                    "api_key": UserAccountModel.hash_apikey(value=key),
                    "api_key_enabled": True,
                },
            )
            self.user_account_repository.cache_object(
                obj_in=result, key=encrypted_string
            )
            return {"key": key}
        except AppException.NotFoundException:
            raise AppException.NotFoundException(error_message="account not found")

    def get_account_by_api_key(self, api_key: str) -> UserAccountModel:
        assert api_key, constants.ASSERT_OBJECT_IS_NULL

        try:
            _, _, encrypted_string = encrypt_string(api_key)
            result = self.user_account_repository.find(
                filter_param={"api_key": UserAccountModel.hash_apikey(value=api_key)}
            )
            self.user_account_repository.cache_object(
                obj_in=result, key=encrypted_string
            )
            return result
        except AppException.NotFoundException:
            raise AppException.NotFoundException(error_message="account not found")

    def toggle_api_key_status(self, auth_user: dict) -> dict:
        assert isinstance(auth_user, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert auth_user, constants.ASSERT_OBJECT_IS_NULL

        try:
            user_account: UserAccountModel = self.user_account_repository.find_by_id(
                obj_id=auth_user.get("id")
            )
            if not user_account.api_key:
                raise AppException.BadRequestException(
                    error_message="apikey not available"
                )
            api_status = not user_account.api_key_enabled
            self.user_account_repository.update_by_id(
                obj_id=str(user_account.id), obj_in={"api_key_enabled": api_status}
            )
            return {"enabled": api_status}
        except AppException.NotFoundException:
            raise AppException.NotFoundException(error_message="account not found")

    def reset_password_request(self, email: str) -> dict:
        assert email, constants.ASSERT_OBJECT_IS_NULL

        try:
            account: UserAccountModel = self.user_account_repository.find(
                filter_param={"email": email}
            )
        except AppException.NotFoundException:
            try:
                account: BusinessUserModel = self.business_user_repository.find(
                    filter_param={"email": email}
                )
            except AppException.NotFoundException:
                raise AppException.NotFoundException(error_message="account not found")
        self.send_one_time_password(obj_data={"email": email})
        return {"id": account.id}

    def reset_temporal_password(self, obj_data: dict) -> dict:
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL

        email: str = obj_data.get("email")
        temporal_password: str = obj_data.get("temporal_password")
        new_password: str = obj_data.get("new_password")
        try:
            account: UserAccountModel = self.user_account_repository.find(
                filter_param={"email": email}
            )
        except AppException.NotFoundException:
            try:
                account: BusinessUserModel = self.business_user_repository.find(
                    filter_param={"email": email}
                )
            except AppException.NotFoundException:
                raise AppException.BadRequestException(
                    error_message="invalid credentials"
                )
        if not account.temporal_password:
            raise AppException.BadRequestException(
                error_message="temporal password not set"
            )
        if not account.verify_password(temporal_password):
            raise AppException.BadRequestException(error_message="invalid credential")
        if hasattr(account, "business_id"):
            self.business_user_repository.update_by_id(
                obj_id=str(account.id),
                obj_in={"password": new_password, "temporal_password": False},
            )
        else:
            self.user_account_repository.update_by_id(
                obj_id=str(account.id),
                obj_in={"password": new_password, "temporal_password": False},
            )
        self.keycloak_auth_service.change_password(
            data={"username": str(account.id), "new_password": new_password}
        )
        return {"id": account.id}

    def reset_password(self, obj_data: dict) -> dict:
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL

        user_id: str = obj_data.get("id")
        new_password: str = obj_data.get("new_password")
        sec_code: str = obj_data.get("sec_code")
        try:
            account: UserAccountModel = self.user_account_repository.find_by_id(user_id)
        except AppException.NotFoundException:
            try:
                account: BusinessUserModel = self.business_user_repository.find_by_id(
                    obj_id=user_id
                )
            except AppException.NotFoundException:
                raise AppException.NotFoundException(error_message="account not found")
        self._confirm_sec_code(user_id=user_id, sec_code=sec_code)
        if hasattr(account, "business_id"):
            self.business_user_repository.update_by_id(
                obj_id=str(account.id), obj_in={"password": new_password}
            )
        else:
            self.user_account_repository.update_by_id(
                obj_id=str(account.id), obj_in={"password": new_password}
            )
        self.keycloak_auth_service.change_password(
            data={"username": str(account.id), "new_password": new_password}
        )
        self._send_email(
            obj_data={
                "email": account.email,
                "template_name": "account_password_reset.html",
                "metadata": {
                    "user_id": str(account.id),
                    "email": account.email,
                    "subject": "Reset Account Password",
                },
            }
        )
        return {"id": account.id}

    def change_password_request(self, auth_user: dict) -> dict:
        assert isinstance(auth_user, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert auth_user, constants.ASSERT_OBJECT_IS_NULL

        try:
            account: UserAccountModel = self.user_account_repository.find_by_id(
                obj_id=auth_user.get("id")
            )
        except AppException.NotFoundException:
            try:
                account: BusinessUserModel = self.business_user_repository.find_by_id(
                    obj_id=auth_user.get("id")
                )
            except AppException.NotFoundException:
                raise AppException.NotFoundException(
                    error_message="account does not exist"
                )
        self._email_otp(user_id=str(account.id), email=account.email)
        return {"id": account.id}

    def change_password(self, auth_user: dict, obj_data: dict) -> dict:
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL
        assert isinstance(auth_user, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert auth_user, constants.ASSERT_OBJECT_IS_NULL

        user_id: str = auth_user.get("preferred_username")
        old_password: str = obj_data.get("old_password")
        new_password: str = obj_data.get("new_password")
        sec_code: str = obj_data.get("sec_code")
        try:
            account: UserAccountModel = self.user_account_repository.find_by_id(
                obj_id=user_id
            )
        except AppException.NotFoundException:
            try:
                account: BusinessUserModel = self.business_user_repository.find_by_id(
                    obj_id=user_id
                )
            except AppException.NotFoundException:
                raise AppException.NotFoundException(
                    error_message="account does not exist"
                )
        if not account.verify_password(old_password):
            raise AppException.BadRequestException(error_message="invalid credentials")
        self._confirm_sec_code(user_id=account.id, sec_code=sec_code)
        if hasattr(account, "business_id"):
            self.business_user_repository.update_by_id(
                obj_id=str(account.id), obj_in={"password": new_password}
            )
        else:
            self.user_account_repository.update_by_id(
                obj_id=str(account.id), obj_in={"password": new_password}
            )
        self.keycloak_auth_service.change_password(
            data={"username": str(account.id), "new_password": new_password}
        )
        self._send_email(
            obj_data={
                "email": account.email,
                "template_name": "account_password_reset.html",
                "metadata": {
                    "user_id": str(account.id),
                    "email": account.email,
                    "subject": "Change Account Password",
                },
            }
        )
        return {"id": account.id}

    def deactivate_user_account(self, auth_user: dict, account_id: str) -> None:
        assert isinstance(auth_user, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert auth_user, constants.ASSERT_OBJECT_IS_NULL

        try:
            account: BusinessUserModel = self.business_user_repository.update_by_id(
                obj_id=account_id, obj_in={"status": AccountStatusEnum.deactivated}
            )
            self._send_email(
                obj_data={
                    "email": account.email,
                    "template_name": "account_deactivation.html",
                    "metadata": {
                        "user_id": str(account.id),
                        "email": account.email,
                        "subject": "Account Deactivation",
                    },
                }
            )
            return None
        except AppException.NotFoundException:
            raise AppException.NotFoundException(error_message="account does not exist")

    def deactivate_admin_account(self, auth_user: dict, account_id: str) -> None:
        assert isinstance(auth_user, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert auth_user, constants.ASSERT_OBJECT_IS_NULL

        try:
            account: UserAccountModel = self.user_account_repository.update_by_id(
                obj_id=account_id, obj_in={"status": AccountStatusEnum.deactivated}
            )
            business_users: [BusinessUserModel] = self.business_user_repository.find_all(
                filter_param={"business_id": account.id}
            )
            for user in business_users:
                self.business_user_repository.update_by_id(
                    obj_id=user.id, obj_in={"status": AccountStatusEnum.deactivated}
                )
            self._send_email(
                obj_data={
                    "email": account.email,
                    "template_name": "account_deactivation.html",
                    "metadata": {
                        "user_id": str(account.id),
                        "email": account.email,
                        "subject": "Account Deactivation",
                    },
                }
            )
            return None
        except AppException.NotFoundException:
            raise AppException.NotFoundException(error_message="account does not exist")

    def send_one_time_password(self, obj_data: dict) -> dict:
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT

        filter_param: dict = remove_none_fields(obj_data)
        if not filter_param:
            raise AppException.BadRequestException(error_message="invalid otp channel")
        try:
            account: UserAccountModel = self.user_account_repository.find(filter_param)
        except AppException.NotFoundException:
            try:
                account: BusinessUserModel = self.business_user_repository.find(
                    filter_param
                )
            except AppException.NotFoundException:
                raise AppException.NotFoundException(
                    error_message="account does not exist"
                )
        if filter_param.get("phone"):
            self._sms_otp(user_id=str(account.id), phone_number=account.phone)
        if filter_param.get("email"):
            self._email_otp(user_id=str(account.id), email=account.email)
        return {"id": account.id}

    def confirm_one_time_password(self, obj_data: dict) -> dict:
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL

        otp_code: str = obj_data.get("otp_code")
        user_id: str = obj_data.get("id")
        result = self.user_account_repository.redis_service.get(
            name=constants.USER_OTP_CODE.format(user_id=user_id)
        )
        if not result:
            raise AppException.BadRequestException(error_message="otp code has expired")
        if otp_code != result and otp_code not in constants.MASTER_OTP_CODE:
            raise AppException.BadRequestException(error_message="invalid otp code")
        sec_code: str = self._create_sec_code_record(
            user_id=user_id,
            sec_code=self._generate_security_code(length=16),
            code_expiration=5,
        )
        self.user_account_repository.redis_service.delete(
            constants.USER_OTP_CODE.format(user_id=user_id)
        )
        return {"id": user_id, "sec_code": sec_code}

    def _assign_role(
        self,
        auth_id: str,
        role: AccountRoleEnum,
        user_account_id: str = None,
        business_user_id: str = None,
    ):
        try:
            role = self.role_repository.find(filter_param={"name": role})
            self.account_role_repository.create(
                obj_in={
                    "user_account_id": user_account_id,
                    "business_user_id": business_user_id,
                    "role_id": role.id,
                    "created_by": auth_id,
                    "updated_by": auth_id,
                }
            )
            return role
        except AppException.NotFoundException:
            raise AppException.BadRequestException(error_message="role does not exist")

    def _sms_otp(self, user_id: str, phone_number: str):
        assert phone_number, constants.ASSERT_OBJECT_IS_NULL
        assert user_id, constants.ASSERT_OBJECT_IS_NULL

        otp_code: str = self._generate_otp_code(length=6)
        self._create_otp_record(user_id=user_id, otp_code=otp_code, code_expiration=5)
        self._send_sms(
            obj_data={
                "phone": phone_number,
                "template_name": "account_otp_code.txt",
                "metadata": {
                    "user_id": user_id,
                    "otp": otp_code,
                },
            }
        )
        return None

    def _email_otp(self, user_id: str, email: str):
        assert email, constants.ASSERT_OBJECT_IS_NULL

        otp_code: str = self._generate_otp_code(length=6)
        self._create_otp_record(user_id=user_id, otp_code=otp_code, code_expiration=5)
        self._send_email(
            obj_data={
                "email": email,
                "template_name": "account_otp_code.html",
                "metadata": {
                    "user_id": user_id,
                    "email": email,
                    "otp": otp_code,
                    "subject": "One-Time Password (OTP) Verification",
                },
            }
        )
        return None

    def _confirm_sec_code(self, user_id: str, sec_code: str) -> str:
        assert user_id, constants.ASSERT_OBJECT_IS_NULL
        assert sec_code, constants.ASSERT_OBJECT_IS_NULL

        result = self.user_account_repository.redis_service.get(
            name=constants.USER_SEC_CODE.format(user_id=user_id)
        )
        if not result:
            raise AppException.BadRequestException(
                error_message=constants.EXC_EXPIRED_INPUT.format("security code")
            )
        if sec_code != result:
            raise AppException.BadRequestException(
                error_message=constants.EXC_INVALID_INPUT.format("security code")
            )
        self.user_account_repository.redis_service.delete(
            constants.USER_SEC_CODE.format(user_id=user_id)
        )
        return result

    def _create_otp_record(self, user_id: str, otp_code: str, code_expiration: int):
        assert user_id, constants.ASSERT_OBJECT_IS_NULL

        try:
            result = self.user_account_repository.redis_service.set(
                name=constants.USER_OTP_CODE.format(user_id=user_id),
                value=otp_code,
                ex=60 * code_expiration,
            )
        except HTTPException:
            raise AppException.InternalServerException(
                error_message="cache not available"
            )
        return result

    def _create_sec_code_record(self, user_id: str, sec_code: str, code_expiration: int):
        assert user_id, constants.ASSERT_OBJECT_IS_NULL

        try:
            result = self.user_account_repository.redis_service.get(
                name=constants.USER_SEC_CODE.format(user_id=user_id)
            )
            if not result:
                self.user_account_repository.redis_service.set(
                    name=constants.USER_SEC_CODE.format(user_id=user_id),
                    value=sec_code,
                    ex=60 * code_expiration,
                )
                return sec_code
            return result
        except HTTPException:
            raise AppException.InternalServerException(
                error_message="cache not available"
            )

    def _generate_otp_code(self, length: int) -> str:
        assert length, constants.ASSERT_OBJECT_IS_NULL

        return "".join(choices(digits, k=length))

    # noinspection PyMethodMayBeStatic
    def _generate_security_code(self, length: int) -> str:
        assert length, constants.ASSERT_OBJECT_IS_NULL

        return secrets.token_urlsafe(length)

    def _send_sms(self, obj_data: dict):
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT
        self.notify(
            SMSNotificationHandler(
                recipients=[obj_data.get("phone")],
                template_name=obj_data.get("template_name"),
                metadata=obj_data.get("metadata"),
            )
        )
        return None

    def _send_email(self, obj_data: dict):
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT

        self.notify(
            EmailNotificationHandler(
                recipients=[obj_data.get("email")],
                template_name=obj_data.get("template_name"),
                plain_text=None,
                metadata=obj_data.get("metadata"),
            )
        )
        return None
