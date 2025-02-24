import uuid

import pytest
from fastapi_pagination import Page, Params
from quantum_notify_auth.exceptions import AppException

from app.models import SystemAccountModel, UserAccountModel
from tests.base_test_case import BaseTestCase


class TestSystemAccountController(BaseTestCase):
    @pytest.mark.controller
    def test_get_all_systems(self, test_app):
        result = self.system_account_controller.get_systems(page_params=Params())

        assert result
        assert isinstance(result, Page)
        assert isinstance(result.items, list)
        assert all([isinstance(obj, SystemAccountModel) for obj in result.items])

    @pytest.mark.controller
    def test_get_system(self, test_app):
        result = self.system_account_controller.get_system(
            obj_id=str(self.system_account_model.id),
        )
        assert result
        assert isinstance(result, SystemAccountModel)

    @pytest.mark.controller
    def test_get_system_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.system_account_controller.get_system(obj_id=str(uuid.uuid4()))
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_add_system(self, test_app):
        result = self.system_account_controller.add_system(
            auth_user=self.mock_decode_token(str(self.individual_account_model.id)),
            obj_data=self.system_account_test_data.add_system,
        )
        assert result
        assert isinstance(result, SystemAccountModel)

    @pytest.mark.controller
    def test_update_system(self, test_app):
        result = self.system_account_controller.update_system(
            auth_user=self.mock_decode_token(str(self.individual_account_model.id)),
            obj_data=self.system_account_test_data.update_system,
            obj_id=str(self.system_account_model.id),
        )
        assert result
        assert isinstance(result, SystemAccountModel)

    @pytest.mark.controller
    def test_update_system_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.system_account_controller.update_system(
                auth_user=self.mock_decode_token(
                    str(self.business_user_account_model.id)
                ),
                obj_data=self.system_account_test_data.update_system,
                obj_id=str(uuid.uuid4()),
            )
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_generate_api_key(self, test_app):
        result = self.system_account_controller.generate_api_key(
            obj_id=self.system_account_model.id
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_get_system_by_apikey(self, test_app):
        response = self.system_account_controller.generate_api_key(
            obj_id=self.system_account_model.id
        )
        result = self.system_account_controller.get_system_by_api_key(
            api_key=response.get("key")
        )
        assert result
        assert isinstance(result, UserAccountModel)

    @pytest.mark.controller
    def test_get_system_by_apikey_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.system_account_controller.get_system_by_api_key(
                api_key="-Y-cU0FkQbx9SkWhcpSX6GKL8EvvwszrEc0SXXdHghk"
            )
        assert exception.value.status_code == 404

    @pytest.mark.cd
    def test_toggle_api_key_status(self, test_app):
        self.system_account_controller.generate_api_key(
            obj_id=self.system_account_model.id
        )
        result = self.system_account_controller.toggle_api_key_status(
            obj_id=self.system_account_model.id
        )
        assert result
        assert isinstance(result, dict)

    @pytest.mark.controller
    def test_toggle_api_key_status_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.system_account_controller.toggle_api_key_status(
                obj_id=str(uuid.uuid4())
            )
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_delete_system(self, test_app):
        result = self.system_account_controller.delete_system(
            obj_id=str(self.system_account_model.id)
        )
        assert result is None

    @pytest.mark.controller
    def test_deactivate_account_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.system_account_controller.delete_system(obj_id=str(uuid.uuid4()))
        assert exception.value.status_code == 404
