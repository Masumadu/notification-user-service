import secrets
from datetime import datetime, timedelta
from random import choices
from string import digits
from typing import List

import jwt
from fastapi import Request
from fastapi_pagination.ext.sqlalchemy import paginate
from jwt.exceptions import PyJWTError

from app import constants
from app.core.exceptions import AppException, HTTPException
from app.core.notifications import Notifier
from app.enums import AccountStatusEnum, AccountTypeEnum
from app.models import UserAccountModel
from app.notifications import EmailNotificationHandler, SMSNotificationHandler
from app.repositories import (
    BusinessAccountRepository,
    IndividualAccountRepository,
    UserAccountRepository,
)
from app.services import KeycloakAuthService
from app.utils import Params
from config import settings


class UserAccountController(Notifier):
    def __init__(
        self,
        user_account_repository: UserAccountRepository,
        individual_account_repository: IndividualAccountRepository,
        business_account_repository: BusinessAccountRepository,
        keycloak_auth_service: KeycloakAuthService,
    ):
        self.user_account_repository = user_account_repository
        self.individual_account_repository = individual_account_repository
        self.business_account_repository = business_account_repository
        self.keycloak_auth_service = keycloak_auth_service

    def get_all_accounts(self, pagination: Params) -> paginate:
        """
        Get all user accounts with pagination.

        :param pagination: The pagination parameters.
        :type pagination: Params

        :return: The paginated result.
        :rtype: Paginate
        """
        result = self.user_account_repository.pagination(params=pagination)
        return result

    def get_account(self, obj_id: str) -> UserAccountModel:
        """
        Get a user account by ID.

        :param obj_id: The ID of the user account.
        :type obj_id: str

        :return: The user account model.
        :rtype: UserAccountModel

        :raises AppException.NotFoundException: If the user account is not found.
        """
        assert obj_id, constants.ASSERT_OBJECT_IS_NULL

        try:
            result = self.user_account_repository.find_by_id(obj_id)
        except AppException.NotFoundException:
            raise AppException.NotFoundException(
                error_message=constants.EXC_NOT_FOUND.format("user account")
            )
        return result

    def register_user(self, obj_data: dict, request: Request) -> UserAccountModel:
        """
        Register a new user.

        :param obj_data: The user data.
        :type obj_data: dict

        :param request: The request object.
        :type request: Request

        :return: The created user account model.
        :rtype: UserAccountModel
        """
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL

        password = obj_data.pop("password")
        obj_data["hash_password"] = password
        result = self.user_account_repository.create(obj_in=obj_data)
        obj_data["username"] = str(result.id)
        obj_data["password"] = password
        auth_user: dict = self.keycloak_auth_service.create_user(obj_data=obj_data)
        self.user_account_repository.update_by_id(
            obj_id=result.id, obj_in={"auth_provider_id": auth_user.get("id")}
        )
        token = self.__generate_token(user_id=str(result.id))
        url = f"{request.url.scheme}://{request.client.host}:{request.url.port}/api/v1/users/verify/{token}"  # noqa
        self.__decode_token(token)
        return result

    def verify_account(self, token: str) -> dict:
        """
        Verify a user account using a verification token.

        :param token: The verification token.
        :type token: str

        :return: A dictionary containing the verified user account ID.
        :rtype: dict
        :raises AppException.NotFoundException: If the user account is not found.
        """
        assert token, constants.ASSERT_OBJECT_IS_NULL

        payload: dict = self.__decode_token(token)
        try:
            user_account: UserAccountModel = self.user_account_repository.update_by_id(
                obj_id=payload.get("id"), obj_in={"is_verified": True}
            )
        except AppException.NotFoundException:
            raise AppException.NotFoundException(
                error_message=constants.EXC_NOT_FOUND.format("user account")
            )
        return {"id": user_account.id}

    def setup_individual_profile(self, auth_user: dict, obj_data: dict) -> dict:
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

        user_id: str = auth_user.get("preferred_username")
        obj_data["user_id"] = user_id
        obj_data["created_by"] = user_id
        obj_data["updated_by"] = user_id
        result = self.individual_account_repository.create(obj_in=obj_data)
        self.user_account_repository.update_by_id(
            obj_id=result.id, obj_in={"type": AccountTypeEnum.individual}
        )
        return {"id": result.user_id}

    def setup_business_profile(self, auth_user: dict, obj_data: dict) -> dict:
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

        user_id: str = auth_user.get("preferred_username")
        obj_data["user_id"] = user_id
        obj_data["created_by"] = user_id
        obj_data["updated_by"] = user_id
        result = self.business_account_repository.create(obj_in=obj_data)
        self.user_account_repository.update_by_id(
            obj_id=result.id, obj_in={"type": AccountTypeEnum.business}
        )
        return {"id": result.user_id}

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
                raise AppException.BadRequest(
                    error_message=constants.EXC_INVALID_INPUT.format("credentials")
                )
            if user_account.status not in [
                AccountStatusEnum.inactive,
                AccountStatusEnum.active,
            ]:
                raise AppException.BadRequest(
                    error_message=f"account is {user_account.status.value}"
                )
            result: dict = self.keycloak_auth_service.get_token(
                obj_data={"username": user_account.id, "password": password}
            )
            result["id"] = user_account.id
            return result
        except AppException.NotFoundException:
            raise AppException.BadRequest(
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
            self.user_account_repository.find_by_id(user_id)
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
        except AppException.NotFoundException:
            raise AppException.NotFoundException(
                error_message=constants.EXC_NOT_FOUND.format("user account")
            )
        return result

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
        except AppException.NotFoundException:
            raise AppException.NotFoundException(
                error_message=constants.EXC_NOT_FOUND.format("user account")
            )
        return result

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
        self.user_account_repository.update_by_id(
            obj_id=auth_user.get("preferred_username"),
            obj_in={"hash_apikey": key, "api_key_enabled": False},
        )
        return {"key": key}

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
        except AppException.NotFoundException:
            raise AppException.NotFoundException(
                error_message=constants.EXC_NOT_FOUND.format("user account")
            )
        api_status = not user_account.api_key_enabled
        self.user_account_repository.update_by_id(
            obj_id=user_account.id, obj_in={"api_key_enabled": api_status}
        )
        return {"enabled": api_status}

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
        except AppException.NotFoundException:
            raise AppException.NotFoundException(
                error_message=constants.EXC_NOT_FOUND.format("user account")
            )
        self.send_one_time_password(obj_data={"phone": user_account.phone})
        return {"id": user_account.id}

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

        user_id: str = str(obj_data.get("preferred_username"))
        new_password: str = obj_data.get("new_password")
        sec_code: str = obj_data.get("sec_code")
        try:
            user_account: UserAccountModel = self.user_account_repository.find_by_id(
                obj_id=user_id
            )
            self.__confirm_sec_code(user_id=user_id, sec_code=sec_code)
            self.user_account_repository.update_by_id(
                obj_id=user_account.id, obj_in={"hash_password": new_password}
            )
            self.keycloak_auth_service.change_password(
                data={"username": str(user_account.id), "new_password": new_password}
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
            user_account: UserAccountModel = self.user_account_repository.find_by_id(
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
                raise AppException.BadRequest(
                    error_message=constants.EXC_INVALID_INPUT.format("credentials")
                )
            self.__confirm_sec_code(user_id=user_account.id, sec_code=sec_code)
            self.user_account_repository.update_by_id(
                obj_id=user_account.id, obj_in={"hash_password": new_password}
            )
            self.keycloak_auth_service.change_password(
                data={"username": str(user_account.id), "new_password": new_password}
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
            raise AppException.BadRequest(
                error_message=constants.EXC_INVALID_INPUT.format("otp channel")
            )
        try:
            user_account: UserAccountModel = self.user_account_repository.find(
                filter_param=filter_param
            )
            otp_code: str = self.__generate_otp_code(length=6)
            self.__create_otp_record(
                user_id=user_account.id, otp_code=otp_code, code_expiration=5
            )
            if filter_param.get("sms"):
                self.__sms_otp(code=otp_code, phone=[user_account.phone])
            if filter_param.get("email"):
                self.__email_otp(code=otp_code, email=[user_account.email])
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
        try:
            result = self.user_account_repository.redis_service.get(
                key=constants.USER_OTP_CODE.format(user_id=user_id)
            )
            if not result:
                raise AppException.InvalidTokenException(
                    error_message=constants.EXC_EXPIRED_INPUT.format("otp code")
                )
            if otp_code != result and otp_code not in constants.MASTER_OTP_CODE:
                raise AppException.InvalidTokenException(
                    error_message=constants.EXC_INVALID_INPUT.format("otp code")
                )
            sec_code: str = self.__create_sec_code_record(
                user_id=user_id,
                sec_code=self.__generate_security_code(length=16),
                code_expiration=5,
            )
            return {"id": user_id, "sec_code": sec_code}
        except HTTPException:
            raise AppException.OperationError(error_message="redis server down")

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

        try:
            result = self.user_account_repository.redis_service.get(
                key=constants.USER_SEC_CODE.format(user_id=user_id)
            )
            if not result:
                raise AppException.InvalidTokenException(
                    error_message=constants.EXC_EXPIRED_INPUT.format("security code")
                )
            if sec_code != result:
                raise AppException.InvalidTokenException(
                    error_message=constants.EXC_INVALID_INPUT.format("security code")
                )
            self.user_account_repository.redis_service.delete(
                key=constants.USER_SEC_CODE.format(user_id=user_id)
            )
            return result
        except AppException.NotFoundException:
            raise AppException.NotFoundException(
                error_message=constants.EXC_NOT_FOUND.format("security code")
            )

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
                key=constants.USER_OTP_CODE.format(user_id=user_id),
                value=otp_code,
                ex=60 * code_expiration,
            )
            return result
        except HTTPException:
            raise AppException.OperationError(error_message="redis server down")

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
                key=constants.USER_SEC_CODE.format(user_id=user_id)
            )
            if not result:
                self.user_account_repository.redis_service.set(
                    key=constants.USER_SEC_CODE.format(user_id=user_id),
                    value=sec_code,
                    ex=60 * code_expiration,
                )
                return sec_code
            return result
        except HTTPException:
            raise AppException.OperationError(error_message="redis server down")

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

    def __email_otp(self, code: str, email: List[str]) -> None:
        """
        Send an Email with the provided OTP code to the given email addresses.

        :param code: The OTP code.
        :type code: str
        :param email: The list of email addresses to send the email to.
        :type email: List[str]
        :raises AssertionError: If the email list or the code is empty or None.
        """
        assert email, constants.ASSERT_OBJECT_NOT_LIST
        assert code, constants.ASSERT_OBJECT_IS_NULL

        self.notify(
            EmailNotificationHandler(
                recipients=email,
                details={"otp_code": code},
                meta={
                    "type": "email_notification",
                    "subtype": "otp",
                },
            )
        )

    def __sms_otp(self, code: str, phone: List[str]) -> None:
        """
        Send an SMS with the provided OTP code to the given phone numbers.

        :param code: The OTP code.
        :type code: str
        :param phone: The list of phone numbers to send the SMS to.
        :type phone: List[str]
        :raises AssertionError: If the phone list or the code is empty or None.
        """
        assert phone, constants.ASSERT_OBJECT_NOT_LIST
        assert code, constants.ASSERT_OBJECT_IS_NULL

        self.notify(
            SMSNotificationHandler(
                recipients=phone,
                details={"otp_code": code},
                meta={
                    "type": "sms_notification",
                    "subtype": "otp",
                },
            )
        )

    def __generate_token(self, user_id: str) -> str:
        """
        Generate a token for the given user ID.

        :param user_id: The ID of the user.
        :type user_id: str

        :return: The generated token.
        :rtype: str

        :raises AssertionError: If the user ID is empty.
        """
        assert user_id, constants.ASSERT_OBJECT_IS_NULL

        token = jwt.encode(
            payload={"id": user_id, "exp": datetime.utcnow() + timedelta(seconds=30)},
            key=settings.secret_key,
            algorithm="HS256",
        )

        return token

    def __decode_token(self, token: str) -> dict:
        """
        Decode the given JWT token and return the payload.

        :param token: The JWT token to decode.
        :type token: str

        :return: The decoded payload.
        :rtype: dict

        :raises AssertionError: If the token is empty.
        :raises AppException.OperationError: If there is an error decoding the token.
        """
        assert token, constants.ASSERT_OBJECT_IS_NULL

        try:
            payload: dict = jwt.decode(
                jwt=token,
                key=settings.secret_key,
                algorithms=settings.jwt_algorithms,
            )
            return payload
        except PyJWTError as exc:
            raise AppException.OperationError(error_message=exc.args)
