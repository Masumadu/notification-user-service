import mimetypes
import os
import secrets
import uuid
from datetime import datetime, timedelta
from random import choices
from string import digits
from typing import List

from fastapi import UploadFile
from jinja2 import Environment as Jinja2Environment
from jinja2 import FileSystemLoader
from quantum_notify_auth.util import AccountStatusEnum, encrypt_string

from app.core.exceptions import AppException
from app.core.repository import SQLBaseRepository
from app.models import UserAccountModel
from app.notifications import SMSNotificationHandler
from app.repositories import (
    AccountRoleRepository,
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
    hash_apikey,
    remove_none_fields,
    validate_phone_number,
)
from config import settings

from .role_controller import RoleController

EMAIL_TEMPLATE_DIR = "templates/email"


class UserManagementController(RoleController):
    otp_code_key = "{user_id}_otp_code"
    sec_code_key = "{user_id}_sec_code"

    def __init__(
        self,
        user_account_repository: UserAccountRepository,
        role_repository: RoleRepository,
        account_role_repository: AccountRoleRepository,
        keycloak_auth_service: KeycloakAuthService,
        object_storage_service: ObjectStorageService,
        object_storage_log_repository: ObjectStorageLogRepository,
    ):
        self.user_account_repository = user_account_repository
        self.account_role_repository = account_role_repository
        self.keycloak_auth_service = keycloak_auth_service
        self.object_storage_service = object_storage_service
        self.object_storage_log_repository = object_storage_log_repository
        self.role_repository = role_repository
        self.jinja2_environment = Jinja2Environment(
            loader=FileSystemLoader(
                searchpath=create_directory(
                    path=settings.upload_directory, dir_name=EMAIL_TEMPLATE_DIR
                )
            )
        )
        super().__init__(
            role_repository=self.role_repository,
            account_role_repository=self.account_role_repository,
            user_account_repository=self.user_account_repository,
        )

    def create_user(self, object_repository: SQLBaseRepository, user_data: dict):
        user = object_repository.create(obj_in=user_data)
        iam_user: dict = self.keycloak_auth_service.create_user(
            obj_data={"username": str(user.id), "password": user_data.get("password")}
        )
        return object_repository.update_by_id(
            obj_id=str(user.id), obj_in={"auth_provider_id": iam_user.get("id")}
        )

    def verify_user_email(self, object_repository: SQLBaseRepository, token: str) -> str:
        try:
            payload: dict = decode_token(token)
            user = object_repository.update_by_id(
                obj_id=payload.get("id"), obj_in={"is_email_verified": True}
            )
            response_template = file_exist(
                path=f"{settings.upload_directory}/{EMAIL_TEMPLATE_DIR}",
                file_name="email_verification_success.html",
            )
            template = self.jinja2_environment.get_template(name=response_template)
            return template.render(email=user.email)
        except AppException.BadRequestException:
            response_template = file_exist(
                path=f"{settings.upload_directory}/{EMAIL_TEMPLATE_DIR}",
                file_name="expired_email_verification.html",
            )
            template = self.jinja2_environment.get_template(name=response_template)
            return template.render()

    def verify_user_phone(
        self, object_repository: SQLBaseRepository, phone: str, otp: str
    ) -> dict:
        user: UserAccountModel = object_repository.find(
            filter_param={"phone": validate_phone_number(phone)}
        )
        result = self.confirm_user_otp(user_id=str(user.id), otp_code=otp)
        self._confirm_sec_code(user_id=result.get("id"), sec_code=result.get("sec_code"))
        object_repository.update_by_id(
            obj_id=str(user.id), obj_in={"is_phone_verified": True}
        )
        return {"id": user.id}

    def send_user_verification_link(
        self, object_repository: SQLBaseRepository, user_id: str, verification_url: str
    ):
        user = object_repository.find_by_id(user_id)
        if user.is_email_verified:
            raise AppException.BadRequestException(
                error_message="email already verified"
            )
        token = generate_token(
            payload={
                "id": str(user.id),
                "exp": datetime.utcnow() + timedelta(minutes=5),
            }
        )
        self._send_email(
            obj_data={
                "email": user.email,
                "template_name": "email_verification.html",
                "metadata": {
                    "user_id": str(user.id),
                    "email": user.email,
                    "verification_link": f"{verification_url}?token={token}",
                    "subject": "Verify Account Email",
                },
            }
        )
        return user

    def setup_user_avatar(
        self, object_repository: SQLBaseRepository, user_id: str, file: UploadFile
    ):
        obj_storage_key = f"{user_id}/{uuid.uuid4()}"
        _, content_type = self._validate_extension(
            file=file, allowed_extensions=["jpg", "png", "jpeg"]
        )
        self._validate_file_size(file=file, allowed_size_in_mb=5)
        self.object_storage_service.upload(key=obj_storage_key, file=file.file)
        self.object_storage_log_repository.create(
            obj_in={
                "user_id": user_id,
                "bucket": settings.object_storage_bucket,
                "key": obj_storage_key,
                "name": file.filename,
                "description": "account profile picture",
                "content_type": content_type,
                "created_by": user_id,
                "updated_by": user_id,
            }
        )
        user = object_repository.update_by_id(
            obj_id=user_id, obj_in={"avatar_id": obj_storage_key}
        )
        user.avatar_id = self.object_storage_service.pre_signed_get(key=obj_storage_key)
        return user

    # noinspection PyMethodMayBeStatic
    def _validate_extension(self, allowed_extensions: List[str], file: UploadFile):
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
        # reminder: get the file size (in bytes)
        file_size = os.fstat(file.file.fileno()).st_size
        if file_size > allowed_size_in_mb * 1024 * 1024:
            raise AppException.BadRequestException(error_message="file too large")
        return file_size

    def user_login(
        self, object_repository: SQLBaseRepository, filter_param: dict, password: str
    ) -> dict:
        try:
            user = object_repository.find(filter_param)
        except AppException.NotFoundException:
            raise AppException.BadRequestException(error_message="invalid credentials")
        self._deny_temporal_password(account=user)
        if not user.verify_password(password):
            raise AppException.BadRequestException(error_message="invalid credentials")
        self._verify_account_status(account=user)
        iam_data: dict = self.keycloak_auth_service.get_token(
            obj_data={"username": user.id, "password": password}
        )
        iam_data["id"] = user.id
        return iam_data

    def _deny_temporal_password(self, account: UserAccountModel):
        if account.temporal_password:
            raise AppException.BadRequestException(
                error_message="can't login with temporal password"
            )

    def _verify_account_status(self, account: UserAccountModel):
        if account.status not in [AccountStatusEnum.inactive, AccountStatusEnum.active]:
            raise AppException.BadRequestException(
                error_message=f"account is {account.status.value}"
            )

    def refresh_access_token(
        self, object_repository: SQLBaseRepository, user_id: str, token: str
    ) -> dict:
        object_repository.find_by_id(user_id)
        iam_data: dict = self.keycloak_auth_service.refresh_token(refresh_token=token)
        iam_data["id"] = user_id
        return iam_data

    def generate_user_api_key(
        self, user_id: str, object_repository: SQLBaseRepository = None
    ) -> dict:
        key = "".join(
            char for char in secrets.token_urlsafe(32) if char not in ["-", "_"]
        )
        _, _, encrypted_string = encrypt_string(key)
        user_repository = object_repository or self.user_account_repository
        user = user_repository.find_by_id(user_id)
        result: UserAccountModel = user_repository.update_by_id(
            obj_id=str(user.id),
            obj_in={
                "api_key": hash_apikey(value=key),
                "api_key_enabled": True,
            },
        )
        user_repository.cache_object(obj_in=result, key=encrypted_string)
        return {"key": key}

    def get_user_by_api_key(
        self, api_key: str, object_repository: SQLBaseRepository = None
    ):
        _, _, encrypted_string = encrypt_string(api_key)
        user_repository = object_repository or self.user_account_repository
        result = user_repository.find(
            filter_param={"api_key": hash_apikey(value=api_key)}
        )
        user_repository.cache_object(obj_in=result, key=encrypted_string)
        return result

    def toggle_user_api_key_status(
        self, user_id: str, object_repository: SQLBaseRepository = None
    ) -> dict:
        user_repository = object_repository or self.user_account_repository
        user = user_repository.find_by_id(user_id)
        if not user.api_key:
            raise AppException.BadRequestException(error_message="apikey not available")
        api_status = not user.api_key_enabled
        user_repository.update_by_id(
            obj_id=str(user.id), obj_in={"api_key_enabled": api_status}
        )
        return {"enabled": api_status}

    def reset_user_password_request(
        self, object_repository: SQLBaseRepository, email: str = None, phone: str = None
    ) -> dict:
        user = object_repository.find(
            remove_none_fields({"email": email, "phone": phone})
        )
        self.send_user_otp(object_repository=object_repository, phone=phone, email=email)
        return {"id": user.id}

    def reset_user_temporal_password(
        self,
        object_repository: SQLBaseRepository,
        filter_params: dict,
        temp_password: str,
        new_password: str,
    ) -> dict:
        try:
            user = object_repository.find(filter_params)
        except AppException.NotFoundException:
            raise AppException.BadRequestException(error_message="invalid credentials")
        if not user.temporal_password:
            raise AppException.BadRequestException(
                error_message="temporal password not set"
            )
        if not user.verify_password(temp_password):
            raise AppException.BadRequestException(error_message="invalid credential")
        object_repository.update_by_id(
            obj_id=str(user.id),
            obj_in={"password": new_password, "temporal_password": False},
        )
        self.keycloak_auth_service.change_password(
            data={"username": str(user.id), "new_password": new_password}
        )
        return {"id": user.id}

    def reset_user_password(
        self,
        object_repository: SQLBaseRepository,
        user_id: str,
        new_password: str,
        sec_code: str,
        alert: bool = True,
    ) -> dict:
        user = object_repository.find_by_id(user_id)
        self._confirm_sec_code(user_id=user_id, sec_code=sec_code)
        object_repository.update_by_id(
            obj_id=str(user.id), obj_in={"password": new_password}
        )
        self.keycloak_auth_service.change_password(
            data={"username": str(user.id), "new_password": new_password}
        )
        if alert:
            self._send_email(
                obj_data={
                    "email": user.email,
                    "template_name": "account_password_reset.html",
                    "metadata": {
                        "user_id": str(user.id),
                        "email": user.email,
                        "subject": "Reset Account Password",
                    },
                }
            )
        return {"id": user.id}

    def change_user_password_request(
        self, object_repository: SQLBaseRepository, user_id: str
    ) -> dict:
        user = object_repository.find_by_id(user_id)
        self._email_otp(user_id=str(user.id), email=user.email)
        return {"id": user.id}

    def change_user_password(
        self,
        object_repository: SQLBaseRepository,
        user_id: str,
        old_password: str,
        new_password: str,
        sec_code: str,
        alert: bool = True,
    ) -> dict:
        user = object_repository.find_by_id(obj_id=user_id)
        if not user.verify_password(old_password):
            raise AppException.BadRequestException(error_message="invalid credentials")
        self._confirm_sec_code(user_id=user.id, sec_code=sec_code)
        object_repository.update_by_id(
            obj_id=str(user.id), obj_in={"password": new_password}
        )
        self.keycloak_auth_service.change_password(
            data={"username": str(user.id), "new_password": new_password}
        )
        if alert:
            self._send_email(
                obj_data={
                    "email": user.email,
                    "template_name": "account_password_reset.html",
                    "metadata": {
                        "user_id": str(user.id),
                        "email": user.email,
                        "subject": "Change Account Password",
                    },
                }
            )
        return {"id": user.id}

    def deactivate_user(
        self, object_repository: SQLBaseRepository, user_id: str, alert=True
    ):
        user = object_repository.update_by_id(
            obj_id=user_id, obj_in={"status": AccountStatusEnum.deactivated.value}
        )
        if alert:
            self._send_email(
                obj_data={
                    "email": user.email,
                    "template_name": "account_deactivation.html",
                    "metadata": {
                        "user_id": str(user.id),
                        "email": user.email,
                        "subject": "Account Deactivation",
                    },
                }
            )
        return user

    def send_user_otp(
        self, object_repository: SQLBaseRepository, phone: str = None, email: str = None
    ) -> dict:
        filter_param: dict = remove_none_fields({"email": email, "phone": phone})
        if not filter_param:
            raise AppException.BadRequestException(error_message="invalid otp channel")
        user = object_repository.find(filter_param)
        if phone:
            self._sms_otp(user_id=str(user.id), phone_number=user.phone)
        if email:
            self._email_otp(user_id=str(user.id), email=user.email)
        return {"id": user.id}

    def confirm_user_otp(self, user_id: str, otp_code: str) -> dict:
        result = self.user_account_repository.redis_service.get(
            name=self.otp_code_key.format(user_id=user_id)
        )
        if not result:
            raise AppException.BadRequestException(error_message="otp code has expired")
        if otp_code != result and otp_code not in settings.master_otp_code:
            raise AppException.BadRequestException(error_message="invalid otp code")
        sec_code: str = self._create_sec_code_record(
            user_id=user_id,
            sec_code=self._generate_security_code(length=16),
            code_expiration=5,
        )
        self.user_account_repository.redis_service.delete(
            self.otp_code_key.format(user_id=user_id)
        )
        return {"id": user_id, "sec_code": sec_code}

    def _sms_otp(self, user_id: str, phone_number: str):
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
        result = self.user_account_repository.redis_service.get(
            name=self.sec_code_key.format(user_id=user_id)
        )
        if not result:
            raise AppException.BadRequestException(
                error_message="security code has expired"
            )
        if sec_code != result:
            raise AppException.BadRequestException(
                error_message="security code is invalid"
            )
        self.user_account_repository.redis_service.delete(
            self.sec_code_key.format(user_id=user_id)
        )
        return result

    def _create_otp_record(self, user_id: str, otp_code: str, code_expiration: int):
        result = self.user_account_repository.redis_service.set(
            name=self.otp_code_key.format(user_id=user_id),
            value=otp_code,
            ex=60 * code_expiration,
        )
        return result

    def _create_sec_code_record(self, user_id: str, sec_code: str, code_expiration: int):
        result = self.user_account_repository.redis_service.get(
            name=self.sec_code_key.format(user_id=user_id)
        )
        if not result:
            self.user_account_repository.redis_service.set(
                name=self.sec_code_key.format(user_id=user_id),
                value=sec_code,
                ex=60 * code_expiration,
            )
            return sec_code
        return result

    def _generate_otp_code(self, length: int) -> str:
        return "".join(choices(digits, k=length))

    # noinspection PyMethodMayBeStatic
    def _generate_security_code(self, length: int) -> str:
        return secrets.token_urlsafe(length)

    def _send_sms(self, obj_data: dict):
        self.notify(
            SMSNotificationHandler(
                recipients=[obj_data.get("phone")],
                template_name=obj_data.get("template_name"),
                metadata=obj_data.get("metadata"),
            )
        )
        return None
