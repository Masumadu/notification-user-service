import tempfile
import uuid

import pytest
from fastapi_pagination import Page

from app import constants
from app.core.exceptions import AppException
from app.enums import AccountStatusEnum
from app.models import BusinessAccountModel, IndividualAccountModel, UserAccountModel
from app.utils import Params
from tests.base_test_case import BaseTestCase


class TestUserAccountController(BaseTestCase):
    @pytest.mark.controller
    def test_get_all_accounts(self, test_app, caplog):
        result = self.user_account_controller.get_all_accounts(page_params=Params())

        assert result
        assert isinstance(result, Page)
        assert isinstance(result.items, list)

    @pytest.mark.controller
    def test_get_account(self, test_app, caplog):
        result = self.user_account_controller.get_account(
            obj_id=str(self.individual_account_model.id),
        )

        assert result
        assert isinstance(result, UserAccountModel)

    @pytest.mark.controller
    def test_get_account_notfound_exc(self, test_app, caplog):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.user_account_controller.get_account(obj_id=str(uuid.uuid4()))
        assert not_found.value.status_code == 404
        assert "not found" in not_found.value.error_message

    @pytest.mark.controller
    def test_register_individual(self, test_app, caplog):
        result = self.user_account_controller.register_individual(
            obj_data=self.user_account_test_data.register_individual, verification_url=""
        )
        assert result
        assert isinstance(result, UserAccountModel)

    @pytest.mark.controller
    def test_register_business(self, test_app, caplog):
        result = self.user_account_controller.register_business(
            obj_data=self.user_account_test_data.register_business, verification_url=""
        )
        assert result
        assert isinstance(result, UserAccountModel)

    @pytest.mark.controller
    def test_verify_account(self, test_app, caplog):
        result = self.user_account_controller.verify_account(token=self.access_token)
        assert result
        assert isinstance(result, str)

    @pytest.mark.controller
    def test_verify_account_notfound_exc(self, test_app, mocker, caplog):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.jwt_decode = mocker.patch(
                "app.utils.auth.jwt.decode",
                return_value=self.mock_decode_token(id=str(uuid.uuid4())),
            )
            self.user_account_controller.verify_account(token=self.access_token)
        assert not_found.value.status_code == 404
        assert "not found" in not_found.value.error_message

    @pytest.mark.controller
    def test_send_verification_link(self, test_app, caplog):
        result = self.user_account_controller.send_verification_link(
            auth_user=self.mock_decode_token(self.individual_account_model.id),
            verification_url="link",
        )
        assert result
        assert isinstance(result, UserAccountModel)

    @pytest.mark.controller
    def test_send_verification_link_account_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.user_account_controller.send_verification_link(
                auth_user=self.mock_decode_token(str(uuid.uuid4())),
                verification_url="link",
            )
        assert not_found.value.status_code == 404

    @pytest.mark.controller
    def test_update_individual_profile(self, test_app, caplog):
        result = self.user_account_controller.update_individual_profile(
            auth_user=self.mock_decode_token(self.individual_profile_model.user_id),
            obj_data=self.user_account_test_data.update_individual_profile,
        )
        assert result
        assert isinstance(result, IndividualAccountModel)

    @pytest.mark.controller
    def test_update_individual_profile_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.user_account_controller.update_individual_profile(
                auth_user=self.mock_decode_token(self.individual_profile_model.id),
                obj_data=self.user_account_test_data.update_individual_profile,
            )
        assert not_found.value.status_code == 404

    @pytest.mark.controller
    def test_update_business_profile(self, test_app, caplog):
        result = self.user_account_controller.update_business_profile(
            auth_user=self.mock_decode_token(self.business_profile_model.user_id),
            obj_data=self.user_account_test_data.update_business_profile,
        )

        assert result
        assert isinstance(result, BusinessAccountModel)

    @pytest.mark.controller
    def test_update_business_profile_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.user_account_controller.update_business_profile(
                auth_user=self.mock_decode_token(self.individual_profile_model.id),
                obj_data=self.user_account_test_data.update_business_profile,
            )
        assert not_found.value.status_code == 404

    @pytest.mark.controller
    def test_setup_profile_avatar(self, test_app):
        with tempfile.NamedTemporaryFile(delete=False) as temp_file:
            temp_file.write("data".encode("utf-8"))
            result = self.user_account_controller.setup_profile_avatar(
                auth_user=self.mock_decode_token(str(self.business_account_model.id)),
                file=self.user_account_test_data.profile_avatar(
                    file=temp_file, filename="testing.jpg"
                ),
            )

        assert result
        assert isinstance(result, UserAccountModel)

    @pytest.mark.controller
    def test_setup_profile_avatar_invalid_file_ext(self, test_app):
        with pytest.raises(AppException.BadRequestException) as bad_request:
            with tempfile.NamedTemporaryFile(delete=False) as temp_file:
                temp_file.write("data".encode("utf-8"))
                self.user_account_controller.setup_profile_avatar(
                    auth_user=self.mock_decode_token(
                        str(self.business_account_model.id)
                    ),
                    file=self.user_account_test_data.profile_avatar(
                        file=temp_file, filename="testing.pdf"
                    ),
                )
        assert bad_request.value.status_code == 400

    @pytest.mark.controller
    def test_setup_profile_avatar_invalid_file_size(self, test_app):
        with pytest.raises(AppException.BadRequestException) as bad_request:
            with tempfile.NamedTemporaryFile(delete=False) as temp_file:
                data = b"\x00" * 1024 * 1024 * 6
                temp_file.write(data)
                self.user_account_controller.setup_profile_avatar(
                    auth_user=self.mock_decode_token(
                        str(self.business_account_model.id)
                    ),
                    file=self.user_account_test_data.profile_avatar(
                        file=temp_file, filename="testing.jpg"
                    ),
                )
        assert bad_request.value.status_code == 400

    @pytest.mark.controller
    def test_login_user(self, test_app, caplog):
        result = self.user_account_controller.login_user(
            obj_data=self.user_account_test_data.user_login
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_login_user_notfound_exc(self, test_app, caplog):
        with pytest.raises(AppException.BadRequestException) as bad_request:
            self.user_account_controller.login_user(
                obj_data=self.user_account_test_data.non_existing_user_login
            )
        assert bad_request.value.status_code == 400
        assert "invalid credentials" in bad_request.value.error_message

    @pytest.mark.controller
    def test_login_user_invalid_credential_exc(self, test_app, caplog):
        with pytest.raises(AppException.BadRequestException) as bad_request:
            self.user_account_controller.login_user(
                obj_data={
                    "phone": self.individual_account_model.phone,
                    "password": "invalid",
                }
            )
        assert bad_request.value.status_code == 400
        assert "invalid credentials" in bad_request.value.error_message

    @pytest.mark.controller
    def test_login_user_disable_user_exc(self, test_app, caplog):
        with pytest.raises(AppException.BadRequestException) as bad_request:
            self.user_account_repository.update_by_id(
                obj_id=str(self.individual_account_model.id),
                obj_in={"status": AccountStatusEnum.disabled},
            )
            self.user_account_controller.login_user(
                obj_data=self.user_account_test_data.user_login
            )
        assert bad_request.value.status_code == 400
        assert "disabled" in bad_request.value.error_message

    @pytest.mark.controller
    def test_refresh_access_token(self, test_app, caplog):
        result = self.user_account_controller.refresh_access_token(
            obj_data={
                "id": str(self.individual_account_model.id),
                "refresh_token": self.refresh_token,
            }
        )

        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_refresh_access_token_notfound_exc(self, test_app, caplog):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.user_account_controller.refresh_access_token(
                obj_data={"id": str(uuid.uuid4()), "refresh_token": self.refresh_token}
            )
        assert not_found.value.status_code == 404
        assert "not found" in not_found.value.error_message

    @pytest.mark.controller
    def test_indvidual_account_profile(self, test_app, caplog):
        result = self.user_account_controller.individual_account_profile(
            auth_user=self.mock_decode_token(self.individual_account_model.id)
        )
        assert result
        assert isinstance(result, UserAccountModel)

    @pytest.mark.controller
    def test_indvidual_account_profile_notfound_exc(self, test_app, caplog):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.user_account_controller.individual_account_profile(
                auth_user=self.mock_decode_token(str(uuid.uuid4()))
            )
        assert not_found.value.status_code == 404
        assert "not found" in not_found.value.error_message

    @pytest.mark.controller
    def test_business_account_profile(self, test_app, caplog):
        result = self.user_account_controller.business_account_profile(
            auth_user=self.mock_decode_token(self.business_account_model.id)
        )
        assert result
        assert isinstance(result, UserAccountModel)

    @pytest.mark.controller
    def test_business_account_profile_notfound_exc(self, test_app, caplog):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.user_account_controller.business_account_profile(
                auth_user=self.mock_decode_token(str(uuid.uuid4()))
            )
        assert not_found.value.status_code == 404
        assert "not found" in not_found.value.error_message

    @pytest.mark.controller
    def test_generate_api_key(self, test_app, caplog):
        result = self.user_account_controller.generate_api_key(
            auth_user=self.mock_decode_token(str(self.individual_account_model.id))
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_get_account_by_apikey(self, test_app, caplog):
        response = self.user_account_controller.generate_api_key(
            auth_user=self.mock_decode_token(id=str(self.individual_account_model.id))
        )
        result = self.user_account_controller.get_account_by_api_key(
            api_key=response.get("key")
        )
        assert result
        assert isinstance(result, UserAccountModel)

    @pytest.mark.controller
    def test_get_account_by_apikey_notfound_exc(self, test_app, caplog):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.user_account_controller.get_account_by_api_key(
                api_key="-Y-cU0FkQbx9SkWhcpSX6GKL8EvvwszrEc0SXXdHghk"
            )
        assert not_found.value.status_code == 404
        assert "not found" in not_found.value.error_message

    @pytest.mark.cd
    def test_toggle_api_key_status(self, test_app, caplog):
        self.user_account_controller.generate_api_key(
            auth_user=self.mock_decode_token(str(self.individual_account_model.id))
        )
        result = self.user_account_controller.toggle_api_key_status(
            auth_user=self.mock_decode_token(str(self.individual_account_model.id))
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_toggle_api_key_status_notfound_exc(self, test_app, caplog):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.user_account_controller.toggle_api_key_status(
                auth_user=self.mock_decode_token(str(uuid.uuid4()))
            )
        assert not_found.value.status_code == 404
        assert "not found" in not_found.value.error_message

    @pytest.mark.controller
    def test_reset_password_request(self, test_app, caplog):
        result = self.user_account_controller.reset_password_request(
            obj_data=self.user_account_test_data.user_login
        )

        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_reset_password_request_notfound_exc(self, test_app, caplog):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.user_account_controller.reset_password_request(
                obj_data=self.user_account_test_data.non_existing_user_login
            )
        assert not_found.value.status_code == 404
        assert "not found" in not_found.value.error_message

    @pytest.mark.controller
    def test_reset_password(self, test_app, caplog):
        self.user_account_controller.send_one_time_password(
            obj_data={"phone": self.individual_account_model.phone}
        )
        otp_confirmation = self.user_account_controller.confirm_one_time_password(
            obj_data={
                "id": str(self.individual_account_model.id),
                "otp_code": constants.MASTER_OTP_CODE[0],
            }
        )
        result = self.user_account_controller.reset_password(
            obj_data={
                "id": str(self.individual_account_model.id),
                "new_password": "string738383",
                "sec_code": otp_confirmation.get("sec_code"),
            }
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_reset_password_notfound_exc(self, test_app, caplog):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.user_account_controller.reset_password(
                obj_data={
                    "id": str(uuid.uuid4()),
                    "new_password": "string738383",
                    "sec_code": "invalid",
                }
            )
        assert not_found.value.status_code == 404
        assert "not found" in not_found.value.error_message

    @pytest.mark.controller
    def test_reset_password_invalid_sec_code_exc(self, test_app, caplog):
        with pytest.raises(AppException.BadRequestException) as invalid_code:
            self.user_account_controller.send_one_time_password(
                obj_data={"phone": self.individual_account_model.phone}
            )
            self.user_account_controller.confirm_one_time_password(
                obj_data={
                    "id": str(self.individual_account_model.id),
                    "otp_code": constants.MASTER_OTP_CODE[0],
                }
            )
            self.user_account_controller.reset_password(
                obj_data={
                    "id": str(self.individual_account_model.id),
                    "new_password": "string738383",
                    "sec_code": "invalid",
                }
            )
        assert invalid_code.value.status_code == 400
        assert "invalid" in invalid_code.value.error_message

    @pytest.mark.controller
    def test_reset_password_expired_sec_code_exc(self, test_app, caplog):
        with pytest.raises(AppException.BadRequestException) as expired_code:
            self.user_account_controller.reset_password(
                obj_data={
                    "id": str(self.individual_account_model.id),
                    "new_password": "string738383",
                    "sec_code": "invalid",
                }
            )
        assert expired_code.value.status_code == 400
        assert "expired" in expired_code.value.error_message

    @pytest.mark.controller
    def test_change_password_request(self, test_app, caplog):
        result = self.user_account_controller.change_password_request(
            auth_user=self.mock_decode_token(str(self.individual_account_model.id))
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_change_password_request_notfound_exc(self, test_app, caplog):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.user_account_controller.change_password_request(
                auth_user=self.mock_decode_token(str(uuid.uuid4()))
            )
        assert not_found.value.status_code == 404
        assert "not found" in not_found.value.error_message

    @pytest.mark.controller
    def test_change_password(self, test_app, caplog):
        self.user_account_controller.send_one_time_password(
            obj_data={"phone": self.individual_account_model.phone}
        )
        otp_confirmation = self.user_account_controller.confirm_one_time_password(
            obj_data={
                "id": str(self.individual_account_model.id),
                "otp_code": constants.MASTER_OTP_CODE[0],
            }
        )
        result = self.user_account_controller.change_password(
            auth_user=self.mock_decode_token(self.individual_account_model.id),
            obj_data={
                "old_password": self.user_account_test_data.existing_individual.get(
                    "password"
                ),  # noqa
                "new_password": "string12345",
                "sec_code": otp_confirmation.get("sec_code"),
            },
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_change_password_invalid_old_password_exc(self, test_app, caplog):
        self.user_account_controller.send_one_time_password(
            obj_data={"phone": self.individual_account_model.phone}
        )
        otp_confirmation = self.user_account_controller.confirm_one_time_password(
            obj_data={
                "id": self.individual_account_model.id,
                "otp_code": constants.MASTER_OTP_CODE[0],
            }
        )
        with pytest.raises(AppException.BadRequestException) as invalid_password:
            self.user_account_controller.change_password(
                auth_user=self.mock_decode_token(self.individual_account_model.id),
                obj_data={
                    "old_password": "invalid",
                    "new_password": "string12345",
                    "sec_code": otp_confirmation.get("sec_code"),
                },
            )
        assert invalid_password.value.status_code == 400
        assert "invalid" in invalid_password.value.error_message

    @pytest.mark.controller
    def test_change_password_expired_sec_code_exc(self, test_app, caplog):
        with pytest.raises(AppException.BadRequestException) as expired_sec_code:
            self.user_account_controller.change_password(
                auth_user=self.mock_decode_token(self.individual_account_model.id),
                obj_data={
                    "old_password": self.user_account_test_data.existing_individual.get(
                        "password"
                    ),  # noqa
                    "new_password": "string12345",
                    "sec_code": "expired",
                },
            )
        assert expired_sec_code.value.status_code == 400
        assert "expired" in expired_sec_code.value.error_message

    @pytest.mark.controller
    def test_change_password_notfound_exc(self, test_app, caplog):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.user_account_controller.change_password(
                auth_user=self.mock_decode_token(str(uuid.uuid4())),
                obj_data={"old_password": "12345"},
            )
        assert not_found.value.status_code == 404
        assert "not found" in not_found.value.error_message

    @pytest.mark.controller
    def test_deactivate_account(self, test_app, caplog):
        result = self.user_account_controller.deactivate_account(
            auth_user=self.mock_decode_token(str(self.individual_account_model.id))
        )
        assert result is None

    @pytest.mark.controller
    def test_deactivate_account_notfound_exc(self, test_app, caplog):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.user_account_controller.deactivate_account(
                auth_user=self.mock_decode_token(str(uuid.uuid4()))
            )
        assert not_found.value.status_code == 404
        assert "not found" in not_found.value.error_message

    @pytest.mark.controller
    def test_send_one_time_password(self, test_app, caplog):
        result = self.user_account_controller.send_one_time_password(
            obj_data={
                "phone": self.individual_account_model.phone,
                "email": self.individual_account_model.email,
            }
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_send_one_time_password_notfound_exc(self, test_app, caplog):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.user_account_controller.send_one_time_password(
                obj_data={"phone": "123456789"}
            )
        assert not_found.value.status_code == 404
        assert "not found" in not_found.value.error_message

    @pytest.mark.controller
    def test_send_one_time_password_badrequest_exc(self, test_app, caplog):
        with pytest.raises(AppException.BadRequestException) as bad_request:
            self.user_account_controller.send_one_time_password(obj_data={"key": None})
        assert bad_request.value.status_code == 400
        assert "invalid" in bad_request.value.error_message

    @pytest.mark.controller
    def test_confirm_one_time_password(self, test_app, caplog):
        self.user_account_controller.send_one_time_password(
            obj_data={"phone": self.individual_account_model.phone}
        )
        result = self.user_account_controller.confirm_one_time_password(
            obj_data={
                "otp_code": constants.MASTER_OTP_CODE[0],
                "id": self.individual_account_model.id,
            }
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_confirm_one_time_password_expired_exc(self, test_app, caplog):
        with pytest.raises(AppException.BadRequestException) as expired_token:
            self.user_account_controller.confirm_one_time_password(
                obj_data={
                    "otp_code": "123kl",
                    "id": self.individual_account_model.id,
                }
            )
        assert expired_token.value.status_code == 400
        assert "expired" in expired_token.value.error_message

    @pytest.mark.controller
    def test_confirm_one_time_password_invalid_exc(self, test_app, caplog):
        with pytest.raises(AppException.BadRequestException) as invalid_token:
            self.user_account_controller.send_one_time_password(
                obj_data={"phone": self.individual_account_model.phone}
            )
            self.user_account_controller.confirm_one_time_password(
                obj_data={
                    "otp_code": "invalid",
                    "id": self.individual_account_model.id,
                }
            )
        assert invalid_token.value.status_code == 400
        assert "invalid" in invalid_token.value.error_message
