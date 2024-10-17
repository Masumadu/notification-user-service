import uuid

import pytest
from fastapi_pagination import Page, Params

from app.core.exceptions import AppException
from app.models import AdminAccountModel, UserAccountModel
from tests.base_test_case import BaseTestCase


class TestAdminAccountController(BaseTestCase):
    @pytest.mark.controller
    def test_get_all_accounts(self, test_app):
        result = self.admin_account_controller.get_accounts(page_params=Params())
        assert result
        assert isinstance(result, Page)
        assert isinstance(result.items, list)
        assert all([isinstance(obj, UserAccountModel) for obj in result.items])

    @pytest.mark.controller
    def test_get_account(self, test_app):
        result = self.admin_account_controller.get_account(
            obj_id=self.admin_account_test_data.existing_super_admin.get("id")
        )
        assert result
        assert isinstance(result, UserAccountModel)

    @pytest.mark.controller
    def test_create_account(self, test_app):
        result = self.admin_account_controller.create_account(
            auth_user=self.mock_decode_token(str(self.super_admin_account_model.id)),
            obj_data=self.admin_account_test_data.register_admin,
        )
        assert result
        assert isinstance(result, UserAccountModel)

    @pytest.mark.controller
    def test_login_account(self, test_app):
        result = self.admin_account_controller.login(
            obj_data=self.admin_account_test_data.login_admin
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_refresh_access_token(self, test_app):
        result = self.admin_account_controller.refresh_token(
            obj_data={
                "id": self.admin_account_test_data.existing_super_admin.get("id"),
                "refresh_token": self.refresh_token,
            }
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_generate_api_key(self, test_app):
        result = self.admin_account_controller.generate_api_key(
            auth_user=self.mock_decode_token(str(self.super_admin_account_model.id))
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_generate_api_key_bad_request(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.admin_account_controller.generate_api_key(
                auth_user=self.mock_decode_token(
                    str(self.business_user_account_model.id)
                )
            )
        assert exception.value.status_code == 404

    @pytest.mark.cd
    def test_toggle_api_key_status(self, test_app):
        self.admin_account_controller.generate_api_key(
            auth_user=self.mock_decode_token(str(self.super_admin_account_model.id))
        )
        result = self.admin_account_controller.toggle_api_key_status(
            auth_user=self.mock_decode_token(str(self.super_admin_account_model.id))
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_toggle_api_key_status_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.admin_account_controller.toggle_api_key_status(
                auth_user=self.mock_decode_token(str(uuid.uuid4()))
            )
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_reset_password_request(self, test_app):
        result = self.admin_account_controller.reset_password_request(
            obj_data={
                "id": self.admin_account_test_data.existing_super_admin.get("id"),
                "temporal_password": "String@1234",
            }
        )
        assert result

    @pytest.mark.controller
    def test_reset_account_password(self, test_app):
        self.admin_account_controller.reset_password_request(
            obj_data={
                "id": self.admin_account_test_data.existing_super_admin.get("id"),
                "temporal_password": self.admin_account_test_data.existing_super_admin.get(
                    "password"
                ),
            }
        )
        result = self.admin_account_controller.reset_account_password(
            obj_data={
                "username": self.admin_account_test_data.existing_super_admin.get(
                    "username"
                ),
                "temporal_password": self.admin_account_test_data.existing_super_admin.get(
                    "password"
                ),
                "new_password": "String@12345",
            }
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_reset_account_password_user_not_found_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.admin_account_controller.reset_account_password(
                obj_data={
                    "username": "username",
                    "temporal_password": "String@3841",
                }
            )

        assert not_found.value.status_code == 404

    @pytest.mark.controller
    def test_reset_account_password_exc(self, test_app):
        with pytest.raises(AppException.BadRequestException) as bad_request:
            self.admin_account_controller.reset_account_password(
                obj_data={
                    "id": self.admin_account_test_data.existing_super_admin.get("id"),
                    "temporal_password": "String!2344",
                }
            )

        assert bad_request.value.status_code == 400

    @pytest.mark.controller
    def test_reset_password_invalid_password_exc(self, test_app):
        with pytest.raises(AppException.BadRequestException) as bad_request:
            self.admin_account_controller.reset_password_request(
                obj_data={
                    "id": self.admin_account_test_data.existing_super_admin.get("id"),
                    "temporal_password": "String!2456",
                }
            )

            self.admin_account_controller.reset_account_password(
                obj_data={
                    "username": self.admin_account_test_data.existing_super_admin.get(
                        "username"
                    ),
                    "temporal_password": "Stirng@1245",
                    "new_password": "String@1234",
                }
            )
        assert bad_request.value.status_code == 400

    @pytest.mark.controller
    def test_change_account_password(self, test_app):
        result = self.admin_account_controller.change_account_password(
            auth_user=self.mock_decode_token(
                self.admin_account_test_data.existing_super_admin.get("id")
            ),
            obj_data={
                "old_password": self.admin_account_test_data.existing_super_admin.get(
                    "password"
                ),
                "new_password": "String@2335",
            },
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_update_account(self, test_app):
        result = self.admin_account_controller.update_account(
            obj_data=self.admin_account_test_data.update_admin,
            auth_user=self.mock_decode_token(
                self.admin_account_test_data.existing_super_admin.get("id")
            ),
        )
        assert result
        assert isinstance(result, AdminAccountModel)

    @pytest.mark.controller
    def test_deactivate_account(self, test_app):
        result = self.admin_account_controller.deactivate_account(
            auth_user=self.mock_decode_token(
                self.admin_account_test_data.existing_super_admin.get("id")
            )
        )
        assert result is None

    @pytest.mark.controller
    def test_get_account_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.admin_account_controller.get_account(obj_id=str(uuid.uuid4()))
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_login_admin_notfound_exc(self, test_app):
        with pytest.raises(AppException.BadRequestException) as bad_request:
            self.admin_account_controller.login(
                obj_data={"username": "notfound", "password": "password"}
            )
        assert bad_request.value.status_code == 400

    @pytest.mark.controller
    def test_login_admin_invalid_credential_exc(self, test_app):
        with pytest.raises(AppException.BadRequestException) as bad_request:
            self.admin_account_controller.login(
                obj_data={
                    "username": self.super_admin_account_model.username,
                    "password": "invalid",
                }
            )
        assert bad_request.value.status_code == 400

    @pytest.mark.controller
    def test_reset_password_request_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.admin_account_controller.reset_password_request(
                obj_data={"id": str(uuid.uuid4()), "temporal_password": "String@23384"}
            )
        assert not_found.value.status_code == 404

    @pytest.mark.controller
    def test_refresh_token_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.admin_account_controller.refresh_token(
                obj_data={
                    "id": str(uuid.uuid4()),
                    "refresh_token": self.refresh_token,
                }
            )
        assert not_found.value.status_code == 404

    @pytest.mark.controller
    def test_change_password_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.admin_account_controller.change_account_password(
                auth_user=self.mock_decode_token(str(uuid.uuid4())),
                obj_data={
                    "old_password": self.admin_account_test_data.existing_super_admin.get(
                        "password"
                    ),
                    "new_password": "String@2335",
                },
            )
        assert not_found.value.status_code == 404

    @pytest.mark.controller
    def test_deactivate_account_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.admin_account_controller.deactivate_account(
                auth_user=self.mock_decode_token(str(uuid.uuid4()))
            )
        assert not_found.value.status_code == 404

    @pytest.mark.controller
    def test_change_password_invalid_old_password_exc(self, test_app):
        with pytest.raises(AppException.BadRequestException) as invalid_password:
            self.admin_account_controller.change_account_password(
                auth_user=self.mock_decode_token(
                    self.admin_account_test_data.existing_super_admin.get("id")
                ),
                obj_data={
                    "old_password": "wrong!W12",
                    "new_password": "W@33f2335",
                },
            )
        assert invalid_password.value.status_code == 400
