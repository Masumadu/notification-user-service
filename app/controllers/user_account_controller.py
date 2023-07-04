import secrets
import uuid
from datetime import datetime, timedelta
from random import choices
from string import digits
from typing import List, Optional

import pytz
from fastapi_pagination.ext.sqlalchemy import paginate

from app import constants
from app.core.exceptions import AppException
from app.core.notifications import Notifier
from app.models import AccountOTPModel, UserAccountModel
from app.notifications import EmailNotificationHandler, SMSNotificationHandler
from app.repositories import (
    AccountOtpRepository,
    BusinessAccountRepository,
    IndividualAccountRepository,
    UserAccountRepository,
)
from app.utils import Params

utc = pytz.UTC


class UserAccountController(Notifier):
    def __init__(
        self,
        user_account_repository: UserAccountRepository,
        account_otp_repository: AccountOtpRepository,
        individual_account_repository: IndividualAccountRepository,
        business_account_repository: BusinessAccountRepository,
    ):
        self.user_account_repository = user_account_repository
        self.account_otp_repository = account_otp_repository
        self.individual_account_repository = individual_account_repository
        self.business_account_repository = business_account_repository

    def get_all_accounts(self, pagination: Params) -> paginate:
        result = self.user_account_repository.pagination(params=pagination)
        return result

    def get_account(self, obj_id: str) -> UserAccountModel:
        assert obj_id, constants.ASSERT_OBJECT_IS_NULL

        result = self.user_account_repository.find_by_id(obj_id)
        return result

    def register_user(self, obj_data: dict) -> UserAccountModel:
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL

        result = self.user_account_repository.create(obj_in=obj_data)
        return result

    def verify_account(self, token) -> dict:
        return {"id": uuid.uuid4()}

    def setup_individual_profile(self, obj_data: dict) -> dict:
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL

        result = self.individual_account_repository.create(obj_in=obj_data)
        return result

    def setup_business_profile(self, obj_data: dict) -> dict:
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL

        result = self.business_account_repository.create(obj_in=obj_data)
        return result

    def login_user(self, obj_data: dict) -> dict:
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL

        try:
            user_account: UserAccountModel = self.user_account_repository.find(
                filter_param={"phone": obj_data.get("phone")}
            )
            return {
                "id": user_account.id,
                "access_token": "string",
                "refresh_token": "string",
            }

        except AppException.NotFoundException:
            raise AppException.NotFoundException(
                error_message=constants.EXC_NOT_FOUND.format("account")
            )

    def refresh_access_token(self, obj_data: dict) -> dict:
        return {"status": "success"}

    def get_profile(self) -> dict:
        return {"status": "success"}

    def generate_api_key(self) -> dict:
        return {"status": "success"}

    def toggle_api_key_status(self) -> dict:
        return {"status": "success"}

    def reset_password_request(self) -> dict:
        return {"status": "success"}

    def reset_password(self) -> dict:
        return {"status": "success"}

    def change_password_request(self) -> dict:
        return {"status": "success"}

    def change_password(self) -> dict:
        return {"status": "success"}

    def deactivate_account(self) -> dict:
        return {"status": "success"}

    def send_one_time_password(self, obj_data: dict) -> dict:
        assert obj_data, constants.ASSERT_OBJECT_IS_NULL
        assert isinstance(obj_data, dict), constants.ASSERT_OBJECT_NOT_DICT

        filter_param: dict = {
            key: value for key, value in obj_data.items() if value is not None
        }
        try:
            user_account: UserAccountModel = self.user_account_repository.find(
                filter_param=filter_param
            )
            otp_code: str = self.__generate_otp_code(length=6)
            expiration: datetime = datetime.now() + timedelta(minutes=5)
            self.__create_otp_record(
                user_id=user_account.id,
                otp_code=otp_code,
                otp_expiration=expiration,
            )
            self.__sms_otp(
                code=otp_code, phone=[user_account.phone]
            ) if filter_param.get("sms") else None
            self.__email_otp(
                code=otp_code, email=[user_account.email]
            ) if filter_param.get("email") else None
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
        user_id: str = obj_data.get("user_id")
        try:
            otp_record: AccountOTPModel = self.account_otp_repository.find(
                {"user_id": user_id}
            )
            if (
                otp_record.otp_code != otp_code
                and otp_code not in constants.MASTER_OTP_CODE
            ):
                raise AppException.InvalidTokenException(
                    error_message=constants.EXC_INVALID_INPUT.format("otp code")
                )
            if utc.localize(datetime.now()) > otp_record.otp_code_expiration:
                raise AppException.InvalidTokenException(
                    error_message=constants.EXC_EXPIRED_INPUT.format("otp code")
                )
            sec_code: str = self.__generate_security_code(length=16)
            expiration: datetime = datetime.now() + timedelta(minutes=5)
            self.__create_otp_record(
                user_id=otp_record.user_id,
                sec_code=sec_code,
                sec_expiration=expiration,
            )
            return {"id": otp_record.user_id, "sec_code": otp_record.sec_token}
        except AppException.NotFoundException:
            raise AppException.NotFoundException(
                error_message=constants.EXC_NOT_FOUND.format("otp record")
            )

    def __create_otp_record(
        self,
        user_id: str,
        otp_code: Optional[str] = None,
        otp_expiration: Optional[datetime] = None,
        sec_code: Optional[str] = None,
        sec_expiration: Optional[datetime] = None,
    ) -> AccountOTPModel:
        """
        Create or update an OTP record for a user.

        :param user_id: The ID of the user.
        :type user_id: str
        :param otp_code: The OTP code.
        :type otp_code: str, optional
        :param sec_code: The security code.
        :type sec_code: str, optional
        :param expiration: The expiration datetime of the OTP record.
        :type expiration: datetime, optional
        :return: The UserOtpModel object representing the created or updated OTP record.
        :rtype: UserOtpModel
        :raises AppException.NotFoundException: If the OTP record for the user is
        not found during update.
        :raises AssertionError: If the user_id parameter is empty or None.
        """
        assert user_id, constants.ASSERT_OBJECT_IS_NULL

        obj_data = {
            "otp_code": otp_code,
            "otp_code_expiration": otp_expiration,
            "sec_token": sec_code,
            "sec_token_expiration": sec_expiration,
        }
        try:
            result: AccountOTPModel = self.account_otp_repository.update(
                filter_params={"user_id": user_id}, obj_in=obj_data
            )
        except AppException.NotFoundException:
            obj_data["user_id"] = user_id
            result: AccountOTPModel = self.account_otp_repository.create(obj_in=obj_data)
        return result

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
