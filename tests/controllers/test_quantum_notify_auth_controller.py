import uuid

import pytest
from quantum_notify_auth.exceptions import AppException

from app.models import UserAccountModel
from tests.base_test_case import BaseTestCase


class TestBusinessAccountController(BaseTestCase):
    @pytest.mark.controller
    def test_get_users(self, test_app):
        result = self.quantum_notify_auth_controller.get_account(
            obj_id=str(self.business_admin_account_model.id)
        )
        assert result
        assert isinstance(result, UserAccountModel)

    @pytest.mark.controller
    def test_get_account_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.quantum_notify_auth_controller.get_account(obj_id=str(uuid.uuid4()))
        assert exception.value.status_code == 404

    @pytest.mark.controller
    def test_get_account_by_apikey(self, test_app):
        response = self.quantum_notify_auth_controller.generate_user_api_key(
            user_id=self.mock_decode_token(
                str(self.business_admin_account_model.id)
            ).get("id")
        )
        result = self.quantum_notify_auth_controller.get_account_by_api_key(
            api_key=response.get("key")
        )
        assert result
        assert isinstance(result, UserAccountModel)

    @pytest.mark.controller
    def test_get_account_by_apikey_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as exception:
            self.quantum_notify_auth_controller.get_account_by_api_key(
                api_key="-Y-cU0FkQbx9SkWhcpSX6GKL8EvvwszrEc0SXXdHghk"
            )
        assert exception.value.status_code == 404
