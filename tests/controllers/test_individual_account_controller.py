import tempfile
import uuid

import pytest
from fastapi_pagination import Page, Params
from quantum_notify_auth.util import AccountStatusEnum

from app import constants
from app.core.exceptions import AppException
from app.models import IndividualAccountModel, UserAccountModel
from tests.base_test_case import BaseTestCase


class TestIndividualAccountController(BaseTestCase):
    @pytest.mark.controller
    def test_get_all_accounts(self, test_app):
        result = self.individual_account_controller.get_all_accounts(
            page_params=Params()
        )

        assert result
        assert isinstance(result, Page)
        assert isinstance(result.items, list)
        assert all([isinstance(obj, UserAccountModel) for obj in result.items])

    @pytest.mark.controller
    def test_get_account(self, test_app):
        result = self.individual_account_controller.get_account(
            obj_id=str(self.individual_account_model.id),
        )
        assert result
        assert isinstance(result, UserAccountModel)

    @pytest.mark.controller
    def test_get_account_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.individual_account_controller.get_account(obj_id=str(uuid.uuid4()))
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_register_individual(self, test_app):
        result = self.individual_account_controller.register_account(
            obj_data=self.individual_account_test_data.register_individual,
            verification_url="",
        )
        assert result
        assert isinstance(result, UserAccountModel)

    @pytest.mark.controller
    def test_verify_email(self, test_app):
        result = self.individual_account_controller.verify_email(token=self.access_token)
        assert result
        assert isinstance(result, str)

    @pytest.mark.controller
    def test_verify_email_account_notfound_exc(self, test_app, mocker):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.jwt_decode = mocker.patch(
                "app.utils.auth.jwt.decode",
                return_value=self.mock_decode_token(id=str(uuid.uuid4())),
            )
            self.individual_account_controller.verify_email(token=self.access_token)
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_verify_phone(self, test_app):
        self.individual_account_controller.send_one_time_password(
            obj_data={"phone": self.individual_account_model.phone}
        )
        result = self.individual_account_controller.verify_phone(
            phone=self.individual_account_model.phone, otp=constants.MASTER_OTP_CODE[0]
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_verify_phone_account_not_found(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.individual_account_controller.send_one_time_password(
                obj_data={"phone": self.individual_account_model.phone}
            )
            self.individual_account_controller.verify_phone(
                phone="0200909090", otp=constants.MASTER_OTP_CODE[0]
            )
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_send_verification_link(self, test_app):
        result = self.individual_account_controller.send_verification_link(
            auth_user=self.mock_decode_token(str(self.individual_account_model.id)),
            verification_url="link",
        )
        assert result
        assert isinstance(result, UserAccountModel)

    @pytest.mark.controller
    def test_send_verification_link_account_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.individual_account_controller.send_verification_link(
                auth_user=self.mock_decode_token(str(uuid.uuid4())),
                verification_url="link",
            )
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_update_profile(self, test_app):
        result = self.individual_account_controller.update_profile(
            auth_user=self.mock_decode_token(str(self.individual_account_model.id)),
            obj_data=self.individual_account_test_data.update_profile,
        )
        assert result
        assert isinstance(result, IndividualAccountModel)

    @pytest.mark.controller
    def test_update_profile_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.individual_account_controller.update_profile(
                auth_user=self.mock_decode_token(
                    str(self.business_user_account_model.id)
                ),
                obj_data=self.individual_account_test_data.update_profile,
            )
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_setup_avatar(self, test_app):
        with tempfile.NamedTemporaryFile(delete=False) as temp_file:
            temp_file.write("data".encode("utf-8"))
            result = self.individual_account_controller.setup_avatar(
                auth_user=self.mock_decode_token(str(self.individual_account_model.id)),
                file=self.individual_account_test_data.avatar(
                    file=temp_file, filename="testing.jpg"
                ),
            )

        assert result
        assert isinstance(result, UserAccountModel)

    @pytest.mark.controller
    def test_setup_profile_avatar_invalid_file_ext(self, test_app):
        with pytest.raises(AppException.BadRequestException) as exception:
            with tempfile.NamedTemporaryFile(delete=False) as temp_file:
                temp_file.write("data".encode("utf-8"))
                self.individual_account_controller.setup_avatar(
                    auth_user=self.mock_decode_token(
                        str(self.individual_account_model.id)
                    ),
                    file=self.individual_account_test_data.avatar(
                        file=temp_file, filename="testing.pdf"
                    ),
                )
        assert exception.value.status_code == 400

    @pytest.mark.controller
    def test_setup_profile_avatar_invalid_file_size(self, test_app):
        with pytest.raises(AppException.BadRequestException) as exception:
            with tempfile.NamedTemporaryFile(delete=False) as temp_file:
                data = b"\x00" * 1024 * 1024 * 6
                temp_file.write(data)
                self.individual_account_controller.setup_avatar(
                    auth_user=self.mock_decode_token(
                        str(self.individual_account_model.id)
                    ),
                    file=self.individual_account_test_data.avatar(
                        file=temp_file, filename="testing.jpg"
                    ),
                )
        assert exception.value.status_code == 400

    @pytest.mark.controller
    def test_account_login(self, test_app):
        result = self.individual_account_controller.account_login(
            obj_data=self.individual_account_test_data.account_login
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_account_login_notfound_exc(self, test_app):
        with pytest.raises(AppException.BadRequestException) as exception:
            self.individual_account_controller.account_login(
                obj_data={
                    "phone": self.business_user_account_model.phone,
                    "password": "password",
                }
            )
        assert exception.value.status_code == 400

    @pytest.mark.controller
    def test_account_login_invalid_credential_exc(self, test_app):
        with pytest.raises(AppException.BadRequestException) as exception:
            self.individual_account_controller.account_login(
                obj_data={
                    "phone": self.individual_account_model.phone,
                    "password": "invalid",
                }
            )
        assert exception.value.status_code == 400

    @pytest.mark.controller
    def test_login_user_disable_user_exc(self, test_app):
        with pytest.raises(AppException.BadRequestException) as exception:
            self.user_account_repository.update_by_id(
                obj_id=str(self.individual_account_model.id),
                obj_in={"status": AccountStatusEnum.disabled},
            )
            self.individual_account_controller.account_login(
                obj_data=self.individual_account_test_data.account_login
            )
        assert exception.value.status_code == 400

    @pytest.mark.controller
    def test_refresh_access_token(self, test_app):
        result = self.individual_account_controller.refresh_access_token(
            obj_data={
                "id": str(self.individual_account_model.id),
                "refresh_token": self.refresh_token,
            }
        )

        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_refresh_access_token_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.individual_account_controller.refresh_access_token(
                obj_data={"id": str(uuid.uuid4()), "refresh_token": self.refresh_token}
            )
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_account_profile(self, test_app):
        result = self.individual_account_controller.account_profile(
            auth_user=self.mock_decode_token(self.individual_account_model.id)
        )
        assert result
        assert isinstance(result, UserAccountModel)

    @pytest.mark.controller
    def test_account_profile_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.individual_account_controller.account_profile(
                auth_user=self.mock_decode_token(str(uuid.uuid4()))
            )
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_generate_api_key(self, test_app):
        result = self.individual_account_controller.generate_api_key(
            auth_user=self.mock_decode_token(str(self.individual_account_model.id))
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_get_account_by_apikey(self, test_app):
        response = self.individual_account_controller.generate_api_key(
            auth_user=self.mock_decode_token(id=str(self.individual_account_model.id))
        )
        result = self.individual_account_controller.get_account_by_api_key(
            api_key=response.get("key")
        )
        assert result
        assert isinstance(result, UserAccountModel)

    @pytest.mark.controller
    def test_get_account_by_apikey_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.individual_account_controller.get_account_by_api_key(
                api_key="-Y-cU0FkQbx9SkWhcpSX6GKL8EvvwszrEc0SXXdHghk"
            )
        assert exception.value.status_code == 404

    @pytest.mark.cd
    def test_toggle_api_key_status(self, test_app):
        self.individual_account_controller.generate_api_key(
            auth_user=self.mock_decode_token(str(self.individual_account_model.id))
        )
        result = self.individual_account_controller.toggle_api_key_status(
            auth_user=self.mock_decode_token(str(self.individual_account_model.id))
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_toggle_api_key_status_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.individual_account_controller.toggle_api_key_status(
                auth_user=self.mock_decode_token(str(uuid.uuid4()))
            )
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_reset_password_request(self, test_app):
        result = self.individual_account_controller.reset_password_request(
            obj_data={"phone": self.individual_account_model.phone}
        )

        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_reset_password_request_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.individual_account_controller.reset_password_request(
                obj_data={"phone": self.business_user_account_model.phone}
            )
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_reset_password(self, test_app):
        self.individual_account_controller.send_one_time_password(
            obj_data={"phone": self.individual_account_model.phone}
        )
        otp_confirmation = self.individual_account_controller.confirm_one_time_password(
            obj_data={
                "id": str(self.individual_account_model.id),
                "otp_code": constants.MASTER_OTP_CODE[0],
            }
        )
        result = self.individual_account_controller.reset_password(
            obj_data={
                "id": str(self.individual_account_model.id),
                "new_password": "string738383",
                "sec_code": otp_confirmation.get("sec_code"),
            }
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_reset_password_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.individual_account_controller.reset_password(
                obj_data={
                    "id": str(uuid.uuid4()),
                    "new_password": "string738383",
                    "sec_code": "invalid",
                }
            )
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_reset_password_invalid_sec_code_exc(self, test_app):
        with pytest.raises(AppException.BadRequestException) as exception:
            self.individual_account_controller.send_one_time_password(
                obj_data={"phone": self.individual_account_model.phone}
            )
            self.individual_account_controller.confirm_one_time_password(
                obj_data={
                    "id": str(self.individual_account_model.id),
                    "otp_code": constants.MASTER_OTP_CODE[0],
                }
            )
            self.individual_account_controller.reset_password(
                obj_data={
                    "id": str(self.individual_account_model.id),
                    "new_password": "string738383",
                    "sec_code": "invalid",
                }
            )
        assert exception.value.status_code == 400

    @pytest.mark.controller
    def test_reset_password_expired_sec_code_exc(self, test_app):
        with pytest.raises(AppException.BadRequestException) as exception:
            self.individual_account_controller.reset_password(
                obj_data={
                    "id": str(self.individual_account_model.id),
                    "new_password": "string738383",
                    "sec_code": "invalid",
                }
            )
        assert exception.value.status_code == 400

    @pytest.mark.controller
    def test_change_password_request(self, test_app):
        result = self.individual_account_controller.change_password_request(
            auth_user=self.mock_decode_token(str(self.individual_account_model.id))
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_change_password_request_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.individual_account_controller.change_password_request(
                auth_user=self.mock_decode_token(str(uuid.uuid4()))
            )
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_change_password(self, test_app):
        self.individual_account_controller.send_one_time_password(
            obj_data={"phone": self.individual_account_model.phone}
        )
        otp_confirmation = self.individual_account_controller.confirm_one_time_password(
            obj_data={
                "id": str(self.individual_account_model.id),
                "otp_code": constants.MASTER_OTP_CODE[0],
            }
        )
        result = self.individual_account_controller.change_password(
            auth_user=self.mock_decode_token(self.individual_account_model.id),
            obj_data={
                "old_password": self.individual_account_test_data.existing_individual.get(
                    "password"
                ),  # noqa
                "new_password": "string12345",
                "sec_code": otp_confirmation.get("sec_code"),
            },
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_change_password_invalid_old_password_exc(self, test_app):
        self.individual_account_controller.send_one_time_password(
            obj_data={"phone": self.individual_account_model.phone}
        )
        otp_confirmation = self.individual_account_controller.confirm_one_time_password(
            obj_data={
                "id": self.individual_account_model.id,
                "otp_code": constants.MASTER_OTP_CODE[0],
            }
        )
        with pytest.raises(AppException.BadRequestException) as exception:
            self.individual_account_controller.change_password(
                auth_user=self.mock_decode_token(self.individual_account_model.id),
                obj_data={
                    "old_password": "invalid",
                    "new_password": "string12345",
                    "sec_code": otp_confirmation.get("sec_code"),
                },
            )
        assert exception.value.status_code == 400

    @pytest.mark.controller
    def test_change_password_expired_sec_code_exc(self, test_app):
        with pytest.raises(AppException.BadRequestException) as exception:
            self.individual_account_controller.change_password(
                auth_user=self.mock_decode_token(self.individual_account_model.id),
                obj_data={
                    "old_password": self.individual_account_test_data.existing_individual.get(
                        "password"
                    ),  # noqa
                    "new_password": "string12345",
                    "sec_code": "expired",
                },
            )
        assert exception.value.status_code == 400

    @pytest.mark.controller
    def test_change_password_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.individual_account_controller.change_password(
                auth_user=self.mock_decode_token(str(uuid.uuid4())),
                obj_data={"old_password": "12345"},
            )
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_deactivate_account(self, test_app):
        result = self.individual_account_controller.deactivate_account(
            auth_user=self.mock_decode_token(str(self.individual_account_model.id))
        )
        assert result is None

    @pytest.mark.controller
    def test_deactivate_account_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.individual_account_controller.deactivate_account(
                auth_user=self.mock_decode_token(str(uuid.uuid4()))
            )
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_send_one_time_password(self, test_app):
        result = self.individual_account_controller.send_one_time_password(
            obj_data={
                "phone": self.individual_account_model.phone,
                "email": self.individual_account_model.email,
            }
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_send_one_time_password_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.individual_account_controller.send_one_time_password(
                obj_data={"phone": "123456789"}
            )
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_send_one_time_password_bad_request_exc(self, test_app):
        with pytest.raises(AppException.BadRequestException) as exception:
            self.individual_account_controller.send_one_time_password(
                obj_data={"key": None}
            )
        assert exception.value.status_code == 400

    @pytest.mark.controller
    def test_confirm_one_time_password(self, test_app):
        self.individual_account_controller.send_one_time_password(
            obj_data={"phone": self.individual_account_model.phone}
        )
        result = self.individual_account_controller.confirm_one_time_password(
            obj_data={
                "otp_code": constants.MASTER_OTP_CODE[0],
                "id": self.individual_account_model.id,
            }
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_confirm_one_time_password_expired_exc(self, test_app):
        with pytest.raises(AppException.BadRequestException) as exception:
            self.individual_account_controller.confirm_one_time_password(
                obj_data={
                    "otp_code": "123kl",
                    "id": self.individual_account_model.id,
                }
            )
        assert exception.value.status_code == 400

    @pytest.mark.controller
    def test_confirm_one_time_password_invalid_exc(self, test_app):
        with pytest.raises(AppException.BadRequestException) as exception:
            self.individual_account_controller.send_one_time_password(
                obj_data={"phone": self.individual_account_model.phone}
            )
            self.individual_account_controller.confirm_one_time_password(
                obj_data={
                    "otp_code": "invalid",
                    "id": self.individual_account_model.id,
                }
            )
        assert exception.value.status_code == 400
