import uuid

import pytest

from app.core.exceptions import AppException
from app.models import RoleModel
from tests.base_test_case import BaseTestCase


class TestRoleController(BaseTestCase):
    @pytest.mark.controller
    def test_add_role(self, test_app, caplog):
        result = self.role_controller.add_role(
            obj_data={"name": "admin", "description": "user1"},
            auth_user=self.mock_decode_token(self.account_role_model.role_id),
        )
        assert result
        assert isinstance(result, RoleModel)

    @pytest.mark.controller
    def test_view_all_roles(self, test_app, caplog):
        result = self.role_controller.view_all_roles()
        assert result
        assert isinstance(result, list)

    @pytest.mark.controller
    def test_view_role(self, test_app, caplog):
        result = self.role_controller.view_role(
            auth_user=self.mock_decode_token(self.account_role_model.role_id),
            obj_id=self.account_role_model.role_id,
        )
        assert result
        assert isinstance(result, RoleModel)

    @pytest.mark.controller
    def test_get_role_notfound_exc(self, test_app, caplog):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.role_controller.view_role(
                auth_user=self.mock_decode_token(str(uuid.uuid4())),
                obj_id=str(uuid.uuid4()),
            )
        assert not_found.value.status_code == 404
        assert "not found" in not_found.value.error_message

    @pytest.mark.contoller
    def test_assign_user_role(self, test_app, caplog):
        result = self.role_controller.assign_user_role(
            auth_user=self.mock_decode_token(self.individual_account_model.id),
            obj_data=self.account_role_test_data.new_acc,
        )
        assert result

    @pytest.mark.controller
    def test_get_role_not_found_exc(self, test_app, caplog):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.role_controller.assign_user_role(
                auth_user=self.mock_decode_token(str(uuid.uuid4())),
                obj_data=self.account_role_test_data.role_acc,
            )
        assert not_found.value.status_code == 404
        assert "not found" in not_found.value.error_message

    @pytest.mark.controller
    def test_view_role_notfound_exc(self, test_app, caplog):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.role_controller.view_role(
                auth_user=self.mock_decode_token(self.individual_account_model.id),
                obj_id=str(uuid.uuid4()),
            )
        assert not_found.value.status_code == 404
        assert "not found" in not_found.value.error_message
