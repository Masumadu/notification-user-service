import mimetypes
import os
import secrets
import uuid
from datetime import datetime, timedelta
from random import choices
from string import digits
from typing import List

from fastapi import UploadFile
from fastapi_pagination.ext.sqlalchemy import paginate
from jinja2 import Environment as Jinja2Environment
from jinja2 import FileSystemLoader

from app import constants
from app.core.exceptions import AppException, HTTPException
from app.core.notifications import Notifier
from app.enums import AccountRoleEnum, AccountStatusEnum, AccountTypeEnum
from app.models.user_account_model import UserAccountModel
from app.notifications import EmailNotificationHandler, SMSNotificationHandler
from app.repositories import (
    AccountRoleRepository,
    BusinessAccountRepository,
    IndividualAccountRepository,
    ObjectStorageLogRepository,
    RoleRepository,
    UserAccountRepository,
)
from app.services import KeycloakAuthService, ObjectStorageService
from app.utils import (
    Params,
    create_directory,
    decode_token,
    file_exist,
    generate_token,
    remove_none_fields,
)
from config import settings

EMAIL_TEMPLATE_DIR = "templates/email"


class UserAccountController(Notifier):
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
    ):
        self.user_account_repository = user_account_repository
        self.individual_account_repository = individual_account_repository
        self.business_account_repository = business_account_repository
        self.role_repository = role_repository
        self.account_role_repository = account_role_repository
        self.keycloak_auth_service = keycloak_auth_service
        self.object_storage_service = object_storage_service
        self.object_storage_log_repository = object_storage_log_repository
        self.jinja2_environment = Jinja2Environment(
            loader=FileSystemLoader(
                searchpath=create_directory(
                    path=settings.upload_directory, dir_name=EMAIL_TEMPLATE_DIR
                )
            )
        )

    def get_all_accounts(self, page_params: Params) -> paginate:
        """
        Get all user accounts with pagination.

        :param page_params: The pagination parameters.
        :type page_params: Params

        :return: The paginated result.
        :rtype: Paginate
        """
        result = self.user_account_repository.pagination(page_params=page_params)
        return result

    def get_account(self, obj_id: str) -> UserAccountModel:
        assert obj_id, constants.ASSERT_OBJECT_IS_NULL

        try:
            result: UserAccountModel = self.user_account_repository.get_by_id(obj_id)
            return result
        except AppException.NotFoundException:
            raise AppException.NotFoundException(
                error_message=constants.EXC_NOT_FOUND.format("user account")
            )

    def register_individual(
        self, obj_data: dict, verification_url: str
    ) -> UserAccountModel:
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL

        obj_data = remove_none_fields(data=obj_data)
        result = self.user_account_repository.create(
            obj_in={
                "phone": obj_data.pop("phone"),
                "email": obj_data.pop("email"),
                "password": obj_data.get("password"),
                "type": AccountTypeEnum.individual,
            }
        )
        auth_user: dict = self.keycloak_auth_service.create_user(
            obj_data={"username": str(result.id), "password": obj_data.pop("password")}
        )
        self.user_account_repository.update_by_id(
            obj_id=str(result.id), obj_in={"auth_provider_id": auth_user.get("id")}
        )
        obj_data["user_id"] = result.id
        obj_data["created_by"] = result.id
        obj_data["updated_by"] = result.id
        self.individual_account_repository.create(obj_in=obj_data)
        self.__assign_user_role(user_id=result.id)
        token = generate_token(
            payload={
                "id": str(result.id),
                "exp": datetime.utcnow() + timedelta(minutes=5),
            }
        )
        self.notify(
            EmailNotificationHandler(
                recipients=[result.email],
                template_name="account_verification.html",
                plain_text=None,
                metadata={
                    "user_id": str(result.id),
                    "email": result.email,
                    "verification_link": f"{verification_url}/{token}",
                    "subject": "Verify Account",
                },
            )
        )
        return result

    def register_business(
        self, obj_data: dict, verification_url: str
    ) -> UserAccountModel:
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL

        obj_data = remove_none_fields(data=obj_data)
        result = self.user_account_repository.create(
            obj_in={
                "phone": obj_data.pop("phone"),
                "email": obj_data.pop("email"),
                "password": obj_data.get("password"),
                "type": AccountTypeEnum.business,
            }
        )
        auth_user: dict = self.keycloak_auth_service.create_user(
            obj_data={"username": str(result.id), "password": obj_data.pop("password")}
        )
        self.user_account_repository.update_by_id(
            obj_id=str(result.id), obj_in={"auth_provider_id": auth_user.get("id")}
        )
        obj_data["user_id"] = result.id
        obj_data["created_by"] = result.id
        obj_data["updated_by"] = result.id
        self.business_account_repository.create(obj_in=obj_data)
        self.__assign_user_role(user_id=result.id)
        token = generate_token(
            payload={
                "id": str(result.id),
                "exp": datetime.utcnow() + timedelta(minutes=5),
            }
        )
        self.notify(
            EmailNotificationHandler(
                recipients=[result.email],
                template_name="account_verification.html",
                plain_text=None,
                metadata={
                    "user_id": str(result.id),
                    "email": result.email,
                    "verification_link": f"{verification_url}/{token}",
                    "subject": "Verify Account",
                },
            )
        )
        return result

    def verify_account(self, token: str) -> str:
        """
        Verify a user account using a verification token.

        :param token: The verification token.
        :type token: str

        :return: A dictionary containing the verified user account ID.
        :rtype: dict
        :raises AppException.NotFoundException: If the user account is not found.
        """
        assert token, constants.ASSERT_OBJECT_IS_NULL

        try:
            payload: dict = decode_token(token)
            user_account: UserAccountModel = self.user_account_repository.update_by_id(
                obj_id=payload.get("id"), obj_in={"is_verified": True}
            )
            response_template = file_exist(
                path=f"{settings.upload_directory}/{EMAIL_TEMPLATE_DIR}",
                file_name="verified_account.html",
            )
            if not response_template:
                return """
                    <html>
                        <head><title>Account Verification</title></head>
                        <body><p>account successfully verified</p></body>
                    </html>
                """
            template = self.jinja2_environment.get_template(name=response_template)
            return template.render(email=user_account.email)
        except AppException.NotFoundException:
            raise AppException.NotFoundException(
                error_message=constants.EXC_NOT_FOUND.format("user account")
            )
        except AppException.BadRequestException:
            return """
                <html>
                    <head><title>Account Verification</title></head>
                    <body><p>verification link has expired</p></body>
                </html>
            """

    def send_verification_link(
        self, auth_user: dict, verification_url: str
    ) -> UserAccountModel:
        assert isinstance(auth_user, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert auth_user, constants.ASSERT_OBJECT_IS_NULL
        assert verification_url, constants.ASSERT_OBJECT_IS_NULL

        try:
            user_account: UserAccountModel = self.user_account_repository.find_by_id(
                obj_id=auth_user.get("preferred_username")
            )
            self._is_account_verified(user_account)
            token = generate_token(
                payload={
                    "id": str(user_account.id),
                    "exp": datetime.utcnow() + timedelta(minutes=5),
                }
            )
            self.notify(
                EmailNotificationHandler(
                    recipients=[user_account.email],
                    template_name="account_verification.html",
                    plain_text=None,
                    metadata={
                        "user_id": str(user_account.id),
                        "email": user_account.email,
                        "verification_link": f"{verification_url}/{token}",
                        "subject": "Verify Account",
                    },
                )
            )
            return user_account
        except AppException.NotFoundException:
            raise AppException.NotFoundException(error_message="account not found")

    # noinspection PyMethodMayBeStatic
    def _is_account_verified(self, account: UserAccountModel):
        if account.is_verified:
            raise AppException.BadRequestException(
                error_message="account already verified"
            )

    def update_individual_profile(
        self, auth_user: dict, obj_data: dict
    ) -> UserAccountModel:
        """
        Set up an individual profile for a user.

        :param auth_user: The authenticated user dictionary.
        :type auth_user: dict

        :param obj_data: The data for the individual profile.
        :type obj_data: dict

        :return: A dictionary containing the ID of the created individual profile.
        :rtype: dict
        """
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL
        assert isinstance(auth_user, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert auth_user, constants.ASSERT_OBJECT_IS_NULL

        try:
            obj_data = remove_none_fields(data=obj_data)
            user_id: str = auth_user.get("preferred_username")
            result = self.individual_account_repository.update(
                filter_params={"user_id": user_id}, obj_in=obj_data
            )
            return result
        except AppException.NotFoundException:
            raise AppException.NotFoundException(error_message="account not found")

    def update_business_profile(self, auth_user: dict, obj_data: dict) -> dict:
        """
        Sets up a business profile.

        :param auth_user: The authenticated user dictionary.
        :type auth_user: dict
        :param obj_data: The data for setting up the business profile.
        :type obj_data: dict

        :return: The ID of the created user.
        :rtype: dict
        """
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL
        assert isinstance(auth_user, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert auth_user, constants.ASSERT_OBJECT_IS_NULL
        try:
            obj_data = remove_none_fields(data=obj_data)
            user_id: str = auth_user.get("preferred_username")
            result = self.business_account_repository.update(
                filter_params={"user_id": user_id}, obj_in=obj_data
            )
            return result
        except AppException.NotFoundException:
            raise AppException.NotFoundException(error_message="account not found")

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
        result = self.user_account_repository.update_by_id(
            obj_id=auth_user.get("id"), obj_in={"avatar_id": obj_storage_key}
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

    def login_user(self, obj_data: dict) -> dict:
        """
        Logs in a user and returns an authentication token.

        :param obj_data: The login credentials.
        :type obj_data: dict

        :return: The authentication token and user ID.
        :rtype: dict

        :raises AppException.BadRequest: If the login credentials are invalid.
        :raises AppException.NotFoundException: If the user account is not found.
        """
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL

        phone: str = obj_data.get("phone")
        password: str = obj_data.get("password")
        try:
            user_account: UserAccountModel = self.user_account_repository.find(
                filter_param={"phone": phone}
            )
            if not user_account.verify_password(password):
                raise AppException.BadRequestException(
                    error_message=constants.EXC_INVALID_INPUT.format("credentials")
                )
            if user_account.status not in [
                AccountStatusEnum.inactive,
                AccountStatusEnum.active,
            ]:
                raise AppException.BadRequestException(
                    error_message=f"account is {user_account.status.value}"
                )
            result: dict = self.keycloak_auth_service.get_token(
                obj_data={"username": user_account.id, "password": password}
            )
            result["id"] = user_account.id
            return result
        except AppException.NotFoundException:
            raise AppException.BadRequestException(
                error_message=constants.EXC_INVALID_INPUT.format("credentials")
            )

    def refresh_access_token(self, obj_data: dict) -> dict:
        """
        Refreshes the access token for a user.

        :param obj_data: The data required for refreshing the access token.
        :type obj_data: dict

        :return: The refreshed authentication token and user ID.
        :rtype: dict

        :raises AppException.NotFoundException: If the user account is not found.
        """
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL

        user_id: str = obj_data.get("id")
        try:
            self.user_account_repository.get_by_id(user_id)
            result: dict = self.keycloak_auth_service.refresh_token(
                refresh_token=obj_data.get("refresh_token")
            )
            result["id"] = user_id
            return result
        except AppException.NotFoundException:
            raise AppException.NotFoundException(
                error_message=constants.EXC_NOT_FOUND.format("user account")
            )

    def individual_account_profile(self, auth_user: dict) -> UserAccountModel:
        """
        Get the individual account profile for a user.

        :param auth_user: The authenticated user dictionary.
        :type auth_user: dict

        :return: The individual account model.
        :rtype: UserAccountModel

        :raises AppException.NotFoundException: If the user account is not found.
        """
        assert isinstance(auth_user, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert auth_user, constants.ASSERT_OBJECT_IS_NULL

        try:
            result = self.user_account_repository.find(
                filter_param={
                    "id": auth_user.get("preferred_username"),
                    "type": AccountTypeEnum.individual,
                }
            )
            return result
        except AppException.NotFoundException:
            raise AppException.NotFoundException(
                error_message=constants.EXC_NOT_FOUND.format("user account")
            )

    def business_account_profile(self, auth_user: dict) -> UserAccountModel:
        """
        Get the business account profile for a user.

        :param auth_user: The authenticated user dictionary.
        :type auth_user: dict

        :return: The business account model.
        :rtype: UserAccountModel

        :raises AppException.NotFoundException: If the user account is not found.
        """
        assert isinstance(auth_user, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert auth_user, constants.ASSERT_OBJECT_IS_NULL

        try:
            result = self.user_account_repository.find(
                filter_param={
                    "id": auth_user.get("preferred_username"),
                    "type": AccountTypeEnum.business,
                }
            )
            return result
        except AppException.NotFoundException:
            raise AppException.NotFoundException(
                error_message=constants.EXC_NOT_FOUND.format("user account")
            )

    def generate_api_key(self, auth_user: dict) -> dict:
        """
        Generate an API key for an authenticated user.

        :param auth_user: The authenticated user dictionary.
        :type auth_user: dict

        :return: A dictionary containing the generated API key.
        :rtype: dict
        """
        assert isinstance(auth_user, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert auth_user, constants.ASSERT_OBJECT_IS_NULL

        key = secrets.token_urlsafe(32)
        result: UserAccountModel = self.user_account_repository.update_by_id(
            obj_id=auth_user.get("preferred_username"),
            obj_in={
                "api_key": UserAccountModel.hash_apikey(value=key),
                "api_key_enabled": False,
            },
        )
        self.__delete_old_api_keys(obj_id=str(result.auth_provider_id))
        self.__encrypt_and_save_api_key(obj_data=result, api_key=key)
        return {"key": key}

    def get_account_by_api_key(self, api_key: str) -> UserAccountModel:
        """
        Generate an API key for a user.

        :param api_key: The authenticated user dictionary.
        :type api_key: str

        :return: A dictionary containing the generated API key.
        :rtype: dict
        """
        assert api_key, constants.ASSERT_OBJECT_IS_NULL

        try:
            result: UserAccountModel = self.user_account_repository.find(
                filter_param={"api_key": UserAccountModel.hash_apikey(value=api_key)}
            )
            self.__encrypt_and_save_api_key(obj_data=result, api_key=api_key)
            self.user_account_repository.cache_object(obj_in=result, key=str(result.id))
            return result
        except AppException.NotFoundException:
            raise AppException.NotFoundException(
                error_message=constants.EXC_NOT_FOUND.format("account")
            )

    def toggle_api_key_status(self, auth_user: dict) -> dict:
        """
        Toggle the API key status for an authenticated user.

        :param auth_user: The authenticated user dictionary.
        :type auth_user: dict

        :return: A dictionary indicating the updated API key status.
        :rtype: dict

        :raises AppException.NotFoundException: If the user account is not found.
        """
        assert isinstance(auth_user, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert auth_user, constants.ASSERT_OBJECT_IS_NULL

        try:
            user_account: UserAccountModel = self.user_account_repository.find_by_id(
                obj_id=auth_user.get("preferred_username")
            )
            if not user_account.api_key:
                raise AppException.BadRequestException(
                    error_message="api key not available"
                )
            api_status = not user_account.api_key_enabled
            self.user_account_repository.update_by_id(
                obj_id=str(user_account.id), obj_in={"api_key_enabled": api_status}
            )
            return {"enabled": api_status}
        except AppException.NotFoundException:
            raise AppException.NotFoundException(
                error_message=constants.EXC_NOT_FOUND.format("user account")
            )

    def reset_password_request(self, obj_data: dict) -> dict:
        """
        Send a request to reset the password for a user account.

        :param obj_data: The data for the password reset request.
        :type obj_data: dict

        :return: A dictionary containing the ID of the user account.
        :rtype: dict

        :raises AppException.NotFoundException: If the user account is not found.
        """
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL

        try:
            user_account: UserAccountModel = self.user_account_repository.find(
                filter_param={"phone": obj_data.get("phone")}
            )
            self.send_one_time_password(obj_data={"phone": user_account.phone})
            return {"id": user_account.id}
        except AppException.NotFoundException:
            raise AppException.NotFoundException(
                error_message=constants.EXC_NOT_FOUND.format("user account")
            )

    def reset_password(self, obj_data: dict) -> dict:
        """
        Send a request to reset the password for a user account.

        :param obj_data: The data for the password reset request.
        :type obj_data: dict

        :return: A dictionary containing the ID of the user account.
        :rtype: dict

        :raises AppException.NotFoundException: If the user account is not found.
        """
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL

        user_id: str = obj_data.get("id")
        new_password: str = obj_data.get("new_password")
        sec_code: str = obj_data.get("sec_code")
        try:
            user_account: UserAccountModel = self.user_account_repository.get_by_id(
                obj_id=user_id
            )
            self.__confirm_sec_code(user_id=user_id, sec_code=sec_code)
            self.user_account_repository.update_by_id(
                obj_id=str(user_account.id), obj_in={"password": new_password}
            )
            self.keycloak_auth_service.change_password(
                data={"username": str(user_account.id), "new_password": new_password}
            )
            self.notify(
                EmailNotificationHandler(
                    recipients=[user_account.email],
                    template_name="account_password_reset.html",
                    plain_text=None,
                    metadata={
                        "user_id": str(user_account.id),
                        "email": user_account.email,
                        "subject": "Reset Account Password",
                    },
                )
            )
            return {"id": user_account.id}
        except AppException.NotFoundException:
            raise AppException.NotFoundException(
                error_message=constants.EXC_NOT_FOUND.format("user account")
            )

    def change_password_request(self, auth_user: dict) -> dict:
        """
        Send a request to change the password for an authenticated user.

        :param auth_user: The authenticated user dictionary.
        :type auth_user: dict

        :return: A dictionary containing the ID of the user account.
        :rtype: dict

        :raises AppException.NotFoundException: If the user account is not found.
        """
        assert isinstance(auth_user, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert auth_user, constants.ASSERT_OBJECT_IS_NULL

        try:
            user_account: UserAccountModel = self.user_account_repository.get_by_id(
                obj_id=auth_user.get("preferred_username")
            )
        except AppException.NotFoundException:
            raise AppException.NotFoundException(
                error_message=constants.EXC_NOT_FOUND.format("user account")
            )
        self.send_one_time_password(obj_data={"phone": user_account.phone})
        return {"id": user_account.id}

    def change_password(self, auth_user: dict, obj_data: dict) -> dict:
        """
        Change the password for an authenticated user.

        :param auth_user: The authenticated user dictionary.
        :type auth_user: dict
        :param obj_data: The data for the password change request.
        :type obj_data: dict

        :return: A dictionary containing the ID of the user account.
        :rtype: dict

        :raises AppException.NotFoundException: If the user account is not found.
        :raises AppException.BadRequest: If the old password is invalid.
        """
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL
        assert isinstance(auth_user, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert auth_user, constants.ASSERT_OBJECT_IS_NULL

        user_id: str = auth_user.get("preferred_username")
        old_password: str = obj_data.get("old_password")
        new_password: str = obj_data.get("new_password")
        sec_code: str = obj_data.get("sec_code")
        try:
            user_account: UserAccountModel = self.user_account_repository.find_by_id(
                obj_id=user_id
            )
            if not user_account.verify_password(old_password):
                raise AppException.BadRequestException(
                    error_message=constants.EXC_INVALID_INPUT.format("credentials")
                )
            self.__confirm_sec_code(user_id=user_account.id, sec_code=sec_code)
            self.user_account_repository.update_by_id(
                obj_id=str(user_account.id), obj_in={"password": new_password}
            )
            self.keycloak_auth_service.change_password(
                data={"username": str(user_account.id), "new_password": new_password}
            )
            self.notify(
                EmailNotificationHandler(
                    recipients=[user_account.email],
                    template_name="account_password_reset.html",
                    plain_text=None,
                    metadata={
                        "user_id": str(user_account.id),
                        "email": user_account.email,
                        "subject": "Change Account Password",
                    },
                )
            )
            return {"id": user_account.id}
        except AppException.NotFoundException:
            raise AppException.NotFoundException(
                error_message=constants.EXC_NOT_FOUND.format("user account")
            )

    def deactivate_account(self, auth_user: dict) -> None:
        """
        Deactivate the account of an authenticated user.

        :param auth_user: The authenticated user dictionary.
        :type auth_user: dict

        :raises AppException.NotFoundException: If the user account is not found.
        """
        assert isinstance(auth_user, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert auth_user, constants.ASSERT_OBJECT_IS_NULL

        try:
            user_account: UserAccountModel = self.user_account_repository.update_by_id(
                obj_id=auth_user.get("preferred_username"),
                obj_in={
                    "status": AccountStatusEnum.deactivated,
                    "is_deleted": True,
                    "deleted_by": auth_user.get("id"),
                    "deleted_at": datetime.now(),
                },
            )
            self.notify(
                EmailNotificationHandler(
                    recipients=[user_account.email],
                    template_name="account_deactivation.html",
                    plain_text=None,
                    metadata={
                        "user_id": str(user_account.id),
                        "email": user_account.email,
                        "subject": "Account Deactivation",
                    },
                )
            )
            return None
        except AppException.NotFoundException:
            raise AppException.NotFoundException(
                error_message=constants.EXC_NOT_FOUND.format("user account")
            )

    def send_one_time_password(self, obj_data: dict) -> dict:
        """
        Send a one-time password (OTP) to the user.

        :param obj_data: The data for sending the OTP.
        :type obj_data: dict

        :return: A dictionary containing the user ID.
        :rtype: dict

        :raises AppException.NotFoundException: If the user account is not found.
        """
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT

        filter_param: dict = {
            key: value for key, value in obj_data.items() if value is not None
        }
        if not filter_param:
            raise AppException.BadRequestException(
                error_message=constants.EXC_INVALID_INPUT.format("otp channel")
            )
        try:
            user_account: UserAccountModel = self.user_account_repository.find(
                filter_param=filter_param
            )
            otp_code: str = self.__generate_otp_code(length=6)
            self.__create_otp_record(
                user_id=str(user_account.id), otp_code=otp_code, code_expiration=5
            )
            if filter_param.get("phone"):
                self.notify(
                    SMSNotificationHandler(
                        recipients=[user_account.phone],
                        template_name="account_otp.txt",
                        metadata={
                            "user_id": str(user_account.id),
                            "email": user_account.email,
                            "otp": otp_code,
                        },
                    )
                )
            if filter_param.get("email"):
                self.notify(
                    EmailNotificationHandler(
                        recipients=[user_account.email],
                        template_name="account_otp.html",
                        plain_text=None,
                        metadata={
                            "user_id": str(user_account.id),
                            "email": user_account.email,
                            "otp": otp_code,
                            "subject": "One-Time Password (OTP) Verification",
                        },
                    )
                )
            return {"id": user_account.id}
        except AppException.NotFoundException:
            raise AppException.NotFoundException(
                error_message=constants.EXC_NOT_FOUND.format("user account")
            )

    def confirm_one_time_password(self, obj_data: dict) -> dict:
        """
        Confirm the OTP (one-time password) code provided by the user.

        :param obj_data: The dictionary containing the OTP code and user ID.
        :type obj_data: dict
        :return: The schema containing the user ID and security token.
        :rtype: dict
        :raises AssertionError: If the obj_data is empty or not a dictionary.
        :raises AppException.InvalidTokenException: If the OTP code is invalid
        or expired.
        :raises AppException.NotFoundException: If the OTP record with the given user
        ID is not found.
        """
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL

        otp_code: str = obj_data.get("otp_code")
        user_id: str = obj_data.get("id")
        result = self.user_account_repository.redis_service.get(
            name=constants.USER_OTP_CODE.format(user_id=user_id)
        )
        if not result:
            raise AppException.BadRequestException(
                error_message=constants.EXC_EXPIRED_INPUT.format("otp code")
            )
        if otp_code != result and otp_code not in constants.MASTER_OTP_CODE:
            raise AppException.BadRequestException(
                error_message=constants.EXC_INVALID_INPUT.format("otp code")
            )
        sec_code: str = self.__create_sec_code_record(
            user_id=user_id,
            sec_code=self.__generate_security_code(length=16),
            code_expiration=5,
        )
        self.user_account_repository.redis_service.delete(
            constants.USER_OTP_CODE.format(user_id=user_id)
        )
        return {"id": user_id, "sec_code": sec_code}

    def __assign_user_role(self, user_id: str):
        try:
            role = self.role_repository.find(filter_param={"name": AccountRoleEnum.user})
            self.account_role_repository.create(
                obj_in={
                    "user_id": user_id,
                    "role_id": role.id,
                    "created_by": user_id,
                    "updated_by": user_id,
                }
            )
        except AppException.NotFoundException:
            raise AppException.BadRequestException(error_message="user role not found")
        return role

    def __confirm_sec_code(self, user_id: str, sec_code: str) -> str:
        """
        Confirm the security code for a user.

        :param user_id: The ID of the user.
        :type user_id: str
        :param sec_code: The security token to confirm.
        :type sec_code: str
        :return: The UserOtpModel object representing the confirmed security token.
        :rtype: UserOtpModel
        :raises AppException.NotFoundException: If the OTP record for the user
        is not found.
        :raises AppException.InvalidTokenException: If the provided security token
        is invalid or expired.
        :raises AssertionError: If the user_id or sec_token parameters are empty or None.
        """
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

    def __create_otp_record(self, user_id: str, otp_code: str, code_expiration: int):
        """
        Create or update an OTP record for a user.

        :param user_id: The ID of the user.
        :type user_id: str
        :param otp_code: The OTP code.
        :type otp_code: str
        :param code_expiration: The expiration datetime of the OTP record.
        :type code_expiration: int
        :return: The UserOtpModel object representing the created or updated OTP record.
        :rtype: UserOtpModel
        :raises AppException.NotFoundException: If the OTP record for the user is
        not found during update.
        :raises AssertionError: If the user_id parameter is empty or None.
        """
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

    def __create_sec_code_record(
        self, user_id: str, sec_code: str, code_expiration: int
    ):
        """
        Create or update an OTP record for a user.

        :param user_id: The ID of the user.
        :type user_id: str
        :param sec_code: The security code.
        :type sec_code: str, optional
        :param code_expiration: The expiration datetime of the OTP record.
        :type code_expiration: datetime, optional
        :return: The UserOtpModel object representing the created or updated OTP record.
        :rtype: UserOtpModel
        :raises AppException.NotFoundException: If the OTP record for the user is
        not found during update.
        :raises AssertionError: If the user_id parameter is empty or None.
        """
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

    def __generate_otp_code(self, length: int) -> str:
        """
        Generate a random OTP (one-time password) code of the specified length.

        :param length: The length of the OTP code.
        :type length: int
        :return: The generated OTP code.
        :rtype: str
        :raises AssertionError: If the length is empty or None.
        """
        assert length, constants.ASSERT_OBJECT_IS_NULL

        return "".join(choices(digits, k=length))

    # noinspection PyMethodMayBeStatic
    def __generate_security_code(self, length: int) -> str:
        """
        Generate a random security code of the specified length.

        :param length: The length of the security code.
        :type length: int
        :return: The generated security code.
        :rtype: str
        :raises AssertionError: If the length is empty or None.
        """
        assert length, constants.ASSERT_OBJECT_IS_NULL

        return secrets.token_urlsafe(length)

    def __encrypt_and_save_api_key(self, obj_data: UserAccountModel, api_key: str):
        # reminder: encrypt new key
        _, _, encrypted_key = obj_data.encrypt_string(plaintext=api_key)
        # reminder: set encrypted key on redis
        try:
            data_in_cache: str = self.user_account_repository.redis_service.get(
                name=encrypted_key
            )
            if not data_in_cache:
                self.user_account_repository.redis_service.set(
                    name=encrypted_key, value=str(obj_data.id)
                )
                self.user_account_repository.redis_service.set(
                    name=str(obj_data.auth_provider_id), value=encrypted_key
                )
        except HTTPException:
            pass
        return api_key

    def __delete_old_api_keys(self, obj_id: str):
        # reminder: delete old key on redis
        try:
            old_key = self.user_account_repository.redis_service.get(name=obj_id)
            if old_key:
                self.user_account_repository.redis_service.delete(name=old_key)
        except HTTPException:
            pass
        return obj_id
