import uuid

import pytest
from fastapi_pagination import Page, Params
from quantum_notify_auth.constants import AccountStatusEnum
from quantum_notify_auth.exceptions import AppException

from app.models import BusinessAccountModel, BusinessAccountUserModel, UserAccountModel
from tests.base_test_case import BaseTestCase


class TestBusinessAccountController(BaseTestCase):
    @pytest.mark.controller
    def test_get_accounts(self, test_app):
        result = self.business_account_controller.get_accounts(
            page_params=Params(), business_id=None
        )

        assert result
        assert isinstance(result, Page)
        assert isinstance(result.items, list)
        assert all([isinstance(obj, BusinessAccountModel) for obj in result.items])

    @pytest.mark.controller
    def test_get_business_account(self, test_app):
        result = self.business_account_controller.get_accounts(
            page_params=Params(), business_id=self.business_account_model.id
        )

        assert result
        assert isinstance(result, Page)
        assert isinstance(result.items, list)
        assert all([isinstance(obj, BusinessAccountModel) for obj in result.items])

    @pytest.mark.controller
    def test_get_users(self, test_app):
        self.business_account_repository.update_by_id(
            obj_id=self.business_account_model.id,
            obj_in={"user_id": self.business_admin_account_model.id},
        )
        result = self.business_account_controller.get_users(
            business_id=self.business_account_model.id,
            page_params=Params(),
            user_id=None,
        )
        assert result
        assert isinstance(result, Page)
        assert isinstance(result.items, list)
        assert all([isinstance(obj, BusinessAccountUserModel) for obj in result.items])

    @pytest.mark.controller
    def test_get_business_users(self, test_app):
        self.business_account_repository.update_by_id(
            obj_id=self.business_account_model.id,
            obj_in={"user_id": self.business_admin_account_model.id},
        )
        result = self.business_account_controller.get_users(
            business_id=self.business_account_model.id,
            page_params=Params(),
            user_id=self.business_account_model.id,
        )
        assert result
        assert isinstance(result, Page)
        assert isinstance(result.items, list)
        assert all([isinstance(obj, BusinessAccountUserModel) for obj in result.items])

    @pytest.mark.controller
    def test_get_business_admin(self, test_app):
        self.business_account_repository.update_by_id(
            obj_id=self.business_account_model.id,
            obj_in={"user_id": self.business_admin_account_model.id},
        )
        result = self.business_account_controller.get_admin(
            self.business_account_model.id
        )

        assert result
        assert isinstance(result, UserAccountModel)

    @pytest.mark.controller
    def test_get_business_admin_not_found(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            business = self.business_account_controller.register(
                obj_data=self.business_account_test_data.register_business,
                auth_user=self.mock_decode_token(str(self.super_admin_account_model.id)),
            )
            self.business_account_controller.get_admin(business.id)
        assert not_found.value.status_code == 404

    @pytest.mark.controller
    def test_register(self, test_app):
        result = self.business_account_controller.register(
            obj_data=self.business_account_test_data.register_business,
            auth_user=self.mock_decode_token(str(self.super_admin_account_model.id)),
        )
        assert result
        assert isinstance(result, BusinessAccountModel)

    @pytest.mark.controller
    def test_registration_approval(self, test_app):
        result = self.business_account_controller.registration_approval(
            obj_data={"business_id": self.business_account_model.id, "approve": True},
            auth_user=self.mock_decode_token(str(self.business_admin_account_model.id)),
        )
        assert result
        assert isinstance(result, BusinessAccountModel)

    @pytest.mark.controller
    def test_registration_approval_denied(self, test_app):
        result = self.business_account_controller.registration_approval(
            obj_data={"business_id": self.business_account_model.id, "approve": False},
            auth_user=self.mock_decode_token(str(self.business_admin_account_model.id)),
        )
        assert result
        assert isinstance(result, BusinessAccountModel)

    @pytest.mark.controller
    def test_registration_approval_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.business_account_controller.registration_approval(
                obj_data={"business_id": self.user_role_model.id, "approve": True},
                auth_user=self.mock_decode_token(
                    str(self.business_admin_account_model.id)
                ),
            )
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_update_business_account(self, test_app):
        self.business_account_repository.update_by_id(
            self.business_account_model.id,
            {"user_id": self.business_admin_account_model.id},
        )
        result = self.business_account_controller.update_business(
            obj_data={"trade_mark": "name"}, obj_id=str(self.business_account_model.id)
        )
        assert result
        assert isinstance(result, BusinessAccountModel)

    @pytest.mark.controller
    def test_update_business_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.business_account_controller.update_business(
                obj_data={"trade_mark": "mark"},
                obj_id=str(self.business_admin_account_model.id),
            )
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_create_admin_account(self, test_app):
        self.business_account_repository.update_by_id(
            obj_id=self.business_account_model.id, obj_in={"approved": True}
        )
        result = self.business_account_controller.create_admin_account(
            obj_data=self.business_account_test_data.register_admin_account,
            business_id=self.business_account_model.id,
            verification_url="http",
            auth_user=self.mock_decode_token(str(self.business_admin_account_model.id)),
        )
        assert result
        assert isinstance(result, UserAccountModel)

    @pytest.mark.controller
    def test_create_admin_account_pending_approval_exc(self, test_app):
        with pytest.raises(AppException.BadRequestException) as exception:
            self.business_account_controller.create_admin_account(
                obj_data=self.business_account_test_data.register_admin_account,
                business_id=self.business_account_model.id,
                verification_url="http",
                auth_user=self.mock_decode_token(
                    str(self.business_admin_account_model.id)
                ),
            )
        assert exception.value.status_code == 400

    @pytest.mark.controller
    def test_create_admin_account_existing_exc(self, test_app):
        with pytest.raises(AppException.BadRequestException) as exception:
            self.business_account_repository.update_by_id(
                obj_id=self.business_account_model.id,
                obj_in={"user_id": self.business_admin_account_model.id},
            )
            self.business_account_controller.create_admin_account(
                obj_data=self.business_account_test_data.register_admin_account,
                verification_url="http",
                business_id=self.business_account_model.id,
                auth_user=self.mock_decode_token(
                    str(self.business_admin_account_model.id)
                ),
            )
        assert exception.value.status_code == 400

    @pytest.mark.controller
    def test_create_admin_account_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.business_account_controller.create_admin_account(
                obj_data=self.business_account_test_data.register_admin_account,
                business_id=str(uuid.uuid4()),
                verification_url="http",
                auth_user=self.mock_decode_token(
                    str(self.business_admin_account_model.id)
                ),
            )
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_create_user_account(self, test_app):
        self.business_account_repository.update_by_id(
            obj_id=self.business_account_model.id,
            obj_in={"user_id": self.business_admin_account_model.id},
        )
        result = self.business_account_controller.create_user_account(
            obj_data=self.business_account_test_data.register_user_account(),
            verification_url="http",
            business_id=self.business_account_model.id,
            auth_user=self.mock_decode_token(str(self.business_admin_account_model.id)),
        )
        assert result
        assert isinstance(result, BusinessAccountUserModel)

    @pytest.mark.controller
    def test_create_user_account_limit_exception(self, test_app):
        with pytest.raises(AppException.BadRequestException) as bad_request:
            self.business_account_repository.update_by_id(
                obj_id=self.business_account_model.id,
                obj_in={"user_id": self.business_admin_account_model.id},
            )
            self.business_account_controller.create_user_account(
                obj_data=self.business_account_test_data.register_user_account(),
                verification_url="http",
                business_id=self.business_account_model.id,
                auth_user=self.mock_decode_token(
                    str(self.business_admin_account_model.id)
                ),
            )
            self.business_account_controller.create_user_account(
                obj_data=self.business_account_test_data.register_user_account(
                    email="test@test.com", phone="233247899990"
                ),
                verification_url="http",
                business_id=self.business_account_model.id,
                auth_user=self.mock_decode_token(
                    str(self.business_admin_account_model.id)
                ),
            )
        assert bad_request.value.status_code == 400

    @pytest.mark.controller
    def test_create_user_account_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.business_account_controller.create_user_account(
                obj_data=self.business_account_test_data.register_user_account,
                verification_url="http",
                business_id=str(uuid.uuid4()),
                auth_user=self.mock_decode_token(
                    str(self.business_admin_account_model.id)
                ),
            )
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_verify_email(self, test_app):
        result = self.business_account_controller.verify_email(token=self.access_token)
        assert result
        assert isinstance(result, str)

    @pytest.mark.controller
    def test_verify_email_account_notfound_exc(self, test_app, mocker):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.jwt_decode = mocker.patch(
                "quantum_notify_auth.utils.util.jwt.decode",
                return_value=self.mock_decode_token(id=str(uuid.uuid4())),
            )
            self.business_account_controller.verify_email(token=self.access_token)
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_verify_phone(self, test_app):
        self.business_account_controller.send_one_time_password(
            obj_data={"phone": self.business_user_account_model.phone}
        )
        result = self.business_account_controller.verify_phone(
            phone=self.business_user_account_model.phone,
            otp=self.random_choices(),
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_verify_phone_account_not_found(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.business_account_controller.send_one_time_password(
                obj_data={"phone": self.business_user_account_model.phone}
            )
            self.business_account_controller.verify_phone(
                phone="0245670098", otp=self.random_choices()
            )
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_send_verification_link(self, test_app):
        result = self.business_account_controller.send_email_verification_link(
            auth_user=self.mock_decode_token(str(self.business_user_account_model.id)),
            verification_url="http",
        )
        assert result
        assert isinstance(result, UserAccountModel)

    @pytest.mark.controller
    def test_send_verification_link_account_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.business_account_controller.send_email_verification_link(
                auth_user=self.mock_decode_token(str(uuid.uuid4())),
                verification_url="http",
            )
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_login(self, test_app):
        result = self.business_account_controller.login(
            obj_data=self.business_account_test_data.account_login
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_login_user_notfound_exc(self, test_app):
        with pytest.raises(AppException.BadRequestException) as exception:
            self.business_account_controller.login(
                obj_data={"email": "invalid@test.com", "password": "password"}
            )
        assert exception.value.status_code == 400

    @pytest.mark.controller
    def test_login_invalid_credential_exc(self, test_app):
        with pytest.raises(AppException.BadRequestException) as exception:
            self.business_account_controller.login(
                obj_data={
                    "email": self.business_admin_account_model.email,
                    "password": "invalid",
                }
            )
        assert exception.value.status_code == 400

    @pytest.mark.controller
    def test_login_disable_user_exc(self, test_app):
        with pytest.raises(AppException.BadRequestException) as exception:
            self.user_account_repository.update_by_id(
                obj_id=str(self.business_admin_account_model.id),
                obj_in={"status": AccountStatusEnum.disabled.value},
            )
            self.business_account_controller.login(
                obj_data=self.business_account_test_data.account_login
            )
        assert exception.value.status_code == 400

    @pytest.mark.controller
    def test_refresh_token(self, test_app):
        result = self.business_account_controller.refresh_token(
            obj_data={
                "id": str(self.business_admin_account_model.id),
                "refresh_token": self.refresh_token,
            }
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_refresh_token_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.business_account_controller.refresh_token(
                obj_data={"id": str(uuid.uuid4()), "refresh_token": self.refresh_token}
            )
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_user_profile(self, test_app):
        result = self.business_account_controller.user_profile(
            auth_user=self.mock_decode_token(self.business_user_profile_model.id)
        )
        assert result
        assert isinstance(result, BusinessAccountUserModel)

    @pytest.mark.controller
    def test_user_profile_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.business_account_controller.user_profile(
                auth_user=self.mock_decode_token(str(uuid.uuid4()))
            )
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_admin_profile(self, test_app):
        result = self.business_account_controller.admin_profile(
            auth_user=self.mock_decode_token(self.business_admin_account_model.id)
        )
        assert result
        assert isinstance(result, UserAccountModel)

    @pytest.mark.controller
    def test_admin_profile_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.business_account_controller.admin_profile(
                auth_user=self.mock_decode_token(str(uuid.uuid4()))
            )
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_generate_api_key(self, test_app):
        result = self.business_account_controller.generate_api_key(
            auth_user=self.mock_decode_token(str(self.business_admin_account_model.id))
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_generate_api_key_bad_request(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.business_account_controller.generate_api_key(
                auth_user=self.mock_decode_token(str(uuid.uuid4()))
            )
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_get_account_by_apikey(self, test_app):
        response = self.business_account_controller.generate_api_key(
            auth_user=self.mock_decode_token(
                id=str(self.business_admin_account_model.id)
            )
        )
        result = self.business_account_controller.get_account_by_api_key(
            api_key=response.get("key")
        )
        assert result
        assert isinstance(result, UserAccountModel)

    @pytest.mark.controller
    def test_get_account_by_apikey_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.business_account_controller.get_account_by_api_key(
                api_key="-Y-cU0FkQbx9SkWhcpSX6GKL8EvvwszrEc0SXXdHghk"
            )
        assert exception.value.status_code == 404

    @pytest.mark.cd
    def test_toggle_api_key_status(self, test_app):
        self.business_account_controller.generate_api_key(
            auth_user=self.mock_decode_token(str(self.business_admin_account_model.id))
        )
        result = self.business_account_controller.toggle_api_key_status(
            auth_user=self.mock_decode_token(str(self.business_admin_account_model.id))
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_toggle_api_key_status_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.business_account_controller.toggle_api_key_status(
                auth_user=self.mock_decode_token(str(uuid.uuid4()))
            )
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_reset_password_request(self, test_app):
        result = self.business_account_controller.reset_password_request(
            email=self.business_user_account_model.email
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_reset_password_request_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.business_account_controller.reset_password_request(
                email="invalid@example.com"
            )
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_reset_temporal_password(self, test_app):
        self.user_account_repository.update_by_id(
            obj_id=str(self.business_admin_account_model.id),
            obj_in={"temporal_password": True},
        )
        result = self.business_account_controller.reset_temporal_password(
            obj_data=self.business_account_test_data.reset_temporal_password
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_reset_temporal_password_not_set_exc(self, test_app):
        with pytest.raises(AppException.BadRequestException) as exception:
            self.business_account_controller.reset_temporal_password(
                obj_data=self.business_account_test_data.reset_temporal_password
            )
        assert exception.value.status_code == 400

    @pytest.mark.controller
    def test_reset_temporal_password_notfound_exc(self, test_app):
        with pytest.raises(AppException.BadRequestException) as exception:
            data = self.business_account_test_data.reset_temporal_password.copy()
            data["email"] = "invalid@mail.com"
            self.business_account_controller.reset_temporal_password(obj_data=data)
        assert exception.value.status_code == 400

    @pytest.mark.controller
    def test_reset_temporal_password_invalid_password_exc(self, test_app):
        with pytest.raises(AppException.BadRequestException) as exception:
            self.user_account_repository.update_by_id(
                obj_id=str(self.business_admin_account_model.id),
                obj_in={"temporal_password": True},
            )
            data = self.business_account_test_data.reset_temporal_password.copy()
            data["temporal_password"] = "invalid@mail.com"
            self.business_account_controller.reset_temporal_password(obj_data=data)
        assert exception.value.status_code == 400

    @pytest.mark.controller
    def test_reset_password(self, test_app):
        self.business_account_controller.send_one_time_password(
            obj_data={"phone": self.business_admin_account_model.phone}
        )
        otp_confirmation = self.business_account_controller.confirm_one_time_password(
            obj_data={
                "id": str(self.business_admin_account_model.id),
                "otp_code": self.random_choices(),
            }
        )
        result = self.business_account_controller.reset_password(
            obj_data={
                "id": str(self.business_admin_account_model.id),
                "new_password": "string738383",
                "sec_code": otp_confirmation.get("sec_code"),
            }
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_reset_password_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.business_account_controller.reset_password(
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
            self.business_account_controller.send_one_time_password(
                obj_data={"phone": self.business_user_account_model.phone}
            )
            self.business_account_controller.confirm_one_time_password(
                obj_data={
                    "id": str(self.business_user_account_model.id),
                    "otp_code": self.random_choices(),
                }
            )
            self.business_account_controller.reset_password(
                obj_data={
                    "id": str(self.business_user_account_model.id),
                    "new_password": "string738383",
                    "sec_code": "invalid",
                }
            )
        assert exception.value.status_code == 400

    @pytest.mark.controller
    def test_reset_password_expired_sec_code_exc(self, test_app):
        with pytest.raises(AppException.BadRequestException) as exception:
            self.business_account_controller.reset_password(
                obj_data={
                    "id": str(self.business_admin_account_model.id),
                    "new_password": "string738383",
                    "sec_code": "invalid",
                }
            )
        assert exception.value.status_code == 400

    @pytest.mark.controller
    def test_change_password_request(self, test_app):
        result = self.business_account_controller.change_password_request(
            auth_user=self.mock_decode_token(str(self.business_user_account_model.id))
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_change_password_request_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.business_account_controller.change_password_request(
                auth_user=self.mock_decode_token(str(uuid.uuid4()))
            )
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_change_password(self, test_app):
        self.business_account_controller.send_one_time_password(
            obj_data={"phone": self.business_user_account_model.phone}
        )
        otp_confirmation = self.business_account_controller.confirm_one_time_password(
            obj_data={
                "id": str(self.business_user_account_model.id),
                "otp_code": self.random_choices(),
            }
        )
        result = self.business_account_controller.change_password(
            auth_user=self.mock_decode_token(self.business_user_account_model.id),
            obj_data={
                "old_password": self.business_account_test_data.existing_business_user.get(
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
        self.business_account_controller.send_one_time_password(
            obj_data={"phone": self.business_user_account_model.phone}
        )
        otp_confirmation = self.business_account_controller.confirm_one_time_password(
            obj_data={
                "id": self.business_user_account_model.id,
                "otp_code": self.random_choices(),
            }
        )
        with pytest.raises(AppException.BadRequestException) as exception:
            self.business_account_controller.change_password(
                auth_user=self.mock_decode_token(self.business_user_account_model.id),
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
            self.business_account_controller.change_password(
                auth_user=self.mock_decode_token(self.individual_account_model.id),
                obj_data={
                    "old_password": self.business_account_test_data.existing_business_user.get(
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
            self.business_account_controller.change_password(
                auth_user=self.mock_decode_token(str(uuid.uuid4())),
                obj_data={"old_password": "12345"},
            )
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_deactivate_user_account(self, test_app):
        result = self.business_account_controller.deactivate_user_account(
            auth_user=self.mock_decode_token(str(self.business_admin_account_model.id)),
            account_id=str(self.business_user_account_model.id),
        )
        assert result is None

    @pytest.mark.controller
    def test_deactivate_user_account_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.business_account_controller.deactivate_user_account(
                auth_user=self.mock_decode_token(str(uuid.uuid4())),
                account_id=str(uuid.uuid4()),
            )
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_deactivate_admin_account(self, test_app):
        self.business_account_repository.update_by_id(
            obj_id=self.business_account_model.id,
            obj_in={"user_id": self.business_admin_account_model.id},
        )
        result = self.business_account_controller.deactivate_admin_account(
            auth_user=self.mock_decode_token(str(self.business_admin_account_model.id)),
            account_id=str(self.business_admin_account_model.id),
        )
        assert result is None

    @pytest.mark.controller
    def test_deactivate_admin_account_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.business_account_controller.deactivate_admin_account(
                auth_user=self.mock_decode_token(str(uuid.uuid4())),
                account_id=str(uuid.uuid4()),
            )
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_send_one_time_password(self, test_app):
        result = self.business_account_controller.send_one_time_password(
            obj_data={
                "phone": self.business_user_account_model.phone,
                "email": self.business_user_account_model.email,
            }
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_send_one_time_password_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.business_account_controller.send_one_time_password(
                obj_data={"phone": "123456789"}
            )
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_send_one_time_password_bad_request_exc(self, test_app):
        with pytest.raises(AppException.BadRequestException) as exception:
            self.business_account_controller.send_one_time_password(
                obj_data={"key": None}
            )
        assert exception.value.status_code == 400

    @pytest.mark.controller
    def test_confirm_one_time_password(self, test_app):
        self.business_account_controller.send_one_time_password(
            obj_data={"phone": self.business_admin_account_model.phone}
        )
        result = self.business_account_controller.confirm_one_time_password(
            obj_data={
                "otp_code": self.random_choices(),
                "id": self.business_admin_account_model.id,
            }
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_confirm_one_time_password_expired_exc(self, test_app):
        with pytest.raises(AppException.BadRequestException) as exception:
            self.business_account_controller.confirm_one_time_password(
                obj_data={
                    "otp_code": "123kl",
                    "id": self.business_admin_account_model.id,
                }
            )
        assert exception.value.status_code == 400

    @pytest.mark.controller
    def test_confirm_one_time_password_invalid_otp_exc(self, test_app):
        with pytest.raises(AppException.BadRequestException) as exception:
            self.business_account_controller.send_one_time_password(
                obj_data={"phone": self.business_admin_account_model.phone}
            )
            self.business_account_controller.confirm_one_time_password(
                obj_data={
                    "otp_code": "invalid",
                    "id": self.business_admin_account_model.id,
                }
            )
        assert exception.value.status_code == 400
