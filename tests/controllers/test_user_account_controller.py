import uuid

import pytest
from fastapi_pagination import Page

from app.core.exceptions import AppException
from app.models import UserAccountModel
from app.utils import Params
from tests.base_test_case import BaseTestCase


class TestUserAccountController(BaseTestCase):
    @pytest.mark.controller
    def test_get_all_accounts(self, test_app, caplog):
        result = self.user_account_controller.get_all_accounts(pagination=Params())

        assert result
        assert isinstance(result, Page)
        assert isinstance(result.items, list)

    @pytest.mark.controller
    def test_get_account(self, test_app, caplog):
        result = self.user_account_controller.get_account(
            obj_id=self.user_account_model.id
        )

        assert result
        assert isinstance(result, UserAccountModel)

    @pytest.mark.controller
    def test_get_account_notfound_exc(self, test_app, caplog):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.user_account_controller.get_account(obj_id=uuid.uuid4())
        assert not_found.value.status_code == 404
        assert "not found" in not_found.value.error_message

    @pytest.mark.controller
    def test_register_user(self, test_app, caplog):
        result = self.user_account_controller.register_user(
            obj_data=self.user_account_test_data.register_user, verification_url=""
        )
        assert result
        assert isinstance(result, UserAccountModel)

    @pytest.mark.controller
    def test_verify_account(self, test_app, caplog):
        result = self.user_account_controller.verify_account(token=self.access_token)
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_verify_account_notfound_exc(self, test_app, mocker, caplog):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.jwt_decode = mocker.patch(
                "app.utils.auth.jwt.decode",
                return_value=self.mock_decode_token(uuid.uuid4()),
            )
            self.user_account_controller.verify_account(token=self.access_token)
        assert not_found.value.status_code == 404
        assert "not found" in not_found.value.error_message

    @pytest.mark.controller
    def test_setup_individual_profile(self, test_app, caplog):
        result = self.user_account_controller.setup_individual_profile(
            auth_user=self.mock_decode_token(self.user_account_model.id),
            obj_data=self.user_account_test_data.setup_individual_profile,
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_setup_business_profile(self, test_app, caplog):
        result = self.user_account_controller.setup_business_profile(
            auth_user=self.mock_decode_token(self.user_account_model.id),
            obj_data=self.user_account_test_data.setup_business_profile,
        )

        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_login_user(self, test_app, caplog):
        result = self.user_account_controller.login_user(
            obj_data=self.user_account_test_data.user_login
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_login_user_badrequest_exc(self, test_app, caplog):
        with pytest.raises(AppException.BadRequest) as bad_request:
            self.user_account_controller.login_user(
                obj_data=self.user_account_test_data.non_existing_user_login
            )
        assert bad_request.value.status_code == 400
        assert "invalid credentials" in bad_request.value.error_message

    @pytest.mark.controller
    def test_refresh_access_token(self, test_app, caplog):
        result = self.user_account_controller.refresh_access_token(
            obj_data={
                "id": self.mock_decode_token(self.user_account_model.id),
                "refresh_token": self.refresh_token,
            }
        )

        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_refresh_access_token_notfound_exc(self, test_app, caplog):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.user_account_controller.refresh_access_token(
                obj_data=self.user_account_test_data.refresh_access_token
            )
        assert not_found.value.status_code == 404
        assert "not found" in not_found.value.error_message

    @pytest.mark.controller
    def test_indvidual_account_profile(self, test_app, caplog):
        result = self.user_account_controller.individual_account_profile(
            auth_user=self.mock_decode_token(self.user_account_model.id)
        )
        assert result
        assert isinstance(result, UserAccountModel)

    @pytest.mark.controller
    def test_indvidual_account_profile_notfound_exc(self, test_app, caplog):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.user_account_controller.individual_account_profile(
                auth_user=self.user_account_test_data.auth_user
            )
        assert not_found.value.status_code == 404
        assert "not found" in not_found.value.error_message

    @pytest.mark.controller
    def test_business_account_profile(self, test_app, caplog):
        result = self.user_account_controller.business_account_profile(
            auth_user=self.mock_decode_token(self.user_account_model2.id)
        )
        assert result
        assert isinstance(result, UserAccountModel)

    @pytest.mark.controller
    def test_business_account_profile_notfound_exc(self, test_app, caplog):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.user_account_controller.business_account_profile(
                auth_user=self.user_account_test_data.auth_user
            )
        assert not_found.value.status_code == 404
        assert "not found" in not_found.value.error_message

    @pytest.mark.controller
    def test_generate_api_key(self, test_app, caplog):
        result = self.user_account_controller.generate_api_key(
            auth_user=self.mock_decode_token(self.user_account_model.id)
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_toggle_api_key_status(self, test_app, caplog):
        result = self.user_account_controller.toggle_api_key_status(
            auth_user=self.mock_decode_token(self.user_account_model.id)
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_toggle_api_key_status_notfound_exc(self, test_app, mocker, caplog):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.user_account_controller.toggle_api_key_status(
                auth_user=self.user_account_test_data.auth_user
            )
        assert not_found.value.status_code == 404
        assert "not found" in not_found.value.error_message

    @pytest.mark.controller
    def test_reset_password_request(self, test_app, mocker, caplog):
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

    # @pytest.mark.controller
    # def test_reset_password(self, test_app, caplog):
    #     self.user_account_controller.send_one_time_password(
    #         obj_data={"phone": self.user_account_model.phone}
    #     )
    #     otp_confirmation = self.user_account_controller.confirm_one_time_password(
    #         obj_data={"id": self.user_account_model.id, "otp_code": "123456"}
    #     )
    #     result = self.user_account_controller.reset_password(
    #         obj_data={
    #             "id": self.mock_decode_token(self.user_account_model.id),
    #             "new_password": "string738383",
    #             "sec_code": otp_confirmation.get("sec_code"),
    #         }
    #     )
    #     assert result
    #     assert isinstance(result, dict)

    # @pytest.mark.controller
    # def test_reset_password_notfound_exc(self, test_app, caplog):
    #     with pytest.raises(AppException.NotFoundException) as not_found:
    #         otp_confirmation = self.user_account_controller.confirm_one_time_password(
    #             obj_data={"id": self.user_account_model.id, "otp_code": "123456"}
    #         )
    #         self.user_account_controller.reset_password(
    #             obj_data={
    #                 "id": self.user_account_test_data.auth_user,
    #                 "new_password": "string738383",
    #                 "sec_code": otp_confirmation.get("sec_code"),
    #             }
    #         )
    #     assert not_found.value.status_code == 404
    #     assert "not found" in not_found.value.error_message

    @pytest.mark.controller
    def test_change_password_request(self, test_app, caplog):
        result = self.user_account_controller.change_password_request(
            auth_user=self.mock_decode_token(self.user_account_model.id)
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_change_password_request_notfound_exc(self, test_app, caplog):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.user_account_controller.change_password_request(
                auth_user=self.user_account_test_data.auth_user
            )
        assert not_found.value.status_code == 404
        assert "not found" in not_found.value.error_message

    # @pytest.mark.controller
    # def test_change_password(self, test_app, caplog):
    #     otp_confirmation = self.user_account_controller.confirm_one_time_password(
    #         obj_data={"id": self.user_account_model.id, "otp_code": "123456"}
    #     )
    #     result = self.user_account_controller.change_password(
    #         auth_user=self.mock_decode_token(self.user_account_model.id),
    #         obj_data={
    #             "old_password": "string",
    #             "new_password": "string12345",
    #             "sec_code": otp_confirmation.get("sec_code"),
    #         },
    #     )
    #     assert result
    #     assert isinstance(result, dict)

    # @pytest.mark.controller
    # def test_change_password_notfound_exc(self, test_app, caplog):
    #     with pytest.raises(AppException.NotFoundException) as not_found:
    #         otp_confirmation = self.user_account_controller.confirm_one_time_password(
    #             obj_data={"id": self.user_account_model.id, "otp_code": "123456"}
    #         )
    #         self.user_account_controller.change_password(
    #             auth_user=self.user_account_test_data.auth_user,
    #             obj_data={
    #                 "old_password": "string",
    #                 "new_password": "string12345",
    #                 "sec_code": otp_confirmation.get("sec_code"),
    #             },
    #         )
    #     assert not_found.value.status_code == 404
    #     assert "not found" in not_found.value.error_message

    @pytest.mark.controller
    def test_deactivate_account(self, test_app, caplog):
        result = self.user_account_controller.deactivate_account(
            auth_user=self.mock_decode_token(self.user_account_model.id)
        )
        assert result is None
        assert isinstance(result, type(None))

    @pytest.mark.controller
    def test_deactivate_account_notfound_exc(self, test_app, caplog):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.user_account_controller.deactivate_account(
                auth_user=self.user_account_test_data.auth_user
            )
        assert not_found.value.status_code == 404
        assert "not found" in not_found.value.error_message

    # @pytest.mark.controller
    # def test_send_one_time_password(self, test_app, caplog):
    #     result = self.user_account_controller.send_one_time_password(
    #         obj_data={
    #             "phone": self.user_account_model.phone,
    #             "sms": True,
    #             "email": False,
    #         }
    #     )
    #     assert result
    #     assert isinstance(result, dict)

    # @pytest.mark.controller
    # def test_send_one_time_password_notfound_exc(self, test_app, caplog):
    #     with pytest.raises(AppException.NotFoundException) as not_found:
    #         self.user_account_controller.send_one_time_password(
    #             obj_data={"phone": "123456789", "sms": True, "email": False}
    #         )
    #     assert not_found.value.status_code == 404
    #     assert "not found" in not_found.value.error_message

    # @pytest.mark.controller
    # def test_confirm_one_time_password(self, test_app, caplog):
    #     result = self.user_account_controller.confirm_one_time_password(
    #         obj_data={
    #             "otp_code": constants.MASTER_OTP_CODE,
    #             "id": self.mock_decode_token(self.user_account_model.id),
    #         }
    #     )
    #     assert result
    #     assert isinstance(result, dict)

    # @pytest.mark.controller
    # def test_confirm_one_time_password_operationerror_exc(self, test_app, caplog):
    #     with pytest.raises(AppException.OperationError) as operation_error:
    #         self.user_account_controller.confirm_one_time_password(
    #             obj_data={
    #                 "otp_code": "123456",
    #                 "id": self.mock_decode_token(self.user_account_model.id),
    #             }
    #         )
    #     assert operation_error.value.status_code == 400
    #     assert "not found" in operation_error.value.error_message
