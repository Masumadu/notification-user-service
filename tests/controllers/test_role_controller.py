import uuid

import pytest
from quantum_notify_auth.exceptions import AppException

from app.models import RoleModel
from tests.base_test_case import BaseTestCase


class TestRoleController(BaseTestCase):
    @pytest.mark.controller
    def test_view_all_roles(self, test_app):
        result = self.role_controller.view_all_roles()
        assert result
        assert isinstance(result, list)

    @pytest.mark.controller
    def test_add_role(self, test_app):
        result = self.role_controller.add_role(
            user_id=self.super_admin_account_model.id, obj_data=self.role_data.add_role
        )
        assert result
        assert isinstance(result, RoleModel)

    @pytest.mark.controller
    def test_view_role(self, test_app):
        result = self.role_controller.view_role(
            auth_user=self.mock_decode_token(self.super_admin_account_model.id),
            obj_id=self.user_role_model.id,
        )
        assert result
        assert isinstance(result, RoleModel)

    @pytest.mark.controller
    def test_get_role_notfound_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.role_controller.view_role(
                auth_user=self.mock_decode_token(str(uuid.uuid4())),
                obj_id=str(uuid.uuid4()),
            )
        assert not_found.value.status_code == 404

    @pytest.mark.contoller
    def test_update_user_role(self, test_app):
        result = self.role_controller.update_user_role(
            auth_user=self.mock_decode_token(self.super_admin_account_model.id),
            obj_data={
                "user_id": str(self.individual_account_model.id),
                "role_id": self.super_admin_role_model.id,
            },
        )
        assert result

    @pytest.mark.controller
    def test_update_role_not_found_exc(self, test_app):
        with pytest.raises(AppException.NotFoundException) as not_found:
            self.role_controller.update_user_role(
                auth_user=self.mock_decode_token(str(uuid.uuid4())),
                obj_data={
                    "user_id": str(uuid.uuid4()),
                    "role_id": self.super_admin_role_model.id,
                },
            )
        assert not_found.value.status_code == 404

    @pytest.mark.contoller
    def test_assign_user_role(self, test_app):
        result = self.role_controller.assign_role(
            auth_user=self.mock_decode_token(self.super_admin_account_model.id),
            user_id=self.individual_account_model.id,
            role_id=self.super_admin_role_model.id,
        )
        assert result
